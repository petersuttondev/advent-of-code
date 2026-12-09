from typing import Final

from aoc._util import read_input
from aoc.day06._lib import find_distances, find_middle, parse_graph, recover_locs

_SAMPLE: Final = r"""
    7-8
    6-9,8
    1-4,6
    5-7,6,2
    9-2,4
    3-1
    8-3
"""


def _part_1(text: str) -> None:
    graph = parse_graph(text)
    print(find_middle(graph))

def _part_2(text: str)  -> None:
    graph = parse_graph(text)
    recover_locs(graph)


def _main() -> None:
    # _part_1(_SAMPLE)
    # _part_1(read_input(__file__))
    _part_2(read_input(__file__))


if __name__ == "__main__":
    _main()
