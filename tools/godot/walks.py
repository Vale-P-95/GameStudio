#!/usr/bin/env python3
"""Walks every land with land_walks and puts the results in one table.

Usage, from the root of the project:
  walks.py <out> [land ...] [--noblend] [--godot "<command>"] [--size 1280x720] [--nojpg]

Each walk is a line of walks.json: path of the layout, metre it starts from, hour, frames, words.
`force` is the sum of all the sudden changes (the lower the better), `jumps` the frames in which
the picture changes all at once. Run it before and after a change, on the same machine, and
compare the two tables (`walks.py --compare <before> <after>`).
"""

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WALKS = json.loads((ROOT / "tools/godot/walks.json").read_text())
COLUMNS = ["crowded", "force", "draws", "triangles", "video_mb"]


def read(folder: Path) -> dict[str, dict]:
    rows = {}
    for report in sorted(folder.glob("*/*/report.json")):
        data = json.loads(report.read_text())
        data.update(data.pop("costs"))
        rows[f"{report.parent.parent.name}/{report.parent.name}"] = data
    return rows


def table(before: dict, after: dict | None = None) -> str:
    head = ["walk"] + COLUMNS
    lines = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for name, row in before.items():
        cells = [name]
        for column in COLUMNS:
            cell = f"{row[column]:.0f}"
            if after and name in after:
                cell += f" → {after[name][column]:.0f}"
            cells.append(cell)
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("wanted", nargs="*")
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--noblend", action="store_true")
    parser.add_argument("--nojpg", action="store_true")
    parser.add_argument("--who", action="store_true")
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--project", type=Path, default=ROOT, help="another copy to walk")
    parser.add_argument("--together", type=int, default=1, help="lands walked at the same time")
    parser.add_argument("--size", default="1280x720")
    asked = parser.parse_args()
    if asked.compare:
        print(table(read(asked.out), read(Path(asked.wanted[0]))))
        return 0
    lands = asked.wanted or list(WALKS)
    words = [w for w in ("noblend", "nojpg", "who") if getattr(asked, w)]

    def walk(land: str) -> None:
        out = (asked.out / land).resolve()
        out.mkdir(parents=True, exist_ok=True)
        command = [
            *asked.godot.split(), "--path", str(asked.project.resolve()),
            "--rendering-method", "forward_plus", "--fixed-fps", "30", "--resolution", asked.size,
            "res://tools/godot/land_walks.tscn", "--", str(out), land, "all", *words,
        ]
        with (out / "log.txt").open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=False)

    with ThreadPoolExecutor(asked.together) as pool:
        list(pool.map(walk, lands))
    failed = [
        f"{land}/{name}"
        for land in lands
        for name in WALKS[land]
        if not (asked.out / land / name / "report.json").exists()
    ]
    print(table(read(asked.out)))
    if failed:
        print("no report from: " + ", ".join(failed), file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
