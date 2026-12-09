from typing import Final, NamedTuple, final, override

from aoc._util import read_input

_SAMPLE: Final = """
    A is at 10606,13707
    B is +17,-161 from A
    C is -91,+60 from D
    E is at 10379,13888
    G is +0,-0 from H
    SHOVEL is between F and C
    F is at 9960,13817
    D is between E and B
"""


@final
class Point(NamedTuple):
    x: int
    y: int

    @override
    def __str__(self) -> str:
        return f"({self.x}, {self.y})"


@final
class RelInst(NamedTuple):
    origin: str
    offset: Point


@final
class MidInst(NamedTuple):
    start: str
    stop: str


type Inst = Point | RelInst | MidInst


def parse_point(text: str) -> Point:
    x, y = text.split(",")
    return Point(int(x), int(y))


def parse_instruction(text: str) -> dict[str, Inst]:
    insts: dict[str, Inst] = {}
    for line in text.strip().splitlines():
        name, *tokens = line.strip().split()
        match tokens:
            case (_, _, xy):
                inst = parse_point(xy)
            case (_, xy, _, origin):
                inst = RelInst(origin, parse_point(xy))
            case (_, _, start, _, stop):
                inst = MidInst(start, stop)
            case _:
                raise ValueError
        insts[name] = inst
    return insts


def resolve(insts: dict[str, Inst], name: str) -> Point:
    match insts[name]:
        case Point() as loc:
            return loc
        case RelInst() as pos:
            x0, y0 = resolve(insts, pos.origin)
            x1, y1 = pos.offset
            insts[name] = loc = Point(x0 + x1, y0 + y1)
            return loc
        case MidInst() as pos:
            x1, y1 = resolve(insts, pos.start)
            x2, y2 = resolve(insts, pos.stop)
            insts[name] = loc = Point((x1 + x2) // 2, (y1 + y2) // 2)
            return loc


def main() -> None:
    insts = parse_instruction(_SAMPLE)
    print("Part 1 Sample:", resolve(insts, "SHOVEL"))
    insts = parse_instruction(read_input(__file__))
    print("Part 1:", resolve(insts, "SHOVEL"))


if __name__ == "__main__":
    main()
