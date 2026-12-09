from typing import Final, NamedTuple, final, override

from rich import print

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


@final
class ProjectInst(NamedTuple):
    start: str
    mid: str


type Inst = Point | RelInst | MidInst | ProjectInst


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
    # for name, inst in tuple(insts.items()):
    #     match inst:
    #         case Point():
    #             pass
    #         case RelInst() as inst:
    #             if inst.origin not in insts:
    #                 x, y = inst.offset
    #                 insts[inst.origin] = RelInst(name, Point(-x, -y))
    #         case MidInst() as inst:
    #             if inst.start not in insts:
    #                 insts[inst.start] = ProjectInst(inst.stop, name)
    #             if inst.stop not in insts:
    #                 insts[inst.stop] = ProjectInst(inst.start, name)
    #         case ProjectInst() as inst:
    #             raise AssertionError
    return insts


def resolve(insts: dict[str, Inst], name: str) -> Point:
    match insts[name]:
        case Point() as loc:
            return loc
        case RelInst() as inst:
            x0, y0 = resolve(insts, inst.origin)
            x1, y1 = inst.offset
            insts[name] = loc = Point(x0 + x1, y0 + y1)
            return loc
        case MidInst() as inst:
            x1, y1 = resolve(insts, inst.start)
            x2, y2 = resolve(insts, inst.stop)
            insts[name] = loc = Point((x1 + x2) // 2, (y1 + y2) // 2)
            return loc
        case ProjectInst() as inst:
            raise NotImplementedError


def main() -> None:
    insts = parse_instruction(_SAMPLE)
    print("Part 1 Sample:", resolve(insts, "SHOVEL"))
    insts = parse_instruction(read_input(__file__))
    print("Part 1:", resolve(insts, "SHOVEL"))
    while True:
        name = input('Name: ').strip().upper()
        print(name)
        try:
            print(name, insts[name])
        except KeyError:
            print('Invalid name')



if __name__ == "__main__":
    main()
