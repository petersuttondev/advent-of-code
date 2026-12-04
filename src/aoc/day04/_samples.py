from collections.abc import Iterator
from typing import Final, NamedTuple, final, override

from aoc._util import heredoc


@final
class Part1Sample(NamedTuple):
    barcode: str
    min_prog_size: int


@final
class Part1Samples:
    @override
    def __init__(self, *samples: tuple[str, int]) -> None:
        self._samples: Final[list[Part1Sample]] = []
        for barcode, min_prog_size in samples:
            self(barcode, min_prog_size)

    def __call__(self, barcode: str, min_prog_size: int) -> None:
        sample = Part1Sample(barcode, min_prog_size)
        self._samples.append(sample)

    def __iter__(self) -> Iterator[Part1Sample]:
        return iter(self._samples)


part_1_samples: Final = Part1Samples(
    ("rgbrgbrgbr", 3),
    ("?rv", 2),
    ("o??v???y", 5),
    ("??bg?v??", 4),
    ("??b?????", 1),
    ("???", 1),
)

PART_2_SAMPLE: Final = heredoc("""
    rro??
    ?g
    ?g???
    ??r?????
    ??g?
    ??
    yy?v?o
    ???v
    b?g??
    ?y??v?or
    ????r?o
    ??
    ?????
    ?r??v?r
""")
