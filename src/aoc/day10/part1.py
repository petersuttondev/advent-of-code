from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator
from enum import Enum, unique
from functools import reduce
from math import floor, log10
from typing import Final, NamedTuple, TypeAlias, TypeIs, final, override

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


def color(text: str, color: int) -> str:
    return f"\x1b[0;3{color}m{text}\x1b[0m"


def if_none[T, U](value: T | None, default: U) -> T | U:
    return default if value is None else value


@final
class Element[T](NamedTuple):
    value: T
    i: int
    j: int

    @property
    def x(self) -> int:
        return self.j

    @property
    def y(self) -> int:
        return self.i


def iter_elements[T](
    matrix: Iterable[Iterable[T]],
) -> Iterator[tuple[int, Iterable[tuple[int, T]]]]:
    for i, row in enumerate(matrix):
        yield i, enumerate(row)


@unique
class TileKindName(Enum):
    PATH = "."
    CRYSTAL = "#"
    ROBOT = "@"
    SHELTERS = "S"


@final
class Robot:
    @override
    def __init__(self, region: Region) -> None:
        self.region: Final = region

    @override
    def __str__(self) -> str:
        return color("󱚡", 6)

    @property
    def loc(self) -> Accessible:
        return self.region.find_robot(self)

    @property
    def x(self) -> int:
        return self.loc.x

    @property
    def y(self) -> int:
        return self.loc.y


@final
class Crystal:
    @override
    def __init__(self, tile: Tile) -> None:
        self.tile: Final = tile

    @override
    def __str__(self) -> str:
        return "█"


@unique
class Direction(Enum):
    LEFT = "L"
    RIGHT = "R"
    UP = "U"
    DOWN = "D"


L: Final = Direction.LEFT
R: Final = Direction.RIGHT
U: Final = Direction.UP
D: Final = Direction.DOWN


class _AccessibleMixin(ABC):
    def __init__(self, tile: Tile, robot: Robot | None = None) -> None:
        self.tile: Final = tile
        self.robot: Robot | None = robot

    @abstractmethod
    @override
    def __str__(self) -> str: ...

    @property
    def x(self) -> int:
        return self.tile.x

    @property
    def y(self) -> int:
        return self.tile.y

    @property
    def left(self) -> Accessible | None:
        return self.get_neigh(L)

    @property
    def right(self) -> Accessible | None:
        return self.get_neigh(R)

    @property
    def up(self) -> Accessible | None:
        return self.get_neigh(U)

    @property
    def down(self) -> Accessible | None:
        return self.get_neigh(D)

    @property
    def neighs(self) -> Iterable[tuple[Direction, Accessible]]:
        for direction, tile in self.tile.neighs:
            if is_accessible(tile.kind):
                yield direction, tile.kind

    def get_neigh(self, direction: Direction) -> Accessible | None:
        if (
            tile := self.tile.get_neigh(direction)
        ) is not None and is_accessible(tile.kind):
            return tile.kind


@final
class Path(_AccessibleMixin):
    @override
    def __str__(self) -> str:
        return " " if self.robot is None else str(self.robot)


@final
class Shelter(_AccessibleMixin):
    @override
    def __str__(self) -> str:
        return color("" if self.robot is None else "", 5)


Accessible: TypeAlias = Path | Shelter  # noqa: UP040


type TileKind = Accessible | Crystal


def is_accessible(kind: TileKind) -> TypeIs[Accessible]:
    return isinstance(kind, Accessible)


def is_shelter(kind: TileKind) -> TypeIs[Shelter]:
    return isinstance(kind, Shelter)


