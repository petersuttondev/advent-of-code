from collections.abc import Iterable, Mapping, Sequence
from typing import Final

_COLOR_NAMES: Final = tuple("roygbv")
_COLORS: Final = tuple(range(1, len(_COLOR_NAMES) + 1))
_COLORS_BY_NAME: Final[Mapping[str, int]] = dict(zip(_COLOR_NAMES, _COLORS))
_ANY: Final = 0
_ANY_NAME: Final = "?"
_SYMBOLS_BY_NAME: Final[Mapping[str, int]] = {
    _ANY_NAME: _ANY,
    **_COLORS_BY_NAME,
}
_SYMBOLS_BY_VAUE: Final[Mapping[int, str]] = {
    v: n for n, v in _SYMBOLS_BY_NAME.items()
}


def parse_barcode(text: str) -> tuple[int, ...]:
    return tuple(_SYMBOLS_BY_NAME[symbol_name] for symbol_name in text)


def format_barcode(barcode: Iterable[int]) -> str:
    return "".join(_SYMBOLS_BY_VAUE[symbol] for symbol in barcode)


def _is_program_length_viable(
    barcode: Sequence[int], program_length: int
) -> bool:
    for i in range(program_length):
        column = iter(barcode[i::program_length])
        for symbol in column:
            if symbol != _ANY:
                color = symbol
                break
        else:
            continue
        if any(symbol not in {_ANY, color} for symbol in column):
            return False
    return True


def find_min_program_length(barcode: Sequence[int]) -> int:
    for program_length in range(1, len(barcode) + 1):
        if _is_program_length_viable(barcode, program_length):
            return program_length
    raise ValueError
