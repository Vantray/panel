from collections.abc import Callable
from typing import Any

from telebot import types
from telebot.custom_filters import AdvancedCustomFilter

from app.config import settings
from app.integrations.telegram import bot


class IsAdminFilter(AdvancedCustomFilter):
    key = "is_admin"

    def check(self, message: Any, text: Any) -> bool:
        """
        :meta private:
        """
        if isinstance(message, types.CallbackQuery):
            return message.from_user.id in settings.telegram_admin_id
        return bool(message.chat.id in settings.telegram_admin_id)


def cb_query_equals(text: str) -> Callable[[Any], bool]:
    return lambda query: query.data == text


def cb_query_startswith(text: str) -> Callable[[Any], bool]:
    return lambda query: bool(query.data.startswith(text))


def setup() -> None:
    bot.add_custom_filter(IsAdminFilter())
