from collections.abc import Generator
from types import TracebackType

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .base import Base, SessionLocal, engine  # noqa


class GetDB:  # Context Manager
    def __init__(self) -> None:
        self.db = SessionLocal()

    def __enter__(self) -> Session:
        return self.db

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if isinstance(exc_value, SQLAlchemyError):
            self.db.rollback()  # rollback on exception

        self.db.close()


def get_db() -> Generator[Session]:  # Dependency
    with GetDB() as db:
        yield db


from .crud import (  # noqa: E402
    create_admin,
    create_notification_reminder,
    create_user,
    delete_notification_reminder,
    get_admin,
    get_admin_by_id,
    get_admin_by_telegram_id,
    get_admins,
    get_jwt_secret_key,
    get_notification_reminder,
    get_or_create_inbound,
    get_system_usage,
    get_tls_certificate,
    get_user,
    get_user_by_id,
    get_users,
    get_users_count,
    remove_admin,
    remove_user,
    reset_user_by_next,
    revoke_user_sub,
    set_owner,
    start_user_expire,
    update_admin,
    update_user,
    update_user_status,
    update_user_sub,
)
from .models import JWT, System, User  # noqa

__all__ = [
    "get_or_create_inbound",
    "get_user",
    "get_user_by_id",
    "get_users",
    "get_users_count",
    "create_user",
    "remove_user",
    "update_user",
    "update_user_status",
    "start_user_expire",
    "update_user_sub",
    "reset_user_by_next",
    "revoke_user_sub",
    "set_owner",
    "get_system_usage",
    "get_jwt_secret_key",
    "get_tls_certificate",
    "get_admin",
    "create_admin",
    "update_admin",
    "remove_admin",
    "get_admins",
    "get_admin_by_id",
    "get_admin_by_telegram_id",
    "create_notification_reminder",
    "get_notification_reminder",
    "delete_notification_reminder",
    "GetDB",
    "get_db",
    "User",
    "System",
    "JWT",
    "Base",
    "Session",
]
