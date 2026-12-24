"""Retargeting: captured motion (studio Motion, stage "capture") onto a game skeleton (.glb)."""
from .clip import export_glb, import_glb
from .rig import Rig, load_rig
from .solve import retarget

__all__ = ["Rig", "load_rig", "retarget", "export_glb", "import_glb"]
