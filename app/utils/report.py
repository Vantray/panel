import contextlib

from app.config import settings
from app.db import Session, create_notification_reminder
from app.integrations import discord, telegram
from app.models.admin import Admin
from app.models.user import ReminderType, UserResponse, UserStatus
from app.utils.helpers import utcfromtimestamp
from app.utils.notification import (
    Notification,
    ReachedDaysLeft,
    ReachedUsagePercent,
    UserCreated,
    UserDataResetByNext,
    UserDataUsageReset,
    UserDeleted,
    UserDisabled,
    UserEnabled,
    UserExpired,
    UserLimited,
    UserSubscriptionRevoked,
    UserUpdated,
    notify,
)


def status_change(
    username: str, status: UserStatus, user: UserResponse, user_admin: Admin | None = None, by: Admin | None = None
) -> None:
    if settings.notify_status_change:
        with contextlib.suppress(Exception):
            telegram.report_status_change(username, status, user_admin)
        if status == UserStatus.limited:
            notify(UserLimited(username=username, action=Notification.Type.user_limited, user=user))
        elif status == UserStatus.expired:
            notify(UserExpired(username=username, action=Notification.Type.user_expired, user=user))
        elif status == UserStatus.disabled:
            notify(UserDisabled(username=username, action=Notification.Type.user_disabled, user=user, by=by))
        elif status == UserStatus.active:
            notify(UserEnabled(username=username, action=Notification.Type.user_enabled, user=user, by=by))
        with contextlib.suppress(Exception):
            discord.report_status_change(username, status, user_admin)


def user_created(user: UserResponse, user_id: int, by: Admin, user_admin: Admin | None = None) -> None:
    if settings.notify_user_created:
        with contextlib.suppress(Exception):
            telegram.report_new_user(
                user_id=user_id,
                username=user.username,
                by=by.username,
                expire_date=user.expire,
                data_limit=user.data_limit,
                proxies=user.proxies,
                has_next_plan=user.next_plan is not None,
                data_limit_reset_strategy=user.data_limit_reset_strategy,
                admin=user_admin,
            )
        notify(UserCreated(username=user.username, action=Notification.Type.user_created, by=by, user=user))
        with contextlib.suppress(Exception):
            discord.report_new_user(
                username=user.username,
                by=by.username,
                expire_date=user.expire,
                data_limit=user.data_limit,
                proxies=user.proxies,
                has_next_plan=user.next_plan is not None,
                data_limit_reset_strategy=user.data_limit_reset_strategy,
                admin=user_admin,
            )


def user_updated(user: UserResponse, by: Admin, user_admin: Admin | None = None) -> None:
    if settings.notify_user_updated:
        with contextlib.suppress(Exception):
            telegram.report_user_modification(
                username=user.username,
                expire_date=user.expire,
                data_limit=user.data_limit,
                proxies=user.proxies,
                by=by.username,
                has_next_plan=user.next_plan is not None,
                data_limit_reset_strategy=user.data_limit_reset_strategy,
                admin=user_admin,
            )
        notify(UserUpdated(username=user.username, action=Notification.Type.user_updated, by=by, user=user))
        with contextlib.suppress(Exception):
            discord.report_user_modification(
                username=user.username,
                expire_date=user.expire,
                data_limit=user.data_limit,
                proxies=user.proxies,
                by=by.username,
                has_next_plan=user.next_plan is not None,
                data_limit_reset_strategy=user.data_limit_reset_strategy,
                admin=user_admin,
            )


def user_deleted(username: str, by: Admin, user_admin: Admin | None = None) -> None:
    if settings.notify_user_deleted:
        with contextlib.suppress(Exception):
            telegram.report_user_deletion(username=username, by=by.username, admin=user_admin)
        notify(UserDeleted(username=username, action=Notification.Type.user_deleted, by=by))
        with contextlib.suppress(Exception):
            discord.report_user_deletion(username=username, by=by.username, admin=user_admin)


def user_data_usage_reset(user: UserResponse, by: Admin, user_admin: Admin | None = None) -> None:
    if settings.notify_user_data_used_reset:
        with contextlib.suppress(Exception):
            telegram.report_user_usage_reset(username=user.username, by=by.username, admin=user_admin)
        notify(UserDataUsageReset(username=user.username, action=Notification.Type.data_usage_reset, by=by, user=user))
        with contextlib.suppress(Exception):
            discord.report_user_usage_reset(username=user.username, by=by.username, admin=user_admin)


def user_data_reset_by_next(user: UserResponse, user_admin: Admin | None = None) -> None:
    if settings.notify_user_data_used_reset:
        with contextlib.suppress(Exception):
            telegram.report_user_data_reset_by_next(user=user, admin=user_admin)
        notify(UserDataResetByNext(username=user.username, action=Notification.Type.data_reset_by_next, user=user))
        with contextlib.suppress(Exception):
            discord.report_user_data_reset_by_next(user=user, admin=user_admin)


def user_subscription_revoked(user: UserResponse, by: Admin, user_admin: Admin | None = None) -> None:
    if settings.notify_user_sub_revoked:
        with contextlib.suppress(Exception):
            telegram.report_user_subscription_revoked(username=user.username, by=by.username, admin=user_admin)
        notify(
            UserSubscriptionRevoked(
                username=user.username, action=Notification.Type.subscription_revoked, by=by, user=user
            )
        )
        with contextlib.suppress(Exception):
            discord.report_user_subscription_revoked(username=user.username, by=by.username, admin=user_admin)


def data_usage_percent_reached(
    db: Session,
    percent: float,
    user: UserResponse,
    user_id: int,
    expire: int | None = None,
    threshold: int | None = None,
) -> None:
    if settings.notify_if_data_usage_percent_reached:
        notify(ReachedUsagePercent(username=user.username, user=user, used_percent=percent))
        create_notification_reminder(
            db,
            ReminderType.data_usage,
            expires_at=utcfromtimestamp(expire) if expire else None,
            user_id=user_id,
            threshold=threshold,
        )


def expire_days_reached(
    db: Session, days: int, user: UserResponse, user_id: int, expire: int, threshold: int | None = None
) -> None:
    notify(ReachedDaysLeft(username=user.username, user=user, days_left=days))
    if settings.notify_if_days_left_reached:
        create_notification_reminder(
            db, ReminderType.expiration_date, expires_at=utcfromtimestamp(expire), user_id=user_id, threshold=threshold
        )


def login(username: str, password: str, client_ip: str, success: bool) -> None:
    if settings.notify_login:
        with contextlib.suppress(Exception):
            telegram.report_login(
                username=username,
                password=password,
                client_ip=client_ip,
                status="✅ Success" if success else "❌ Failed",
            )
        with contextlib.suppress(Exception):
            discord.report_login(
                username=username,
                password=password,
                client_ip=client_ip,
                status="✅ Success" if success else "❌ Failed",
            )
