#!/usr/bin/env python3
"""Blocks the textures of the models that would sit uncompressed in video memory (E-134),
and those saved without their uid.

Reads the versioned .import files of assets/art. The pictures Godot takes out of the .glb on
each machine are not versioned: those are packed by tools/godot/memory_lens/import_compresso
and counted by tools/godot/verify_vram.
"""

import subprocess
import sys
from pathlib import Path

# VRAM Compressed and Basis Universal stay compressed in video memory.
PACKED = {"2", "4"}
# Small maps read as data, where blocks would change the values.
DATA = set(Path("tools/ci/texture_data_maps.txt").read_text(encoding="utf-8").split())


def main() -> int:
    listed = subprocess.run(
        ["git", "ls-files", "assets/art/*.png.import", "assets/art/*.jpg.import",
         "assets/art/*.webp.import"], capture_output=True, text=True, check=True
    ).stdout.split()
    bad = []
    lost = []
    flat = []
    for name in listed:
        if not Path(name).is_file() or name in DATA:
            continue
        text = Path(name).read_text(encoding="utf-8")
        if 'importer="texture"' not in text:
            continue
        mode = text.partition("\ncompress/mode=")[2].split("\n")[0]
        if mode not in PACKED:
            bad.append(name)
        # Without a uid in git every copy makes up its own, and the models imported before keep
        # asking for the old one ("invalid UID" at every start).
        if name.startswith("assets/art/3d/") and '\nuid="uid://' not in text:
            lost.append(name)
        if name.startswith("assets/art/3d/") and "\nmipmaps/generate=false" in text:
            flat.append(name)
    for name in flat:
        print(f"::error file={name}::Texture 3D senza mipmap: imposta mipmaps/generate=true.")
    for name in lost:
        print(f"::error file={name}::Manca la riga uid: salva il .import scritto da Godot.")
    for name in bad:
        print(f"::error file={name}::Texture 3D non compressa: imposta compress/mode=2 "
              "e compress/high_quality=true (docs/tech/memoria-texture.md).")
    print(f"check_texture_memory: {len(bad)} texture non compresse, {len(lost)} senza uid, "
          f"{len(flat)} senza mipmap")
    return 1 if bad or lost or flat else 0


if __name__ == "__main__":
    sys.exit(main())
