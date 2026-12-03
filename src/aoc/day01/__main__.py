import operator
from collections import Counter
from collections.abc import Iterable, Iterator
from functools import reduce

from aoc._util import read_input


def _count_ids() -> Counter[int]:
    return Counter(map(int, read_input(__file__).splitlines()))


def _product(values: Iterable[int]) -> int:
    return reduce(operator.mul, values, 1)


def _col_1[T](items: Iterable[tuple[T, *tuple[object, ...]]]) -> Iterator[T]:
    return (item[0] for item in items)


def _2nd[T](items: tuple[object, T, *tuple[object, ...]]) -> T:
    return items[1]


def _part_1() -> int:
    return _product(_col_1(_count_ids().most_common(3)))


def _part_2() -> int:
    return _product(_col_1(sorted(_count_ids().items(), key=_2nd)[:3]))


def _main() -> None:
    print(f"Part 1: {_part_1()}")
    print(f"Part 2: {_part_2()}")


if __name__ == "__main__":
    _main()
