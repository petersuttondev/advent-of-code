from collections.abc import Iterable, Sequence
from typing import Final, NamedTuple, final, override

from aoc._util import read_input

# ------------------------------------------------------------------------------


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


@final
class Bound(NamedTuple):
    lower: int
    upper: int

    @override
    def __str__(self) -> str:
        return f"({self.lower}, {self.upper})"

    @property
    def nonempty(self) -> bool:
        return self.lower < self.upper


# ------------------------------------------------------------------------------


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


# ------------------------------------------------------------------------------


def merge_bounds(bounds: Iterable[Bound]) -> list[Bound]:
    bounds = sorted(bounds)
    if not bounds:
        return bounds
    merged = [bounds[0]]
    for bound in bounds[1:]:
        last = merged[-1]
        if bound.lower <= last.upper:
            merged[-1] = Bound(last.lower, max(bound.upper, last.upper))
        else:
            merged.append(bound)
    return merged


def calc_input_bounds(inst: Inst, output_bound: Bound) -> list[Bound]:
    op_1 = inst.op.uneval(output_bound.lower)
    op_2 = inst.op.uneval(output_bound.upper)
    lower_op, upper_op = sorted((op_1, op_2))
    del op_1, op_2
    match inst.cond:
        case AlwaysType():
            bounds = (Bound(lower_op, upper_op),)
        case LessThan(lt):
            bounds = (
                Bound(lower_op, min(upper_op, lt)),
                Bound(max(output_bound.lower, lt - 1), output_bound.upper),
            )
        case GreaterThan(gt):
            bounds = (
                Bound(max(lower_op, gt), upper_op),
                Bound(output_bound.lower, min(output_bound.upper, gt + 1)),
            )
    return merge_bounds(bound for bound in bounds if bound.nonempty)


def _cache(
    cache: dict[int, dict[Bound, list[Bound]]],
    index: int,
    output_bound: Bound,
    input_bounds: list[Bound],
) -> None:
    if (inst_cache := cache.get(index)) is None:
        cache[index] = {output_bound: input_bounds}
        return
    if (input_bounds_cache := inst_cache.get(output_bound)) is None:
        inst_cache[output_bound] = input_bounds
        return
    input_bounds_cache.extend(input_bounds)
    inst_cache[output_bound] = merge_bounds(input_bounds_cache)


def _find_input_bounds(
    insts: Sequence[Inst],
    index: int,
    output_bound: Bound,
    cache: dict[int, dict[Bound, list[Bound]]],
) -> list[Bound]:
    if (inst_cache := cache.get(index)) is not None and (
        input_bounds := inst_cache.get(output_bound)
    ) is not None:
        return input_bounds
    if index == -1:
        _cache(cache, index, output_bound, input_bounds := [output_bound])
        return input_bounds
    input_bounds = merge_bounds(
        prev_output_bound
        for input_bound in calc_input_bounds(insts[index], output_bound)
        for prev_output_bound in _find_input_bounds(
            insts,
            index - 1,
            input_bound,
            cache,
        )
    )
    _cache(cache, index, output_bound, input_bounds)
    return input_bounds


def find_input_bounds(insts: Sequence[Inst], item_id: int) -> list[Bound]:
    return _find_input_bounds(
        insts,
        len(insts) - 1,
        Bound(item_id - 1, item_id + 1),
        {},
    )


def count_location_ids(insts: Sequence[Inst], item_id: int) -> int:
    return sum(
        upper - lower - 1 for lower, upper in find_input_bounds(insts, item_id)
    )


# ------------------------------------------------------------------------------

ITEM_NUMBER: Final = 2026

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


def main() -> None:
    print(count_location_ids(parse(SAMPLE), ITEM_NUMBER))
    print(count_location_ids(parse(read_input(__file__)), ITEM_NUMBER))


if __name__ == "__main__":
    main()
