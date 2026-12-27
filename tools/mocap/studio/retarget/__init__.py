"""Retargeting: captured motion (studio Motion, stage "capture") onto a game skeleton (.glb)."""
from .body import capsules, check, fix
from .clip import export_clips, export_glb, import_glb
from .phases import cut
from .rig import Rig, load_rig
from .solve import retarget

__all__ = ["Rig", "load_rig", "retarget", "export_glb", "export_clips", "import_glb",
           "capsules", "check", "fix", "cut"]
