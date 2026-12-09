# Copyright (c) 2026 Paul Saunders

import logging
from collections import deque
from dataclasses import dataclass, field
from math import sqrt
from typing import Literal

LOG = logging.getLogger(__name__)


@dataclass
class LightData:
    neighbours: set[int] = field(default_factory=set)
    layer: int | None = None


@dataclass
class LightGrid:
    connections: dict[int, LightData] = field(default_factory=dict)
    origin: tuple[int, int] | None = None
    size: int | None = None
    anchors: dict[int, tuple[int, int]] = field(default_factory=dict)


def strip_onion_layers(airfield: LightGrid) -> int:

    for layer, expected_to_label in enumerate(
        [
            max(1, 4 * r - 4)
            for r in range(int(sqrt(len(airfield.connections))), 0, -2)
        ]
    ):
        LOG.debug("Layer %d: %d to label", layer, expected_to_label)
        lights_to_label = set()

        for light_no, light in airfield.connections.items():
            if light.layer is not None:
                continue
            connections = sum(
                airfield.connections[neighbour].layer is None
                for neighbour in light.neighbours
            )
            if connections < 4:
                # This is an edge, queue it for removal
                lights_to_label.add(light_no)

        assert len(lights_to_label) == expected_to_label, (
            f"Wanted to label {len(lights_to_label)} lights"
            f" rather than {expected_to_label}"
        )

        if expected_to_label == 1:
            return next(iter(lights_to_label))

        for light in lights_to_label:
            airfield.connections[light].layer = layer

    msg = "Couldn't find a light in the center of the square"
    raise ValueError(msg)


def triangulate(
    airfield: LightGrid,
    target: int,
) -> set[tuple[int, int]]:

    assert airfield.origin is not None
    assert airfield.size is not None

    queue = deque()
    visited = {target}
    distances = {
        1: 0,
        2: 0,
        3: 0,
    }

    queue.append((target, 0))
    while queue:
        node, distance = queue.popleft()
        if node in distances:
            distances[node] = distance

        for neighbour in airfield.connections[node].neighbours:
            if neighbour not in visited:
                queue.append((neighbour, distance + 1))
                visited.add(neighbour)

    diamonds = {
        1: set(),
        2: set(),
        3: set(),
    }
    for light, diamond in diamonds.items():
        size = distances[light]
        position = airfield.anchors[light]
        LOG.debug(
            "Making a diamond at layer %d of radius %d centred on %s",
            airfield.connections[light].layer,
            size,
            position,
        )
        for x in range(-size, size + 1):
            y = size - abs(x)
            diamond.add((x + position[0], y + position[1]))
            diamond.add((x + position[0], position[1] - y))

    intersections = diamonds[1] & diamonds[2] & diamonds[3]
    LOG.debug("%s", intersections)

    target_layer = airfield.connections[target].layer

    valid_intersections = set()
    for intersection in intersections:
        LOG.debug("Possible solution at %s", intersection)
        distance_to_edge = min(
            intersection[0] - airfield.origin[0],
            airfield.origin[0] + airfield.size - 1 - intersection[0],
            intersection[1] - airfield.origin[1],
            airfield.origin[1] + airfield.size - 1 - intersection[1],
        )
        LOG.debug(
            "Distance to edge is %d, target layer is %d",
            distance_to_edge,
            target_layer,
        )
        if distance_to_edge == target_layer:
            valid_intersections.add(intersection)

    return valid_intersections


def find_grid_origin(airfield: LightGrid) -> None:
    boxes: dict[int, set[tuple[int, int]]] = {
        1: set(),
        2: set(),
        3: set(),
    }

    if airfield.size is None:
        airfield.size = int(sqrt(len(airfield.connections)))

    for light in boxes:
        position = airfield.anchors[light]
        layer = airfield.connections[light].layer
        assert layer is not None
        x_min, x_max = (
            position[0] - (airfield.size - 1 - layer),
            (position[0] - layer),
        )
        y_min, y_max = (
            position[1] - (airfield.size - 1 - layer),
            (position[1] - layer),
        )
        LOG.debug(
            "Making a square of size %d for %d. x=%d..%d, y=%d..%d",
            layer,
            light,
            x_min,
            x_max,
            y_min,
            y_max,
        )

        box = {
            (x, y) for x in range(x_min, x_max + 1) for y in (y_min, y_max)
        } | {
            (x, y) for x in (x_min, x_max) for y in range(y_min, y_max + 1)
        }
        boxes[light] = box
        LOG.debug("Box: %s", box)

    origin_intersection = boxes[1] & boxes[2] & boxes[3]
    assert len(origin_intersection) == 1, (
        f"Found {len(origin_intersection)} possible origins"
    )
    origin = origin_intersection.pop()
    LOG.debug("Origin is at %s", origin)

    airfield.origin = origin


def taxicab_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def solve(
    puzzle: str, part: Literal["a", "b"], _runner: bool = False
) -> int | str | None:

    airfield = LightGrid()

    if _runner:
        airfield.anchors = {
            1: (47, 30),
            2: (29, 59),
            3: (56, 35),
        }
    else:
        airfield.anchors = {
            1: (11, 20),
            2: (10, 22),
            3: (12, 20),
        }

    for line in puzzle.splitlines():
        light_str, connections = line.split("-")
        light_no = int(light_str)

        for connection in map(int, connections.split(",")):
            if light_no not in airfield.connections:
                airfield.connections[light_no] = LightData({connection})
            else:
                airfield.connections[light_no].neighbours.add(connection)

            # Also add the reverse
            if connection not in airfield.connections:
                airfield.connections[connection] = LightData({light_no})
            else:
                airfield.connections[connection].neighbours.add(light_no)

    assert sqrt(len(airfield.connections)) == sqrt(
        len(airfield.connections)
    ), "Resulting map is not square"
    assert sqrt(len(airfield.connections)) % 2 == 1, (
        "Resulting map is not odd"
    )
    LOG.debug(
        "Parsed a %(n)dx%(n)d square",
        {"n": sqrt(len(airfield.connections))},
    )

    center_square = strip_onion_layers(airfield)

    if part == "a":
        return center_square

    find_grid_origin(airfield)

    target = 2026 if _runner else 7
    target_candidates = triangulate(
        airfield=airfield,
        target=target,
    )

    if len(target_candidates) == 1:
        result = target_candidates.pop()
        return f"{result[0]},{result[1]}"

    for neighbour in airfield.connections[target].neighbours:
        neighbour_candidates = triangulate(
            airfield=airfield, target=neighbour
        )
        for result_candidate in target_candidates:
            if any(
                taxicab_distance(neighbour_candidate, result_candidate) == 1
                for neighbour_candidate in neighbour_candidates
            ):
                return f"{result_candidate[0]},{result_candidate[1]}"

    return ""
