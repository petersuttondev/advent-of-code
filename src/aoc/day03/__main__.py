from collections.abc import Callable, Iterable, Iterator
from typing import Final, NamedTuple, final, override

from aoc._util import heredoc, read_input


@final
class _Sample(NamedTuple):
    square_count: int
    grid_text: str


@final
class _Samples:
    @override
    def __init__(self) -> None:
        self._samples: Final[list[_Sample]] = []

    def __call__(self, square_count: int, grid_heredoc: str) -> None:
        sample = _Sample(square_count, heredoc(grid_heredoc))
        self._samples.append(sample)

    def __iter__(self) -> Iterator[_Sample]:
        return iter(self._samples)


_part_1_samples: Final = _Samples()

_part_1_samples(
    1,
    """
        #...#
        .....
        .....
        .....
        #...#
    """,
)

_part_1_samples(
    1,
    """
        .#..#
        .....
        .....
        .#..#
        .....
    """,
)

_part_1_samples(
    1,
    """
        .....
        .....
        .##..
        .##..
        .....
    """,
)

_part_1_samples(
    1,
    """
        #.###
        .##.#
        ##.##
        .#.#.
        .##.#
    """,
)

_part_1_samples(
    2,
    """
        #..#
        .##.
        .##.
        #..#
    """,
)

_part_1_samples(
    2,
    """
        #...#
        .....
        ..#.#
        .....
        #.#.#
    """,
)

_part_1_samples(
    2,
    """
        #...#..
        .......
        ..#...#
        .......
        #...#..
        .......
        ..#...#
    """,
)

_part_1_samples(
    2,
    """
        .##..
        .##.#
        .....
        #.##.
        ..##.
    """,
)

_part_1_samples(
    5,
    """
        #.#.#
        .....
        #.#.#
        .....
        #.#.#
    """,
)

_part_1_samples(
    30,
    """
        #####
        #####
        #####
        #####
        #####
    """,
)

_part_2_samples: Final = _Samples()


_part_2_samples(
    1,
    """
        #...#
        .....
        .....
        .....
        #...#
    """,
)

_part_2_samples(
    1,
    """
        .#...
        ....#
        .....
        #....
        ...#.
    """,
)

_part_2_samples(
    1,
    """
        ..#..
        .....
        #...#
        .....
        ..#..
    """,
)

_part_2_samples(
    1,
    """
        ....#..
        .......
        #......
        .......
        ......#
        .......
        ..#....
    """,
)

_part_2_samples(
    6,
    """
        #..#..#
        .......
        .......
        #..#..#
        .......
        .......
        #..#..#
    """,
)

_part_2_samples(
    6,
    """
        ..#....
        ....#..
        .#....#
        ...#...
        #....#.
        ..#....
        ....#..
    """,
)

_part_2_samples(
    5,
    """
        #.###
        .##.#
        ##.##
        .#.#.
        .##.#
    """,
)

_part_2_samples(
    196,
    """
        #######
        #######
        #######
        #######
        #######
        #######
        #######
    """,
)

type _Grid = tuple[tuple[bool, ...], ...]


@final
class _Map(NamedTuple):
    grid: _Grid
    size: int


def _parse_map(grid_text: str) -> _Map:
    grid = tuple(
        tuple(c == "#" for c in line) for line in grid_text.strip().splitlines()
    )
    size = len(grid)
    for row in grid:
        if len(row) != size:
            raise ValueError
    return _Map(grid, size)


def _count_aligned_squares(map_: _Map) -> int:
    grid, size = map_
    count = 0
    for y in range(size - 1):
        for x in range(size - 1):
            if grid[y][x]:
                for i in range(1, size - max(y, x)):
                    if grid[y][x + i] and grid[y + i][x] and grid[y + i][x + i]:
                        count += 1
    return count


def _count_squares(map_: _Map) -> int:
    grid, size = map_
    count = 0
    for y in range(size - 1):
        for x in range(size - 1):
            for s in range(1, size - max(y, x)):
                for r in range(s):
                    if (
                        grid[y][x + r]
                        and grid[y + r][x + s]
                        and grid[y + s - r][x]
                        and grid[y + s][x + s - r]
                    ):
                        count += 1
    return count


def _test_samples(
    samples: Iterable[_Sample],
    count_squares: Callable[[_Map], int],
) -> None:
    for i, sample in enumerate(samples):
        square_count = count_squares(_parse_map(sample.grid_text))
        if i:
            print()
        print(
            f"[{i + 1}] Squares: {square_count} | Expected: {sample.square_count} | {'✓' if square_count == sample.square_count else '✗'}"
        )
        print(sample.grid_text)


def _part_1(map_: _Map) -> None:
    _test_samples(_part_1_samples, _count_aligned_squares)
    square_count = _count_aligned_squares(map_)
    print()
    print(f"Part 1: {square_count}")


def _part_2(map_: _Map) -> None:
    _test_samples(_part_2_samples, _count_squares)
    square_count = _count_squares(map_)
    print()
    print(f"Part 2: {square_count}")


def _main() -> None:
    map_ = _parse_map(read_input(__file__))
    _part_1(map_)
    print()
    _part_2(map_)


if __name__ == "__main__":
    _main()
