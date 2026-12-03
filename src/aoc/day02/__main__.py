from collections.abc import Iterable, Mapping
from functools import reduce
from typing import Final

from aoc._util import read_input

_WAYPOINTS: Final[Mapping[str, int]] = {
    name: position for position, name in enumerate("roygbv")
}

_WAYPOINT_COUNT: Final = len(_WAYPOINTS)


def _parse_program(text: str) -> tuple[int, ...]:
    return tuple(_WAYPOINTS[c] for c in text)


def _read_program(name: str | None = None) -> tuple[int, ...]:
    return _parse_program(read_input(__file__, input_name=name))


def _calc_distance(program: Iterable[int]) -> int:
    w = _WAYPOINT_COUNT
    return reduce(
        # d: distance, n: next position
        lambda d, n: d + w + (n - d) % -w,
        program,
        0,
    )


def _part_1_samples() -> None:
    samples = ("obbvb", "roygbv", "vbgyor", "vvvvvv")
    for program_text in samples:
        distance = _calc_distance(_parse_program(program_text))
        print(f"Sample {program_text}: {distance}")


def _find_max_distance(program: Iterable[int]) -> int:
    w = _WAYPOINT_COUNT
    return _calc_distance(
        sorted(
            program,
            key=lambda instruction: (w - instruction) % w,
        )
    )


def _part_2_samples() -> None:
    samples = ("vrvbvg", "groovyyoyo", "roygbvroygbvroygbv")
    for program_text in samples:
        distance = _find_max_distance(_parse_program(program_text))
        print(f"Sample {program_text}: {distance}")


def _main(part_1: bool = True, part_2: bool = True) -> None:
    program = _read_program()
    if part_1:
        print("Part 1")
        _part_1_samples()
        print(f"Solution: {_calc_distance(program)}")
    if part_2:
        print("Part 2")
        _part_2_samples()
        print(f"Solution: {_find_max_distance(program)}")


if __name__ == "__main__":
    _main()
