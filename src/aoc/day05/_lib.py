import re
from collections.abc import Iterable, Iterator, Sequence
from itertools import product
from typing import Final, NamedTuple, final, override


@final
class NoOp(NamedTuple):
    @override
    def __str__(self) -> str:
        return "[]"

    def __call__(self, acc: int) -> int:
        return acc


no_op: Final = NoOp()


@final
class PushOp(NamedTuple):
    arg: int

    @override
    def __str__(self) -> str:
        return f"[{self.arg}]"

    def __call__(self, acc: int) -> int:
        return acc * 10 + self.arg


@final
class MulOp(NamedTuple):
    arg: int

    @override
    def __str__(self) -> str:
        return f"[*{self.arg}]"

    def __call__(self, acc: int) -> int:
        return acc * self.arg


@final
class DivOp(NamedTuple):
    arg: int

    @override
    def __str__(self) -> str:
        return f"[/{self.arg}]"

    def __call__(self, acc: int) -> int:
        return acc // self.arg


@final
class SubOp(NamedTuple):
    arg_1: str
    arg_2: str

    @override
    def __str__(self) -> str:
        return f"[{self.arg_1}->{self.arg_2}]"

    def __call__(self, acc: int) -> int:
        return int(str(acc).replace(self.arg_1, self.arg_2))


@final
class OctOp(NamedTuple):
    @override
    def __str__(self) -> str:
        return "[oct]"

    def __call__(self, acc: int) -> int:
        return sum(int(c) * 10**i for i, c in enumerate(oct(acc)[2:][::-1]))


oct_op: Final = OctOp()


@final
class PopOp(NamedTuple):
    @override
    def __str__(self) -> str:
        return "[bksp]"

    def __call__(self, acc: int) -> int:
        return acc // 10


pop_op: Final = PopOp()

type Op = NoOp | PushOp | MulOp | DivOp | SubOp | OctOp | PopOp

_match_button: Final = re.compile(
    r"""
        \A \[ (?:
        (?P<push> \d )
        | (?: \* (?P<mul> \d ) )
        | (?: / (?P<div> \d ) )
        | (?: (?P<sub_from> \d ) -> (?P<sub_to> \d ) )
        | (?P<oct> oct )
        | (?P<pop> bksp )
        ) \] \z
    """,
    flags=re.ASCII | re.VERBOSE,
).fullmatch


def _parse_op(text: str) -> Op:
    if (match := _match_button(text)) is None:
        raise ValueError
    match match.groupdict(None):
        case {"push": str() as arg}:
            return PushOp(int(arg))
        case {"mul": str() as arg}:
            return MulOp(int(arg))
        case {"div": str() as arg}:
            return DivOp(int(arg))
        case {"sub_from": str() as arg_1, "sub_to": str() as arg_2}:
            return SubOp(arg_1, arg_2)
        case {"oct": str()}:
            return oct_op
        case {"pop": str()}:
            return pop_op
        case _:
            raise ValueError


def parse_ops(text: str) -> tuple[Op, ...]:
    return tuple(map(_parse_op, text.split()))


def format_ops(ops: Iterable[Op]) -> str:
    return " ".join(map(str, ops))


def iter_values_reachable_by_up_to_3_ops(ops: Iterable[Op]) -> Iterator[int]:
    reachable: set[int] = set()
    ops = (no_op, *ops)
    for op_1, op_2, op_3 in product(ops, ops, ops):
        value = op_3(op_2(op_1(0)))
        if value not in reachable:
            reachable.add(value)
            yield value


def get_sum_of_values_reachable_by_up_to_3_ops(ops: Iterable[Op]) -> int:
    return sum(iter_values_reachable_by_up_to_3_ops(ops))


def _find_reachable_values_less_than_10_000(
    ops: Sequence[Op], acc: int, reachable: set[int]
) -> None:
    for op in ops:
        next_acc = op(acc)
        if next_acc <= 9999 and next_acc not in reachable:
            reachable.add(next_acc)
            _find_reachable_values_less_than_10_000(ops, next_acc, reachable)


def find_reachable_values_less_than_10_000(ops: Sequence[Op]) -> set[int]:
    reachable = {0}
    _find_reachable_values_less_than_10_000(ops, 0, reachable)
    return reachable

def get_sum_of_reachable_values_less_than_10_000(ops: Sequence[Op]) -> int:
    return sum(find_reachable_values_less_than_10_000(ops))
