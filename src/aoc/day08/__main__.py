from itertools import count
from math import ceil, sqrt
from typing import Final, NamedTuple, final

from aoc._util import read_input

_SAMPLE: Final = """
    Seed: abcde
    Password start: 60
    Password length: 8
"""


@final
class Context(NamedTuple):
    seed: str
    password_start: int
    password_length: int


def parse(text: str, offset: int = 0) -> Context:
    seed, password_start, password_length = (
        line.split()[-1] for line in text.strip().splitlines()
    )
    return Context(seed, int(password_start) + offset, int(password_length))


def calc_i(s: int, n: float) -> float:
    return (n * (n + 1)) / 2 + s


def calc_m(s: int, i: int) -> float:
    return (-1 + sqrt(1 + 8 * (i - s))) / 2


def get_letter(s: int, i: int, cache: dict[int, str]) -> str:
    if (l := cache.get(i)) is not None:
        return l
    m = calc_m(s, i)
    n = ceil(m)
    j = calc_i(s, n)
    assert j.is_integer()
    k = n + int(j) - i
    l = get_letter(s, k, cache)
    cache[k] = l
    return l


def derive_password(ctx: Context) -> str:
    cache = {i: l for i, l in enumerate(ctx.seed, start=1)}
    s = len(ctx.seed)
    return "".join(
        get_letter(s, i, cache)
        for i in range(
            ctx.password_start, ctx.password_start + ctx.password_length
        )
    )


def main() -> None:
    ctx = parse(_SAMPLE)
    print(derive_password(ctx))
    ctx = parse(read_input(__file__))
    print(derive_password(ctx))
    offset = 100000000000000
    ctx = parse(_SAMPLE, offset)
    print(derive_password(ctx))
    ctx = parse(read_input(__file__), offset)
    print(derive_password(ctx))



if __name__ == "__main__":
    main()
