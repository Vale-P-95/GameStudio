# PROTOTYPE - NOT FOR PRODUCTION
"""Compares the pictures of land_trial.gd: compare.py <folder> <land>. Prints one row per view."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

folder, land = Path(sys.argv[1]), sys.argv[2]
rows = json.loads((folder / f"{land}_shots.json").read_text())["views"]


def load(view: str, kind: str) -> np.ndarray:
    return np.asarray(Image.open(folder / f"{view}_{kind}.png").convert("RGB"), dtype=np.int16)


def gap(a: np.ndarray, b: np.ndarray) -> str:
    d = np.abs(a - b).max(axis=2)
    return f"max {d.max():3d}  mean {d.mean():.3f}  over 8: {(d > 8).mean() * 100:.3f}%"


for view, row in rows.items():
    stream, full, again = (load(view, k) for k in ("stream", "full", "again"))
    print(f"{view:18} textures {row['full_mb']:.0f} -> {row['stream_mb']:.0f} MB, all {row['full_total_mb']:.0f} -> {row['stream_total_mb']:.0f} MB")
    print(f"{'':18} streamed vs full: {gap(stream, full)}")
    print(f"{'':18} streamed twice:   {gap(stream, again)}")
