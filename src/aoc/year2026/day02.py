# Copyright (c) 2026 Paul Saunders

import logging
from collections import Counter
from typing import Literal

LOG = logging.getLogger(__name__)

DISTANCES = {
    "r": {
        "r": 6,
        "o": 1,
        "y": 2,
        "g": 3,
        "b": 4,
        "v": 5,
    },
    "o": {
        "r": 5,
        "o": 6,
        "y": 1,
        "g": 2,
        "b": 3,
        "v": 4,
    },
    "y": {
        "r": 4,
        "o": 5,
        "y": 6,
        "g": 1,
        "b": 2,
        "v": 3,
    },
    "g": {
        "r": 3,
        "o": 4,
        "y": 5,
        "g": 6,
        "b": 1,
        "v": 2,
    },
    "b": {
        "r": 2,
        "o": 3,
        "y": 4,
        "g": 5,
        "b": 6,
        "v": 1,
    },
    "v": {
        "r": 1,
        "o": 2,
        "y": 3,
        "g": 4,
        "b": 5,
        "v": 6,
    },
}


def rearrange_program(program: str) -> str:
    stock = Counter(program[1:])

    out_program = "r"

    # Drain the original program
    while stock.total():
        current = out_program[-1]

        candidates = sorted(
            DISTANCES[current],
            key=DISTANCES[current].__getitem__,
            reverse=True,
        )

        for candidate in candidates:
            if stock[candidate] == 0:
                # None of these left
                continue

            stock[candidate] -= 1

            out_program += candidate
            break

    LOG.debug("Rearranged %s to %s", program, out_program)
    return out_program


def solve(
    puzzle: str, part: Literal["a", "b"], _runner: bool = False
) -> int | None:

    program = rearrange_program(puzzle) if part == "b" else puzzle

    position = "r"
    distance = 0

    for cmd in program:
        LOG.debug("Stepping from %s to %s", position, cmd)
        distance += DISTANCES[position][cmd]
        position = cmd

    return distance
