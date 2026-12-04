from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy.orm import Session

from app import logger, scheduler
from app.config import settings
from app.db import (
    GetDB,
    get_notification_reminder,
    get_users,
    reset_user_by_next,
    start_user_expire,
    update_user_status,
)
from app.integrations import xray
from app.models.admin import Admin
from app.models.user import ReminderType, UserResponse, UserStatus
from app.utils import report
from app.utils.helpers import calculate_expiration_days, calculate_usage_percent, utcnow

if TYPE_CHECKING:
    from app.db.models import User


def add_notification_reminders(db: Session, user: User, now: datetime | None = None) -> None:
    if user.data_limit:
        usage_percent = calculate_usage_percent(user.used_traffic, user.data_limit)

        for percent in sorted(settings.notify_reached_usage_percent, reverse=True):
            if usage_percent >= percent:
                if not get_notification_reminder(db, user.id, ReminderType.data_usage, threshold=percent):
                    report.data_usage_percent_reached(
                        db, usage_percent, UserResponse.model_validate(user), user.id, user.expire, threshold=percent
                    )
                break

    if user.expire:
        expire_days = calculate_expiration_days(user.expire)

        for days_left in sorted(settings.notify_days_left):
            if expire_days <= days_left:
                if not get_notification_reminder(db, user.id, ReminderType.expiration_date, threshold=days_left):
                    report.expire_days_reached(
                        db, expire_days, UserResponse.model_validate(user), user.id, user.expire, threshold=days_left
                    )
                break


def reset_user_by_next_report(db: Session, user: User) -> None:
    updated_user = reset_user_by_next(db, user)
    if updated_user is None:  # unreachable: review() only calls this when next_plan exists
        return

    xray.operations.update_user(updated_user)

    report.user_data_reset_by_next(
        user=UserResponse.model_validate(updated_user),
        user_admin=Admin.model_validate(user.admin) if user.admin else None,
    )


def review() -> None:
    now = utcnow()
    now_ts = now.timestamp()
    with GetDB() as db:
        for user in get_users(db, status=UserStatus.active):
            limited = user.data_limit and user.used_traffic >= user.data_limit
            expired = user.expire and user.expire <= now_ts

            next_plan = user.next_plan
            if next_plan is not None and (limited or expired) and (next_plan.fire_on_either or (limited and expired)):
                reset_user_by_next_report(db, user)
                continue

            if limited:
                status = UserStatus.limited
            elif expired:
                status = UserStatus.expired
            else:
                if settings.webhook_address:
                    add_notification_reminders(db, user, now)
                continue

            xray.operations.remove_user(user)
            update_user_status(db, user, status)

            report.status_change(
                username=user.username,
                status=status,
                user=UserResponse.model_validate(user),
                user_admin=Admin.model_validate(user.admin) if user.admin else None,
            )

            logger.info(f'User "{user.username}" status changed to {status}')

        for user in get_users(db, status=UserStatus.on_hold):
            if user.edit_at:
                base_time = datetime.timestamp(user.edit_at)
            else:
                base_time = datetime.timestamp(user.created_at)

            # Check if the user is online After or at 'base_time'
            if user.online_at and base_time <= datetime.timestamp(user.online_at):
                status = UserStatus.active

            elif user.on_hold_timeout and (datetime.timestamp(user.on_hold_timeout) <= (now_ts)):
                # If the user didn't connect within the timeout period, change status to "Active"
                status = UserStatus.active

            else:
                continue

            update_user_status(db, user, status)
            start_user_expire(db, user)

            report.status_change(
                username=user.username,
                status=status,
                user=UserResponse.model_validate(user),
                user_admin=Admin.model_validate(user.admin) if user.admin else None,
            )

            logger.info(f'User "{user.username}" status changed to {status}')


scheduler.add_job(review, "interval", seconds=settings.job_review_users_interval, coalesce=True, max_instances=1)
