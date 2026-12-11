from collections.abc import Iterable, Sequence
from functools import reduce
from typing import Final, NamedTuple, final, override

from aoc._util import read_input

SAMPLE: Final = r"""
    acc =  acc +   48 if acc <  460
    acc = 1538 -  acc
    acc = 2109 -  acc if acc > 1055
    acc =  acc +  513
    acc =  acc +   -8 if acc > 1554
    acc = 3937 -  acc
    acc = 4773 -  acc if acc > 2385
    acc =  acc +    1 if acc > 2380
    acc = 4765 -  acc if acc < 2382
    acc =  acc +   -1 if acc < 2384
    acc = 4769 -  acc if acc < 2385
    acc =  acc + -359
"""


@final
class Add(NamedTuple):
    const: int

    @override
    def __str__(self) -> str:
        return f"{self.const} + acc"

    def eval(self, acc: int) -> int:
        return acc + self.const

    def uneval(self, acc: int) -> int:
        return acc - self.const


@final
class Sub(NamedTuple):
    const: int

    @override
    def __str__(self) -> str:
        return f"{self.const} - acc"

    def eval(self, acc: int) -> int:
        return self.const - acc

    def uneval(self, result: int) -> int:
        return self.const - result


type Op = Add | Sub


@final
class AlwaysType(NamedTuple):
    @property
    def complement(self) -> AlwaysType:
        return self

    def clamp_bound(self, bound: int) -> int:
        return bound

    def satisfied_by(self, acc: int) -> bool:
        del acc
        return True


Always: Final = AlwaysType()


@final
class LessThan(NamedTuple):
    const: int

    @override
    def __str__(self) -> str:
        return f"if acc < {self.const}"

    @property
    def complement(self) -> GreaterThan:
        return GreaterThan(self.const - 1)

    def clamp_bound(self, bound: int) -> int:
        return min(bound, self.const)

    def satisfied_by(self, acc: int) -> bool:
        return acc < self.const


@final
class GreaterThan(NamedTuple):
    const: int

    @override
    def __str__(self) -> str:
        return f"if acc > {self.const}"

    @property
    def complement(self) -> LessThan:
        return LessThan(self.const + 1)

    def clamp_bound(self, bound: int) -> int:
        return max(bound, self.const)

    def satisfied_by(self, acc: int) -> bool:
        return acc > self.const


type Cond = AlwaysType | LessThan | GreaterThan


@final
class Inst(NamedTuple):
    op: Op
    cond: Cond

    @override
    def __str__(self) -> str:
        parts = [f"acc = {self.op}"]
        if self.cond is not Always:
            parts.append(str(self.cond))
        return " ".join(parts)

    def eval(self, acc: int) -> int:
        return self.op.eval(acc) if self.cond.satisfied_by(acc) else acc


def parse_op(tokens: Sequence[str]) -> Op:
    is_add = tokens[1] == "+"
    return (Add if is_add else Sub)(int(tokens[2 if is_add else 0]))


def parse_cond(tokens: Sequence[str]) -> Cond:
    return (
        (LessThan if tokens[2] == "<" else GreaterThan)(int(tokens[3]))
        if tokens
        else Always
    )


def parse_inst(text: str) -> Inst:
    tokens = text.strip().split()
    return Inst(parse_op(tokens[2:5]), parse_cond(tokens[5:]))


def parse(text: str) -> tuple[Inst, ...]:
    return tuple(map(parse_inst, text.strip().splitlines()))


ITEM_NUMBER: Final = 2026


def part_1(insts: Iterable[Inst]) -> int:
    return reduce(lambda acc, inst: inst.eval(acc), insts, ITEM_NUMBER)


def main() -> None:
    sample_insts = parse(SAMPLE)
    input_insts = parse(read_input(__file__))
    print("Part 1 Sample:", part_1(sample_insts))
    print("Part 1:", part_1(input_insts))


if __name__ == "__main__":
    main()
