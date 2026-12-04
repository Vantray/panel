import contextlib
from functools import cache
from typing import TYPE_CHECKING

from sqlalchemy.exc import SQLAlchemyError

from app import logger
from app.db import GetDB, crud
from app.integrations import xray
from app.integrations.xray.config import XRayConfig
from app.integrations.xray.node import ReSTXRayNode, RPyCXRayNode, XRayNode
from app.models.node import NodeStatus
from app.utils.concurrency import threaded_function
from xray_api import XRay as XRayAPI
from xray_api.types.account import Account, XTLSFlows

if TYPE_CHECKING:
    from app.db import User as DBUser
    from app.db.models import Node as DBNode


@cache
def get_tls() -> dict[str, str]:
    from app.db import GetDB, get_tls_certificate

    with GetDB() as db:
        tls = get_tls_certificate(db)
        return {"key": tls.key, "certificate": tls.certificate}


@threaded_function
def _add_user_to_inbound(api: XRayAPI, inbound_tag: str, account: Account) -> None:
    with contextlib.suppress(xray.exc.EmailExistsError, xray.exc.ConnectionError):
        api.add_inbound_user(tag=inbound_tag, user=account, timeout=30)


@threaded_function
def _remove_user_from_inbound(api: XRayAPI, inbound_tag: str, email: str) -> None:
    with contextlib.suppress(xray.exc.EmailNotFoundError, xray.exc.ConnectionError):
        api.remove_inbound_user(tag=inbound_tag, email=email, timeout=30)


@threaded_function
def _alter_inbound_user(api: XRayAPI, inbound_tag: str, account: Account) -> None:
    with contextlib.suppress(xray.exc.EmailNotFoundError, xray.exc.ConnectionError):
        api.remove_inbound_user(tag=inbound_tag, email=account.email, timeout=30)
    with contextlib.suppress(xray.exc.EmailExistsError, xray.exc.ConnectionError):
        api.add_inbound_user(tag=inbound_tag, user=account, timeout=30)


def add_user(dbuser: DBUser) -> None:
    from app.models.user import UserResponse  # lazy import: circular dependency with app.models.user

    user = UserResponse.model_validate(dbuser)
    email = f"{dbuser.id}.{dbuser.username}"

    for proxy_type, inbound_tags in user.inbounds.items():
        for inbound_tag in inbound_tags:
            inbound = xray.config.inbounds_by_tag.get(inbound_tag, {})

            with contextlib.suppress(KeyError):
                proxy_settings = user.proxies[proxy_type].dict(no_obj=True)
            account = proxy_type.account_model(email=email, **proxy_settings)

            # XTLS currently only supports transmission methods of TCP and mKCP
            if getattr(account, "flow", None) and (
                inbound.get("network", "tcp") not in ("tcp", "kcp")
                or (inbound.get("network", "tcp") in ("tcp", "kcp") and inbound.get("tls") not in ("tls", "reality"))
                or inbound.get("header_type") == "http"
            ):
                account.flow = XTLSFlows.NONE

            _add_user_to_inbound(xray.api, inbound_tag, account)  # main core
            for node in list(xray.nodes.values()):
                if node.connected and node.started:
                    _add_user_to_inbound(node.api, inbound_tag, account)


def remove_user(dbuser: DBUser) -> None:
    email = f"{dbuser.id}.{dbuser.username}"

    for inbound_tag in xray.config.inbounds_by_tag:
        _remove_user_from_inbound(xray.api, inbound_tag, email)
        for node in list(xray.nodes.values()):
            if node.connected and node.started:
                _remove_user_from_inbound(node.api, inbound_tag, email)


