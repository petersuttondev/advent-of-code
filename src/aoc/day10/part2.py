import heapq
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from enum import Enum, auto, unique
from math import inf
from typing import Final, Literal, NamedTuple, final, override

from aoc._util import read_input

SAMPLE: Final = """
    ###################
    #@#...#@....#@....#
    #.#.#.#.###.#.#####
    #...#.#.#.#.#.#...#
    #.#####.#.#.#.#.#.#
    #....S#...#S#...#S#
    ###################

    #########################
    #@..#.#@....#@..#.#@....#
    #.###.#.#####.#.#.#####.#
    #.....#.#...#.#.#.#.#...#
    #####.#.#.###.###.#.#.###
    #....S#....S#....S#....S#
    #########################

    #########################
    #@..#...#@....#.#@......#
    #.#.#.#.#.#####.#.#.#####
    #.#...#.#.#.....#.#.....#
    #.#######.#.###.#.#####.#
    #...#...#.#...#.#.#...#.#
    #.#.#.###.###.#.#.###.#.#
    #.#....S#.....#S#...#..S#
    #########################
"""


@unique
class Tile(Enum):
    PATH = "."
    WALL = "#"
    START = "@"
    GOAL = "S"


type Envionment = Literal[Tile.PATH, Tile.WALL]


@unique
class Direction(Enum):
    RIGHT = auto()
    DOWN = auto()
    UP = auto()
    LEFT = auto()


@final
class Node:
    @override
    def __init__(self, distance: int) -> None:
        self.distance: Final = distance
        self.right: Node | None = None
        self.down: Node | None = None
        self.up: Node | None = None
        self.left: Node | None = None

    def move(self, direction: Direction) -> Node:
        neigh = self.neigh(direction)
        return self if neigh is None else neigh

    def neigh(self, direction: Direction) -> Node | None:
        match direction:
            case Direction.RIGHT:
                return self.right
            case Direction.DOWN:
                return self.down
            case Direction.UP:
                return self.up
            case Direction.LEFT:
                return self.left


def make_node(
    grid: Sequence[Sequence[Envionment]],
    x: int,
    y: int,
    distance: int,
    nodes: list[list[Node | None]],
) -> Node:
    if (node := nodes[y][x]) is not None:
        return node

    nodes[y][x] = node = Node(distance)

    def make_neigh(*, dx: int = 0, dy: int = 0) -> Node:
        return make_node(grid, x + dx, y + dy, distance + 1, nodes)

    # Right neighbor
    if x < len(grid[0]) - 1 and grid[y][x + 1] is Tile.PATH:
        node.right = neigh = make_neigh(dx=1)
        neigh.left = node

    # Down neighbor
    if y < len(grid) - 1 and grid[y + 1][x] is Tile.PATH:
        node.down = neigh = make_neigh(dy=1)
        neigh.up = node

    # Up neighbor
    if y and grid[y - 1][x] is Tile.PATH:
        node.up = neigh = make_neigh(dy=-1)
        neigh.down = node

    # Left neighbor
    if x and grid[y][x - 1] is Tile.PATH:
        node.left = neigh = make_neigh(dx=-1)
        neigh.right = node

    return node


@final
class Point(NamedTuple):
    x: int
    y: int


@final
class Region(NamedTuple):
    grid: tuple[tuple[Node | None, ...], ...]
    starts: tuple[Point, ...]
    goals: tuple[Point, ...]


def parse_region(lines: Iterable[str]) -> Region:
    rows: list[tuple[Envionment, ...]] = []
    starts: list[Point] = []
    goals: list[Point] = []
    for y, line in enumerate(lines):
        tiles: list[Envionment] = []
        for x, token in enumerate(line):
            tile = Tile(token)
            match tile:
                case Tile.START:
                    starts.append(Point(x, y))
                    tile = Tile.PATH
                case Tile.GOAL:
                    goals.append(Point(x, y))
                    tile = Tile.PATH
                case _:
                    pass
            tiles.append(tile)
        rows.append(tuple(tiles))
    w = len(rows[0])
    h = len(rows)
    nodes: list[list[Node | None]] = [[None] * w for _ in range(h)]
    grid = tuple(rows)
    for x, y in goals:
        _ = make_node(grid, x, y, 0, nodes)

    return Region(
        tuple(tuple(row) for row in nodes), tuple(starts), tuple(goals)
    )


