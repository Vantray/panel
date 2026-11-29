from collections.abc import Callable
from threading import Thread
from types import TracebackType

import anyio
from fastapi import BackgroundTasks


def threaded_function[**P](func: Callable[P, object]) -> Callable[P, None]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> None:
        thread = Thread(target=func, args=args, daemon=True, kwargs=kwargs)
        thread.start()

    return wrapper


class GetBG:
    """
    context manager for fastapi.BackgroundTasks
    """

    def __init__(self) -> None:
        self.bg = BackgroundTasks()

    def __enter__(self) -> BackgroundTasks:
        return self.bg

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        Thread(target=anyio.run, args=(self.bg,), daemon=True).start()

    async def __aenter__(self) -> BackgroundTasks:
        return self.bg

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.bg()