@final
class Tile:
    @override
    def __init__(
        self,
        region: Region,
        kind_name: TileKindName,
        x: int,
        y: int,
    ) -> None:
        self.region: Final = region
        self.x: Final = x
        self.y: Final = y
        match kind_name:
            case TileKindName.PATH:
                kind = Path(self)
            case TileKindName.CRYSTAL:
                kind = Crystal(self)
            case TileKindName.ROBOT:
                kind = Path(self, robot=Robot(region))
            case TileKindName.SHELTERS:
                kind = Shelter(self)
        self.kind: Final = kind

    @override
    def __str__(self) -> str:
        return str(self.kind)

    @property
    def left(self) -> Tile | None:
        if self.x:
            return self.region[self.x - 1, self.y]

    @property
    def right(self) -> Tile | None:
        if self.x < self.region.width - 1:
            return self.region[self.x + 1, self.y]

    @property
    def up(self) -> Tile | None:
        if self.y:
            return self.region[self.x, self.y - 1]

    @property
    def down(self) -> Tile | None:
        if self.y < self.region.height - 1:
            return self.region[self.x, self.y + 1]

    @property
    def neighs(self) -> Iterator[tuple[Direction, Tile]]:
        for direction in Direction:
            if (neigh := self.get_neigh(direction)) is not None:
                yield direction, neigh

    def get_neigh(self, direction: Direction) -> Tile | None:
        match direction:
            case Direction.LEFT:
                return self.left
            case Direction.RIGHT:
                return self.right
            case Direction.UP:
                return self.up
            case Direction.DOWN:
                return self.down


@final
class Region:
    @override
    def __init__(self, tiles: Iterable[Iterable[TileKindName]]) -> None:
        self.grid: Final = tuple(
            tuple(Tile(self, kind, x, y) for x, kind in row)
            for y, row in iter_elements(tiles)
        )
        assert self.grid and self.grid[0]
        self.shelters: Final[tuple[Shelter, ...]] = tuple(
            tile.kind
            for row in self.grid
            for tile in row
            if isinstance(tile.kind, Shelter)
        )
        assert self.shelters
        self.robots: Final[tuple[Robot, ...]] = tuple(
            tile.kind.robot
            for row in self.grid
            for tile in row
            if is_accessible(tile.kind) and tile.kind.robot is not None
        )
        assert self.robots

    def __getitem__(self, xy: tuple[int, int]) -> Tile:
        x, y = xy
        return self.grid[y][x]

    @override
    def __str__(self) -> str:
        return "\n".join(
            (
                "".join(
                    (
                        "   ",
                        *(
                            str(j // 10) if j >= 10 else " "
                            for j in range(self.width)
                        ),
                        " x/j",
                    )
                ),
                "".join(("   ", *(str(j % 10) for j in range(self.width)))),
                *(
                    "".join(
                        (
                            f" {i:{floor(log10(self.height)) + 1}} ",
                            *map(str, row),
                        )
                    )
                    for i, row in enumerate(self.grid)
                ),
                "y/i",
            )
        )

    @property
    def width(self) -> int:
        return len(self.grid[0])

    @property
    def height(self) -> int:
        return len(self.grid)

    def find_robot(self, robot: Robot) -> Accessible:
        for row in self.grid:
            for tile in row:
                if is_accessible(tile.kind) and tile.kind.robot is robot:
                    return tile.kind
        raise ValueError


@final
class Context:
    @override
    def __init__(self, regions: Iterable[Region]) -> None:
        self.regions: Final = tuple(regions)

    @override
    def __str__(self) -> str:
        return "\n\n".join(map(str, self.regions))


def parse_region(lines: list[str]) -> Region:
    return Region((TileKindName(c) for c in row) for row in lines)


def parse(text: str) -> Context:
    regions: list[Region] = []
    region_lines: list[str] = []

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
    return Context(regions)


def find_distance_to_nearest_shelter(robot: Robot) -> int:
    root = robot.loc
    queue: list[Accessible] = [root]
    distances: dict[Accessible, int] = {robot.loc: 0}
    while queue:
        loc = queue.pop(0)
        if is_shelter(loc):
            return distances[loc]
        for _, neigh in loc.neighs:
            if neigh not in distances:
                distances[neigh] = distances[loc] + 1
                queue.append(neigh)
    raise AssertionError


def part_1(ctx: Context) -> int:
    return reduce(
        (
            lambda product, region: (
                product
                * sum(
                    find_distance_to_nearest_shelter(robot)
                    for robot in region.robots
                )
            )
        ),
        ctx.regions,
        1,
    )


def main() -> None:
    sample = parse(SAMPLE)
    print(part_1(sample))
    ctx = parse(read_input(__file__))
    print(part_1(ctx))


if __name__ == "__main__":
    main()
