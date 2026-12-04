from collections.abc import Iterable, Sequence
from itertools import chain

from aoc._util import read_input
from aoc.day04._lib import (
    find_min_program_length,
    parse_barcode,
)


def _part_1(barcodes: Iterable[Sequence[int]]) -> None:
    answer = sum(map(find_min_program_length, barcodes))
    print("Part 1:", answer)


def _part_2(barcodes: Iterable[Sequence[int]]) -> None:
    answer = find_min_program_length(tuple(chain.from_iterable(barcodes)))
    print("Part 2:", answer)


def _main() -> None:
    barcodes = tuple(
        parse_barcode(line)
        for line in read_input(__file__).strip().splitlines()
    )
    _part_1(barcodes)
    _part_2(barcodes)


if __name__ == "__main__":
    _main()
