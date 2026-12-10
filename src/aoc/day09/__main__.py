from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping
from enum import Enum, unique
from itertools import cycle
from typing import Final, Literal, TypeIs

from aoc._util import read_input

_SAMPLE_1: Final = """
    ...#..
    ......
    F...F.
    L..7..
    ......
    ...#..
"""

_SAMPLE_2: Final = """
    F-7
    |#|
    L-J
"""

_SAMPLE_3: Final = """
    ..........
    .|.F..|...
    ..|....-..
    ...L.F-..J
    L...#...-.
    .....-...|
    ..7#L..|..
    |.........
    ..||..-.-.
    ..........
"""


@unique
class Tile(Enum):
    OBSTRUCTION = "#"
    DAMAGED_TRACE = "."
    VERTICAL_TRACE = "|"
    HORIZONTAL_TRACE = "-"
    BELOW_TO_RIGHT_TRACE = "F"
    BELOW_TO_LEFT_TRACE = "7"
    ABOVE_TO_RIGHT_TRACE = "L"
    ABOVE_TO_LEFT_TRACE = "J"


O: Final = Tile.OBSTRUCTION
D: Final = Tile.DAMAGED_TRACE
V: Final = Tile.VERTICAL_TRACE
H: Final = Tile.HORIZONTAL_TRACE
BR: Final = Tile.BELOW_TO_RIGHT_TRACE
BL: Final = Tile.BELOW_TO_LEFT_TRACE
AR: Final = Tile.ABOVE_TO_RIGHT_TRACE
AL: Final = Tile.ABOVE_TO_LEFT_TRACE

type Trace = Literal[
    Tile.VERTICAL_TRACE,
    Tile.HORIZONTAL_TRACE,
    Tile.BELOW_TO_RIGHT_TRACE,
    Tile.BELOW_TO_LEFT_TRACE,
    Tile.ABOVE_TO_RIGHT_TRACE,
    Tile.ABOVE_TO_LEFT_TRACE,
]


def is_trace(tile: Tile) -> TypeIs[Trace]:
    return tile in {V, H, BR, BL, AR, AL}


type Grid = list[list[Tile]]


def parse_grid(text: str) -> Grid:
    return [
        [Tile(token) for token in line.strip()]
        for line in text.strip().splitlines()
    ]


def find_candidate_traces(grid: Grid, x: int, y: int) -> set[Trace]:
    assert grid[y][x] == D
    candidates: set[Trace] = {H, V, BR, BL, AR, AL}

    if not x:
        candidates -= {H, BL, AL}
    else:
        n = grid[y][x - 1]
        if n in {O, V, BL, AL}:
            candidates -= {H, BL, AL}
        elif n in {H, BR, AR}:
            candidates -= {V, BR, AR}
        else:
            assert n == D

    if x == len(grid[0]) - 1:
        candidates -= {H, BR, AR}
    else:
        n = grid[y][x + 1]
        if n in {O, V, BR, AR}:
            candidates -= {H, BR, AR}
        elif n in {H, BL, AL}:
            candidates -= {V, BL, AL}
        else:
            assert n == D, f"unhandled {n} at ({x + 1}, {y})"

    if not y:
        candidates -= {V, AR, AL}
    else:
        n = grid[y - 1][x]
        if n in {O, H, AR, AL}:
            candidates -= {V, AR, AL}
        elif n in {V, BR, BL}:
            candidates -= {H, BR, BL}
        else:
            assert n == D

    if y == len(grid) - 1:
        candidates -= {V, BR, BL}
    else:
        n = grid[y + 1][x]
        if n in {O, H, BR, BL}:
            candidates -= {V, BR, BL}
        elif n in {V, AR, AL}:
            candidates -= {H, AR, AL}
        else:
            assert n == D

    return candidates


def try_deduce_trace(grid: Grid, x: int, y: int) -> Trace | None:
    candidates = find_candidate_traces(grid, x, y)
    if len(candidates) != 1:
        return None
    (trace,) = candidates
    return trace


def iter_tiles(grid: Grid) -> Iterator[tuple[int, int, Tile]]:
    return (
        (x, y, tile) for y, row in enumerate(grid) for x, tile in enumerate(row)
    )


def iter_neighors(grid: Grid, x: int, y: int) -> Iterator[tuple[int, int]]:
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        nx = x - dx
        ny = y - dy
        if 0 <= nx < len(grid[0]) and 0 <= ny < len(grid):
            yield (nx, ny)


def iter_damaged_neighbors(
    grid: Grid, x: int, y: int
) -> Iterator[tuple[int, int]]:
    def is_damaged(xy: tuple[int, int]) -> bool:
        return grid[xy[1]][xy[0]] == D

    return filter(is_damaged, iter_neighors(grid, x, y))


def deduce_traces(grid: Grid) -> None:
    check: set[tuple[int, int]] = set()
    for x, y, tile in iter_tiles(grid):
        if tile == D and (trace := try_deduce_trace(grid, x, y)) is not None:
            grid[y][x] = trace
            check.difference_update(((x, y),))
            check.update(iter_damaged_neighbors(grid, x, y))
    while check:
        x, y = check.pop()
        if (trace := try_deduce_trace(grid, x, y)) is not None:
            grid[y][x] = trace
            check.update(iter_damaged_neighbors(grid, x, y))


_BASE_TIMES: Final[Mapping[Trace, int]] = {
    V: 2,
    H: 3,
    BR: 5,
    BL: 7,
    AR: 11,
    AL: 13,
}


