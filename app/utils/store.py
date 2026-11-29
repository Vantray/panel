from collections.abc import Callable, Iterator, KeysView, ValuesView
from typing import Any


class MemoryStorage:
    def __init__(self) -> None:
        self._data: dict[str, Any] = {}

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def delete(self, key: str) -> None:
        self._data.pop(key, None)

    def clear(self) -> None:
        self._data.clear()


class ListStorage(list[Any]):
    def __init__(self, update_func: Callable[[Any], None]) -> None:
        super().__init__()
        self.update_func = update_func

    def __getitem__(self, index: Any) -> Any:  # Any: accepts SupportsIndex and slices like list.__getitem__
        if not self:
            self.update()

        return super().__getitem__(index)

    def __iter__(self) -> Iterator[Any]:
        if not self:
            self.update()

        return super().__iter__()

    def __str__(self) -> str:
        if not self:
            self.update()

        return super().__str__()

    def update(self) -> None:
        self.update_func(self)


class DictStorage(dict[str, Any]):
    def __init__(self, update_func: Callable[[Any], None]) -> None:
        super().__init__()
        self.update_func = update_func

    def __getitem__(self, key: str) -> Any:
        if not self:
            self.update()

        return super().__getitem__(key)

    def __iter__(self) -> Iterator[str]:
        if not self:
            self.update()

        return super().__iter__()

    def __str__(self) -> str:
        if not self:
            self.update()

        return super().__str__()

    def values(self) -> ValuesView[Any]:  # type: ignore[override] # returns the dict's dict_values view
        if not self:
            self.update()

        return super().values()

    def keys(self) -> KeysView[str]:  # type: ignore[override] # returns the dict's dict_keys view
        if not self:
            self.update()

        return super().keys()

    def get(self, key: str, default: Any = None) -> Any:
        if not self:
            self.update()

        return super().get(key, default)

    # refreshes the storage from its update_func, not a dict-style update
    def update(self) -> None:  # type: ignore[override]
        self.update_func(self)