def parse(text: str) -> tuple[Region, ...]:
    region_lines: list[str] = []
    regions: list[Region] = []

    def append_region() -> None:
        regions.append(parse_region(region_lines))

    for line in text.strip().splitlines():
        line = line.strip()
        if line:
            region_lines.append(line)
        else:
            append_region()
            region_lines = []
    append_region()
    return tuple(regions)


type State = tuple[Node, ...]


def make_state(region: Region, points: Iterable[Point]) -> State:
    nodes: list[Node] = []
    for x, y in points:
        if (node := region.grid[y][x]) is None:
            raise ValueError
        nodes.append(node)
    return tuple(nodes)


@final
@dataclass(frozen=True, order=True, slots=True)
class QueueItem:
    f_score: float
    state: State = field(compare=False)


def find_least_boardcast_moves(region: Region) -> int:
    start = make_state(region, region.starts)
    goal = make_state(region, region.goals)

    def h(state: State) -> float:
        return max(node.distance for node in state)

    came_from: dict[State, State] = {}
    g_score: dict[State, float] = {}
    g_score[start] = 0
    f_score: dict[State, float] = {}
    f_score[start] = g_score[start] + h(start)
    open_queue: list[QueueItem] = [QueueItem(f_score[start], start)]
    open_set: set[State] = {start}

    def reconstruct_path(current: State) -> list[State]:
        path: list[State] = [current]
        while (next_ := came_from.get(current)) is not None:
            current = next_
            path.append(current)
        return path

    while open_set:
        current = heapq.heappop(open_queue).state
        open_set.remove(current)
        if current == goal:
            return len(reconstruct_path(current)) - 1
        for direction in Direction:
            neigh = tuple(node.move(direction) for node in current)
            # If the direction moved nothing, skip: we're in the same state
            if neigh == current:
                continue
            tentative_g_score = g_score[current] + 1
            if tentative_g_score < g_score.get(neigh, inf):
                came_from[neigh] = current
                g_score[neigh] = tentative_g_score
                f_score[neigh] = f = tentative_g_score + h(neigh)
                if neigh not in open_set:
                    heapq.heappush(open_queue, QueueItem(f, neigh))
                    open_set.add(neigh)

    raise ValueError


def format_region(region: Region) -> str:
    starts = frozenset(region.starts)
    goals = frozenset(region.goals)
    max_distance = max(
        node.distance for row in region.grid for node in row if node is not None
    )
    lines: list[str] = []
    for y, row in enumerate(region.grid):
        line: list[str] = []
        for x, node in enumerate(row):
            if node is None:
                text = " "
            else:
                xy = Point(x, y)
                if xy in starts:
                    c = "@"
                elif xy in goals:
                    c = "#"
                else:
                    c = " "
                g = round(255 * (node.distance / max_distance))
                text = f"\x1b[48;2;255;{g};0m\x1b[38;2;0;0;0m{c}\x1b[0m"
            line.append(text)
        lines.append("".join(line))
    return "\n".join(lines)


def part_2(regions: Iterable[Region]) -> None:
    answer = 1
    for region in regions:
        print(format_region(region))
        moves = find_least_boardcast_moves(region)
        answer *= moves
        print(moves)
    print("Answer", answer)


def main() -> None:
    sys.setrecursionlimit(2**13)
    sample = parse(SAMPLE)
    part_2(sample)
    part_2(parse(read_input(__file__)))


if __name__ == "__main__":
    main()
