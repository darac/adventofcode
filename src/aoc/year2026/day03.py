# Copyright (c) 2026 Paul Saunders

import itertools
import logging
from typing import Literal

import aoc.parsers.grid

LOG = logging.getLogger(__name__)


def is_tree_square(
    grid: aoc.parsers.grid.Grid,
    rows: int,
    cols: int,
    top_left: aoc.parsers.grid.Point,
    top_right: aoc.parsers.grid.Point,
) -> bool:
    """Check if the given coordinates form a square of trees."""

    # Rows, columns.
    vector: tuple[int, int] = (
        top_right[0] - top_left[0],
        top_right[1] - top_left[1],
    )

    LOG.debug(
        "Checking square with top left (%s, %s) and top right (%s, %s),"
        " vector (%s, %s)",
        top_left[0],
        top_left[1],
        top_right[0],
        top_right[1],
        vector[0],
        vector[1],
    )

    bottom_left: aoc.parsers.grid.Point = (
        top_left[0] + vector[1],
        top_left[1] - vector[0],
    )
    if (
        bottom_left[0] < 0
        or bottom_left[1] < 0
        or bottom_left[0] >= rows
        or bottom_left[1] >= cols
    ):
        LOG.debug(
            "  Bottom left (at (%s, %s)) is out of bounds",
            bottom_left[0],
            bottom_left[1],
        )
        return False

    bottom_right: aoc.parsers.grid.Point = (
        top_right[0] + vector[1],
        top_right[1] - vector[0],
    )
    if (
        bottom_right[0] < 0
        or bottom_right[1] < 0
        or bottom_right[0] >= rows
        or bottom_right[1] >= cols
    ):
        LOG.debug(
            "  Bottom right (at (%s, %s)) is out of bounds",
            bottom_right[0],
            bottom_right[1],
        )
        return False
    LOG.debug(
        "  Bottom left is (%s, %s), bottom right is (%s, %s)",
        bottom_left[0],
        bottom_left[1],
        bottom_right[0],
        bottom_right[1],
    )
    return grid.get(bottom_left) == "#" and grid.get(bottom_right) == "#"


def pairwise_scan(
    trees: list[aoc.parsers.grid.Point],
    grid: aoc.parsers.grid.Grid,
    rows: int,
    cols: int,
) -> int:

    squares = 0
    for tree1, tree2 in itertools.combinations(trees, 2):
        if tree2[0] < tree1[0] or tree2[1] <= tree1[1]:
            # Only check squares in the "down-right" direction.
            continue

        if is_tree_square(grid, rows, cols, tree1, tree2):
            LOG.debug("Found square at %s and %s", tree1, tree2)
            squares += 1

    return squares


def solve(
    puzzle: str, part: Literal["a", "b"], _runner: bool = False
) -> int | None:

    LOG.debug("\n%s", puzzle)
    grid, cols, rows = aoc.parsers.grid.grid_of_chars(puzzle)
    squares = 0
    trees = []

    for top_left in itertools.product(range(rows), range(cols)):
        if grid.get(top_left) == ".":
            continue

        if part == "b":
            trees.append(top_left)
            continue

        if top_left[0] == rows - 1 or top_left[1] == cols - 1:
            # Skip the right and bottom edges.
            continue

        max_size = min(rows - top_left[0], cols - top_left[1])

        # This is a tree and the top-left corner. Check for 2-size
        # squares, 3-size squares etc, up to the maximum size that
        # fits in the grid.
        LOG.debug(
            "Checking for squares starting at %s, max size %d",
            top_left,
            max_size,
        )
        for size in range(1, max_size):
            top_right = (top_left[0], top_left[1] + size)
            LOG.debug(
                "Checking square with top right at (%s, %s)",
                top_right[0],
                top_right[1],
            )
            if grid.get(top_right) != "#":
                LOG.debug(
                    "  Top right (at %s) is not a tree, skipping",
                    top_right,
                )
                continue
            if is_tree_square(
                grid,
                rows,
                cols,
                top_left,
                (top_left[0], top_left[1] + size),
            ):
                LOG.debug("Found square of size %d at %s", size, top_left)
                squares += 1

    if part == "b":
        LOG.debug("Found %d trees, scanning for squares", len(trees))
        squares = pairwise_scan(trees, grid, rows, cols)

    return squares
