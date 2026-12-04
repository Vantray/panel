from collections.abc import Sequence
from random import randint
from typing import TYPE_CHECKING, Any

from app.config import settings
from app.integrations.xray import operations
from app.integrations.xray.config import XRayConfig
from app.integrations.xray.core import XRayCore
from app.integrations.xray.node import ReSTXRayNode, RPyCXRayNode, XRayNode
from app.models.proxy import ProxyHostSecurity
from app.utils.store import DictStorage
from app.utils.system import check_port
from xray_api import XRay as XRayAPI
from xray_api import exceptions as exc

core = XRayCore(settings.xray_executable_path, settings.xray_assets_path)

# Search for a free API port
try:
    for api_port in range(randint(10000, 60000), 65536):
        if not check_port(api_port):
            break
finally:
    config = XRayConfig(settings.xray_json, api_port=api_port)
    del api_port

api = XRayAPI(config.api_host, config.api_port)

nodes: dict[int, ReSTXRayNode | RPyCXRayNode] = {}


if TYPE_CHECKING:
    from app.db.models import ProxyHost


@DictStorage
def hosts(storage: dict[str, Any]) -> None:
    from app.db import GetDB, crud

    storage.clear()
    with GetDB() as db:
        for inbound_tag in config.inbounds_by_tag:
            inbound_hosts: Sequence[ProxyHost] = crud.get_hosts(db, inbound_tag)

            storage[inbound_tag] = [
                {
                    "remark": host.remark,
                    "address": [i.strip() for i in host.address.split(",")] if host.address else [],
                    "port": host.port,
                    "path": host.path if host.path else None,
                    "sni": [i.strip() for i in host.sni.split(",")] if host.sni else [],
                    "host": [i.strip() for i in host.host.split(",")] if host.host else [],
                    "alpn": host.alpn.value,
                    "fingerprint": host.fingerprint.value,
                    # None means the tls is not specified by host itself and
                    #  complies with its inbound's settings.
                    "tls": None if host.security == ProxyHostSecurity.inbound_default else host.security.value,
                    "allowinsecure": host.allowinsecure,
                    "mux_enable": host.mux_enable,
                    "fragment_setting": host.fragment_setting,
                    "noise_setting": host.noise_setting,
                    "random_user_agent": host.random_user_agent,
                    "use_sni_as_host": host.use_sni_as_host,
                }
                for host in inbound_hosts
                if not host.is_disabled
            ]


__all__ = [
    "config",
    "exc",
    "hosts",
    "core",
    "api",
    "nodes",
    "operations",
    "XRayConfig",
    "XRayCore",
    "XRayNode",
]
