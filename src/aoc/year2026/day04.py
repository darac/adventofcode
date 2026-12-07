# Copyright (c) 2026 Paul Saunders

import logging
from itertools import cycle
from typing import Literal

LOG = logging.getLogger(__name__)


def printer_provides_label(buffer: str, target_label: str) -> bool:
    LOG.debug("  Buffer: %s, Target label: %s", buffer, target_label)
    for i, (printer_char, check_char) in enumerate(
        zip(cycle(buffer), target_label)
    ):
        if (
            check_char != "?"
            and printer_char != "?"
            and printer_char != check_char
        ):
            LOG.debug(
                "  At position %s, buffer char %s"
                " does not match label char %s",
                i,
                printer_char,
                check_char,
            )
            return False
    return True


def roll_potato(size: int, barcode: str) -> str:
    potato = ["?"] * size
    for i, char in enumerate(barcode):
        if char != "?" and potato[i % size] == "?":
            # Successfully impress this character over a wildcard
            potato[i % size] = char
        elif char != "?" and potato[i % size] != char:
            # Conflict, cannot impress this character
            return ""
    return "".join(potato)


def find_potato_instructions(line: str) -> int:
    for i in range(1, len(line) + 1):
        if potato := roll_potato(i, line):
            LOG.debug("Found valid potato for line %s: %s", potato, line)
            assert printer_provides_label(potato, line)
            assert printer_provides_label(potato.replace("?", "q"), line)
            return len(potato)
    LOG.debug("No valid potato found for line %s", line)
    msg = f"No valid potato found for line {line}"
    raise ValueError(msg)


def solve(
    puzzle: str, part: Literal["a", "b"], _runner: bool = False
) -> int | None:
    instructions = 0

    if part == "a":
        for line in puzzle.splitlines():
            LOG.debug("Checking line: %s", line)
            instructions += find_potato_instructions(line)
    else:
        line = "".join(puzzle.splitlines())
        instructions = find_potato_instructions(line)

    LOG.debug("Instructions: %d", instructions)
    return instructions
