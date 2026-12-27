#!/usr/bin/env python3
"""Turns the roads found by village_life_shots ("roads") into the "ways" of a village.

  village_roads.py <land> <land_roads.json>     writes ways, links, "by" and "home_by"
  village_roads.py <land>                       only puts the file in order

Run it from the root of the repository after every change of places, homes or props.
"""

import json
import math
import sys
from pathlib import Path

# Points closer than this are one (m).
SAME = 0.08


def compact(value, depth=0) -> str:
    """JSON with tabs, where what fits in a line stays in a line."""
    flat = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or len(flat) + depth * 4 <= 150:
        return flat
    pad = "\t" * (depth + 1)
    if isinstance(value, dict):
        rows = [f"{pad}{json.dumps(k)}: {compact(v, depth + 1)}" for k, v in value.items()]
        return "{\n" + ",\n".join(rows) + "\n" + "\t" * depth + "}"
    rows = [pad + compact(v, depth + 1) for v in value]
    return "[\n" + ",\n".join(rows) + "\n" + "\t" * depth + "]"


class Graph:
    def __init__(self):
        self.points: dict[str, list[float]] = {}
        self.links: set[tuple[str, str]] = set()

    def node(self, at: list[float], exact: bool) -> str:
        reach = 0.02 if exact else SAME
        for name, other in self.points.items():
            if math.dist(at[:2], other[:2]) < reach and abs(at[2] - other[2]) < 0.6:
                return name
        name = f"w{len(self.points) + 1}"
        self.points[name] = at
        return name


def steps_of(person: dict) -> list[list[dict]]:
    return [part["steps"] for part in person["day"]] if "day" in person else [person["steps"]]


def main() -> None:
    land = sys.argv[1]
    path = Path(f"src/levels/{land}/data/{land}_people.json")
    data = json.loads(path.read_text())
    if len(sys.argv) > 2:
        graph = Graph()
        walks = [w for w in json.loads(Path(sys.argv[2]).read_text()) if w["road"]]
        people = {p["id"]: p for p in data["people"]}
        # Places first: the roads between them pass exactly there.
        for walk in walks:
            for end, at in ((walk["from"], walk["road"][0]), (walk["to"], walk["road"][-1])):
                name = graph.node(at, True)
                person = people[walk["id"]]
                if end == "home":
                    person["home_by"] = name
                else:
                    steps_of(person)[int(end[0])][int(end[1])]["by"] = name
        for walk in walks:
            road = walk["road"]
            last = len(road) - 1
            names = [graph.node([float(n) for n in p], i in (0, last)) for i, p in enumerate(road)]
            graph.links |= {tuple(sorted(pair)) for pair in zip(names, names[1:]) if pair[0] != pair[1]}
        data["ways"] = {name: at[:3] for name, at in graph.points.items()}
        data["links"] = sorted(map(list, graph.links), key=lambda pair: [int(n[1:]) for n in pair])
        print(land, len(graph.points), "points,", len(graph.links), "links")
    path.write_text(compact(data) + "\n")


if __name__ == "__main__":
    main()
