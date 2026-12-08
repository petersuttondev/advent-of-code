from collections import defaultdict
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
        return f"{self.x},{self.y}"


@final
class RelInst(NamedTuple):
    from_id: int
    point: Point


@final
class MidInst(NamedTuple):
    start_id: int
    stop_id: int


type Inst = Point | RelInst | MidInst


@final
class Context(NamedTuple):
    name_to_id: dict[str, int]
    id_to_name: dict[int, str]
    insts: dict[int, Inst]


def parse_xy(text: str) -> Point:
    x, y = text.split(",")
    return Point(int(x), int(y))


def parse_instruction(text: str) -> Context:
    names = defaultdict[str, int](lambda: len(names))
    insts: dict[int, Inst] = {}
    for line in text.strip().splitlines():
        name, *tokens = line.strip().split()
        loc = names[name]
        match tokens:
            case (_, _, xy):
                inst = parse_xy(xy)
            case (_, xy, _, from_id):
                inst = RelInst(names[from_id], parse_xy(xy))
            case (_, _, start_id, _, stop_id):
                inst = MidInst(names[start_id], names[stop_id])
            case _:
                raise ValueError
        insts[loc] = inst
    return Context(names, {id_: name for name, id_ in names.items()}, insts)


def get_loc(insts: dict[int, Inst], id_: int) -> Point:
    match insts[id_]:
        case Point() as loc:
            return loc

        case RelInst(from_id, (x1, y1)):
            x2, y2 = get_loc(insts, from_id)
            loc = Point(x1 + x2, y1 + y2)
            insts[id_] = loc
            return loc

        case MidInst(start_id, stop_id):
            x1, y1 = get_loc(insts, start_id)
            x2, y2 = get_loc(insts, stop_id)
            loc = Point((x1 + x2) // 2, (y1 + y2) // 2)
            insts[id_] = loc
            return loc


name_to_id, id_to_name, insts = parse_instruction(read_input(__file__))
print(get_loc(insts, name_to_id["SHOVEL"]))
try:
    print(get_loc(insts, name_to_id["GHRCRD"]))
except KeyError as error:
    print('Error:', id_to_name[error.args[0]])
