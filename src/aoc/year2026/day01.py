# Copyright (c) 2026 Paul Saunders

import logging
from collections import Counter
from math import prod
from typing import Literal

LOG = logging.getLogger(__name__)


def solve(
    puzzle: str, part: Literal["a", "b"], _runner: bool = False
) -> int | None:
    containers = Counter(map(int, list(puzzle.splitlines())))

    if part == "a":
        return prod(cid for (cid, count) in containers.most_common(3))

    return prod(cid for (cid, count) in containers.most_common()[:-4:-1])