def calc_tile_time(trace: Trace, x: int, y: int) -> int:
    return _BASE_TIMES[trace] * (1 + 1000 * x + y)


def calc_grid_time(grid: Grid) -> int:
    time = 0
    for x, y, tile in iter_tiles(grid):
        if is_trace(tile):
            time += calc_tile_time(tile, x, y)
    return time


type Mask[V] = list[list[V]]
type Segments = Mask[int]


def make_mask[V](grid: Grid, factory: Callable[[], V]) -> Mask[V]:
    return [[factory() for _ in range(len(grid[0]))] for _ in range(len(grid))]


_TRACE_CONN_DELTAS: Final[
    Mapping[Trace, tuple[tuple[int, int], tuple[int, int]]]
] = {
    Tile.VERTICAL_TRACE: ((0, -1), (0, 1)),
    Tile.HORIZONTAL_TRACE: ((-1, 0), (1, 0)),
    Tile.BELOW_TO_RIGHT_TRACE: ((0, 1), (1, 0)),
    Tile.BELOW_TO_LEFT_TRACE: ((0, 1), (-1, 0)),
    Tile.ABOVE_TO_RIGHT_TRACE: ((0, -1), (1, 0)),
    Tile.ABOVE_TO_LEFT_TRACE: ((0, -1), (-1, 0)),
}


def fill_segment(grid: Grid, segs: Segments, x: int, y: int, seg: int) -> None:
    tile = grid[y][x]
    assert is_trace(tile)
    segs[y][x] = seg
    for dx, dy in _TRACE_CONN_DELTAS[tile]:
        nx = x + dx
        ny = y + dy
        if (
            0 <= nx < len(grid[0])
            and 0 <= ny < len(grid)
            and is_trace(grid[ny][nx])
            and segs[ny][nx] == -1
        ):
            fill_segment(grid, segs, nx, ny, seg)


def fill_segments(grid: Grid) -> Segments:
    segs = make_mask(grid, lambda: -1)
    next_seg = 0
    for x, y, tile in iter_tiles(grid):
        if is_trace(tile) and segs[y][x] == -1:
            fill_segment(grid, segs, x, y, next_seg)
            next_seg += 1
    return segs


_TILE_CHARS: Final[Mapping[Tile, str]] = {
    O: "▒",
    D: "·",
    V: "│",
    H: "─",
    BR: "╭",
    BL: "╮",
    AR: "╰",
    AL: "╯",
}

_CANDIDATE_CHARS: Final[Mapping[tuple[int, int, int, int], str]] = {
    # B, A, R, L
    (0, 0, 1, 1): "─",
    (1, 1, 0, 0): "│",
    (1, 0, 1, 0): "┌",
    (1, 0, 0, 1): "┐",
    (0, 1, 1, 0): "└",
    (0, 1, 0, 1): "┘",
    (1, 1, 1, 0): "├",
    (1, 1, 0, 1): "┤",
    (1, 0, 1, 1): "┬",
    (0, 1, 1, 1): "┴",
    (1, 1, 1, 1): "┼",
}


def get_candiates_char(candidates: Iterable[Trace]) -> str:
    candidates = frozenset(candidates)

    def any_(*traces: Trace) -> int:
        return int(not candidates.isdisjoint(traces))

    b = any_(V, BR, BL)
    a = any_(V, AR, AL)
    r = any_(H, BR, AR)
    l = any_(H, BL, AL)
    return _CANDIDATE_CHARS[(b, a, r, l)]


def format_grid(
    grid: Grid,
    candidates: Mask[set[Trace]] | None = None,
    segs: Segments | None = None,
) -> str:
    if candidates is None:
        candidates = make_mask(grid, set)
    if segs is None:
        segs = make_mask(grid, lambda: -1)
    lines: list[str] = []
    colors = iter(cycle((1, 2, 3, 4, 5, 6)))
    seg_colors = defaultdict[int, int](lambda: next(colors))
    for y, row in enumerate(grid):
        line: list[str] = []
        for x, tile in enumerate(row):
            if tile == D and (cs := candidates[y][x]):
                c = get_candiates_char(cs)
            else:
                c = _TILE_CHARS[tile]
                seg = segs[y][x]
                if seg != -1:
                    c = f"\033[0;3{seg_colors[seg]}m{c}\033[0m"
            line.append(c)
        lines.append("".join(line))
    return "\n".join(lines)


def print_grid(
    grid: Grid,
    candidates: Mask[set[Trace]] | None = None,
    segs: Segments | None = None,
) -> None:
    print(format_grid(grid, candidates=candidates, segs=segs))


def part_1(text: str) -> None:
    grid = parse_grid(text)
    deduce_traces(grid)
    time = calc_grid_time(grid)
    print_grid(grid)
    print(time)


def part_2(text: str) -> None:
    grid = parse_grid(text)
    deduce_traces(grid)
    segs = fill_segments(grid)
    candidates: Mask[set[Trace]] = make_mask(grid, set)
    for x, y, tile in iter_tiles(grid):
        if tile == D:
            candidates[y][x] = find_candidate_traces(grid, x, y)
    print_grid(grid, candidates=candidates, segs=segs)


def main() -> None:
    # part_1(_SAMPLE_1)
    # part_1(_SAMPLE_2)
    # part_1(_SAMPLE_3)
    part_2(read_input(__file__))
    # part_2(_SAMPLE_1)


if __name__ == "__main__":
    main()
