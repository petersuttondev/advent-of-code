import os
import textwrap
from collections.abc import Iterator, MutableMapping
from pathlib import Path
from typing import Final, final, override

type PathLike = os.PathLike[str] | str


@final
class UnqiueBiMap[K, V](MutableMapping[K, V]):
    @final
    class _ByValue(MutableMapping[V, K]):
        def __init__(self, parent: UnqiueBiMap[K, V]) -> None:
            self._parent: Final = parent

        @override
        def __delitem__(self, value: V, /) -> None:
            del self._parent[self[value]]

        @override
        def __getitem__(self, value: V, /) -> K:
            return self._parent._by_value[value]

        @override
        def __setitem__(self, value: K, key: V, /) -> None:
            self._parent[value] = key

        @override
        def __len__(self) -> int:
            return len(self._parent)

        @override
        def __iter__(self) -> Iterator[V]:
            return iter(self._parent._by_value)


    @override
    def __init__(self) -> None:
        self._by_key: Final[dict[K, V]] = {}
        self._by_value: Final[dict[V, K]] = {}
        self.by_value: Final = self._ByValue(self)

    @override
    def __delitem__(self, key: K, /) -> None:
        value = self[key]
        del self._by_key[key]
        del self._by_value[value]

    @override
    def __getitem__(self, key: K, /) -> V:
        return self._by_key[key]

    @override
    def __setitem__(self, key: K, value: V, /) -> None:
        if key in self._by_key:
            raise KeyError(f"duplicate key {key!r}")
        if value in self._by_value:
            raise ValueError(f"duplicate value {value!r}")
        self._by_key[key] = value
        self._by_value[value] = key

    @override
    def __len__(self) -> int:
        return len(self._by_key)

    @override
    def __iter__(self) -> Iterator[K]:
        return iter(self._by_key)


def get_parent_dir(path: PathLike) -> Path:
    return Path(path).resolve(strict=True).parent


def heredoc(text: str) -> str:
    return textwrap.dedent(text).strip()


def read_input(sibling_path: PathLike, input_name: str | None = None) -> str:
    if input_name is None:
        input_name = "input"
    return (get_parent_dir(sibling_path) / input_name).read_text().strip()
