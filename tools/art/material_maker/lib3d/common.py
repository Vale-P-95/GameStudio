"""Shared pieces of the 3D material library. A family module (family_<name>.py, same folder)
exposes MATERIALS = {name: Material}. A recipe builds a Material Maker graph and ends with
graph.material(albedo, height, roughness, ...); build.py exports it and finishes the maps.
"""
import dataclasses
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from ptex import Graph, gradient, grey_ramp, hex_rgba  # noqa: E402,F401

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "assets", "art", "environments", "library3d")


@dataclasses.dataclass
class Material:
    recipe: object          # recipe(graph: Graph) -> None, ends with graph.material(...)
    tile_m: float           # metres covered by one repetition
    depth_m: float          # relief from the lowest joint to the highest point, for the parallax
    family: str             # "masonry", "wood", "roof", "ground"
    lands: tuple = ()       # stillmere, cedar_deep, hollow_plains, eight_vales, narrows, floe, scrivenhold
    note: str = ""          # one line, in Italian: what it is and where it goes
    cavity: float = 0.55    # how strongly the crevices are painted into the colour (0..1)
    saturation: float = 1.0 # final grade of the colour, before the cavities are painted
    value: float = 1.0      # final grade of the brightness
    ink: bool = True        # keep the darkest crevices at the sepia of the ink, never black
    runtime: int = 2048     # pixels of the game texture; use 4096 only when tile_m > 4
