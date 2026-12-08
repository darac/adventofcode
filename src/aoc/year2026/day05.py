# Copyright (c) 2026 Paul Saunders

import itertools
import logging
from collections import deque
from math import floor
from typing import Literal, NamedTuple

LOG = logging.getLogger(__name__)


class Instruction(NamedTuple):
    op: str
    a: int | None = None
    b: int | None = None

    @classmethod
    def from_line(cls, line: str) -> "Instruction":
        tokens = (
            line[1:-1]
            .replace("/", "/ ")
            .replace("*", "* ")
            .replace("->", " -> ")
            .split()
        )
        match tokens:
            case ["oct"] | ["bksp"]:
                return cls(tokens[0])
            case ["/" | "*" as op, a]:
                return cls(op, int(a))
            case [a, "->", b]:
                return cls("->", int(a), int(b))
            case [a]:
                return cls("num", int(a))
            case _:  # pragma: no cover
                msg = f"Unknown instruction: {line}"
                raise ValueError(msg)


def process_buttons(
    buttons: tuple[Instruction, ...], display: str = "0"
) -> str:

    for button in buttons:
        match button:
            case Instruction("bksp"):
                display = display[:-1]
                if display == "":
                    display = "0"
            case Instruction("oct"):
                display = format(int(display), "o")
            case Instruction("->", a, b):
                assert a is not None
                assert b is not None
                display = display.replace(str(a), str(b))
            case Instruction("/", a):
                assert a is not None
                display = str(floor(int(display) / a))
            case Instruction("*", a):
                assert a is not None
                display = str(int(display) * a)
            case Instruction("num", a):
                assert a is not None
                if display == "0":
                    display = str(a)
                else:
                    display += str(a)
            case _:  # pragma: no cover
                msg = f"Unknown instruction: {button}"
                raise ValueError(msg)

    return display


def solve(
    puzzle: str, part: Literal["a", "b"], _runner: bool = False
) -> int | None:

    buttons = [Instruction.from_line(button) for button in puzzle.split()]
    reachable_numbers = {"0"}

    if part == "a":
        for length in range(4):
            for button_list in itertools.product(buttons, repeat=length):
                result = process_buttons(button_list)
                LOG.debug("Checking %s => %s", button_list, result)
                reachable_numbers.add(result)
    else:
        work_queue = deque(["0"])

        # For each possible display value, work out what a button-press
        # would do to it. If a (display, button) combo produces a known
        # new display value, then discard that. Else, queue it to
        # discover what other values can be reached.
        while work_queue:
            LOG.debug(
                "%4d items in work_queue, %4d reachable numbers",
                len(work_queue),
                len(reachable_numbers),
            )
            display = work_queue.popleft()

            for button in buttons:
                new_display = process_buttons((button,), display)
                if not 0 <= int(new_display) <= 9999:
                    # The display can't hold more than 4 digits,
                    # so the previous display is retained
                    new_display = display

                if new_display not in reachable_numbers:
                    reachable_numbers.add(new_display)
                    work_queue.append(new_display)

    return sum(map(int, reachable_numbers))
