#!/usr/bin/env python3
"""Every ground layer of a land must have one size: Terrain3D keeps them in one array and shows a
checkerboard when they differ. The unit test sees the textures already shrunk by the CI, where
1536 and 2048 become the same: this reads the painted files. Needs the LFS files, no libraries."""

import json
import struct
import sys
from pathlib import Path

GROUND = Path("assets/art/environments/ground")
KINDS = ("albedo_height", "normal_rough")


def webp_size(path: Path) -> tuple[int, int]:
    head = path.read_bytes()[:30]
    if head[:4] != b"RIFF" or head[8:12] != b"WEBP":
        raise ValueError(f"{path}: not a webp file (LFS pointer?)")
    kind = head[12:16]
    if kind == b"VP8X":
        return (
            int.from_bytes(head[24:27], "little") + 1,
            int.from_bytes(head[27:30], "little") + 1,
        )
    if kind == b"VP8L":
        bits = struct.unpack("<I", head[21:25])[0]
        return (bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1
    width, height = struct.unpack("<HH", head[26:30])
    return width & 0x3FFF, height & 0x3FFF


def wrong_lands(root: Path) -> list[str]:
    wrong = []
    for table in sorted(root.glob("*/ground.json")):
        sizes: dict[tuple[int, int], list[str]] = {}
        for layer in json.loads(table.read_text()):
            for kind in KINDS:
                name = f"{layer}_{kind}.webp"
                sizes.setdefault(webp_size(table.parent / name), []).append(name)
        if len(sizes) > 1:
            wrong.append(f"{table.parent.name}: {sizes}")
    return wrong


if __name__ == "__main__":
    found = wrong_lands(GROUND)
    for line in found:
        print(f"::error::Strati di terreno di misura diversa, {line}")
    print(f"check_ground_sizes: {len(found)} terre con strati di misura diversa")
    sys.exit(1 if found else 0)