def update_user(dbuser: DBUser) -> None:
    from app.models.user import UserResponse

    user = UserResponse.model_validate(dbuser)
    email = f"{dbuser.id}.{dbuser.username}"

    active_inbounds = []
    for proxy_type, inbound_tags in user.inbounds.items():
        for inbound_tag in inbound_tags:
            active_inbounds.append(inbound_tag)
            inbound = xray.config.inbounds_by_tag.get(inbound_tag, {})

            with contextlib.suppress(KeyError):
                proxy_settings = user.proxies[proxy_type].dict(no_obj=True)
            account = proxy_type.account_model(email=email, **proxy_settings)

            # XTLS currently only supports transmission methods of TCP and mKCP
            if getattr(account, "flow", None) and (
                inbound.get("network", "tcp") not in ("tcp", "kcp")
                or (inbound.get("network", "tcp") in ("tcp", "kcp") and inbound.get("tls") not in ("tls", "reality"))
                or inbound.get("header_type") == "http"
            ):
                account.flow = XTLSFlows.NONE

            _alter_inbound_user(xray.api, inbound_tag, account)  # main core
            for node in list(xray.nodes.values()):
                if node.connected and node.started:
                    _alter_inbound_user(node.api, inbound_tag, account)

    for inbound_tag in xray.config.inbounds_by_tag:
        if inbound_tag in active_inbounds:
            continue
        # remove disabled inbounds
        _remove_user_from_inbound(xray.api, inbound_tag, email)
        for node in list(xray.nodes.values()):
            if node.connected and node.started:
                _remove_user_from_inbound(node.api, inbound_tag, email)


def remove_node(node_id: int) -> None:
    if node_id in xray.nodes:
        try:
            xray.nodes[node_id].disconnect()
        except Exception:
            pass
        finally:
            with contextlib.suppress(KeyError):
                del xray.nodes[node_id]


def add_node(dbnode: DBNode) -> ReSTXRayNode | RPyCXRayNode:
    remove_node(dbnode.id)

    tls = get_tls()
    xray.nodes[dbnode.id] = XRayNode(
        address=dbnode.address,
        port=dbnode.port,
        api_port=dbnode.api_port,
        ssl_key=tls["key"],
        ssl_cert=tls["certificate"],
        usage_coefficient=dbnode.usage_coefficient,
    )

    return xray.nodes[dbnode.id]


def _change_node_status(
    node_id: int, status: NodeStatus, message: str | None = None, version: str | None = None
) -> None:
    with GetDB() as db:
        try:
            dbnode = crud.get_node_by_id(db, node_id)
            if not dbnode:
                return

            if dbnode.status == NodeStatus.disabled:
                remove_node(dbnode.id)
                return

            crud.update_node_status(db, dbnode, status, message, version)
        except SQLAlchemyError:
            db.rollback()


_connecting_nodes: dict[int, bool] = {}


@threaded_function
def connect_node(node_id: int, config: XRayConfig | None = None) -> None:
    global _connecting_nodes

    if _connecting_nodes.get(node_id):
        return

    with GetDB() as db:
        dbnode = crud.get_node_by_id(db, node_id)

    if not dbnode:
        return

    try:
        node = xray.nodes[dbnode.id]
        assert node.connected
    except KeyError, AssertionError:
        node = xray.operations.add_node(dbnode)

    try:
        _connecting_nodes[node_id] = True

        _change_node_status(node_id, NodeStatus.connecting)
        logger.info(f'Connecting to "{dbnode.name}" node')

        if config is None:
            config = xray.config.include_db_users()

        node.start(config)
        version = node.get_version()
        _change_node_status(node_id, NodeStatus.connected, version=version)
        logger.info(f'Connected to "{dbnode.name}" node, xray run on v{version}')

    except Exception as e:
        _change_node_status(node_id, NodeStatus.error, message=str(e))
        logger.info(f'Unable to connect to "{dbnode.name}" node')

    finally:
        with contextlib.suppress(KeyError):
            del _connecting_nodes[node_id]


@threaded_function
def restart_node(node_id: int, config: XRayConfig | None = None) -> None:
    with GetDB() as db:
        dbnode = crud.get_node_by_id(db, node_id)

    if not dbnode:
        return

    try:
        node = xray.nodes[dbnode.id]
    except KeyError:
        node = xray.operations.add_node(dbnode)

    if not node.connected:
        return connect_node(node_id, config)

    try:
        logger.info(f'Restarting Xray core of "{dbnode.name}" node')

        if config is None:
            config = xray.config.include_db_users()

        node.restart(config)
        logger.info(f'Xray core of "{dbnode.name}" node restarted')
    except Exception as e:
        _change_node_status(node_id, NodeStatus.error, message=str(e))
        logger.info(f"Unable to restart node {node_id}")
        with contextlib.suppress(Exception):
            node.disconnect()


__all__ = [
    "add_user",
    "remove_user",
    "add_node",
    "remove_node",
    "connect_node",
    "restart_node",
]
