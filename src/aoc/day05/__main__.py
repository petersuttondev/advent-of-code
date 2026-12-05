import sys
from typing import Final

from aoc._util import read_input
from aoc.day05._lib import (
    get_sum_of_reachable_values_less_than_10_000,
    get_sum_of_values_reachable_by_up_to_3_ops,
    parse_ops,
)

_SAMPLE: Final = "[9] [*9] [/2] [1->9] [oct] [bksp]"


def _main() -> None:
    ops = parse_ops(read_input(__file__).strip())
    sample = parse_ops(_SAMPLE)
    print("Part 1 Sample:", get_sum_of_values_reachable_by_up_to_3_ops(sample))
    print("Part 1:", get_sum_of_values_reachable_by_up_to_3_ops(ops))
    sys.setrecursionlimit(2**13)
    print(
        "Part 2 Sample:", get_sum_of_reachable_values_less_than_10_000(sample)
    )
    print("Part 2:", get_sum_of_reachable_values_less_than_10_000(ops))


if __name__ == "__main__":
    _main()
