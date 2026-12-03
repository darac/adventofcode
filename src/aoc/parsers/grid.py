# Copyright (c) 2015-2026 Paul Saunders
# Types
type Point = tuple[int, int]
type Grid = dict[Point, str]


def grid_of_chars(puzzle: str) -> tuple[Grid, int, int]:
    """Turn a puzzle string into a 2d-grid, using split()

    Args:
        puzzle (str): a puzzle string

    Returns:
        tuple[Grid, int, int]: The grid, the X size and the Y size
    """
    result = {}
    lines = puzzle.splitlines()
    rows = len(lines)
    cols = len(lines[0])
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            result[(row, col)] = char

    return result, cols, rows
