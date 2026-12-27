"""The motion file every stage of the studio reads and writes (.npz, numpy only).

Space: metres, Y up, the character faces +Z, the ground is y = 0 (glTF/Godot convention).
Rotations are unit quaternions (x, y, z, w): the *world* rotation of a joint measured as a
change from its rest pose, so identity means "as at rest" whatever the bone axes are.
The same format holds the captured skeleton (stage "capture") and a game rig (stage "rig").
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

import numpy as np

CONTACTS = ("foot_l", "foot_r", "hand_l", "hand_r")

REPO = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GAME = ("assets", "src")  # folders of the repository the studio never writes into


def check_target(target, *sources) -> None:
    """Raise ValueError when writing `target` would overwrite a source file or a game file."""
    real = os.path.realpath(target)
    if any(real == os.path.realpath(s) for s in sources):
        raise ValueError(f"refusing to overwrite the input file: {target}")
    for folder in GAME:
        if (real + os.sep).lower().startswith((os.path.join(REPO, folder) + os.sep).lower()):
            raise ValueError(f"refusing to write inside {folder}/ of the game: {target} (choose another folder)")


@dataclass
class Motion:
    """One take. T frames, J joints."""

    fps: float
    names: list[str]
    parents: np.ndarray  # [J] int, -1 for a root
    rest_pos: np.ndarray  # [J,3] world joint positions at rest
    pos: np.ndarray  # [T,J,3] world joint positions
    rot: np.ndarray  # [T,J,4] world rotation from rest
    conf: np.ndarray  # [T,J] 0..1, how much the source saw the joint
    contacts: np.ndarray  # [T,4] bool, in CONTACTS order
    keyposes: np.ndarray = field(default_factory=lambda: np.zeros(0, int))  # frame indices
    meta: dict = field(default_factory=dict)  # stage, source video, rig profile, events, notes

    @property
    def frames(self) -> int:
        """Number of frames."""
        return len(self.pos)

    def hidden(self, threshold: float = 0.5) -> np.ndarray:
        """[T,J] bool: joints the source did not really see (guessed, not measured)."""
        return self.conf < threshold

    def index(self, name: str) -> int:
        """Joint index by name."""
        return self.names.index(name)

    def validate(self) -> None:
        """Raise ValueError when shapes or values break the contract."""
        t, j = self.pos.shape[:2]
        want = {"parents": (j,), "rest_pos": (j, 3), "pos": (t, j, 3), "rot": (t, j, 4),
                "conf": (t, j), "contacts": (t, len(CONTACTS))}
        for key, shape in want.items():
            if getattr(self, key).shape != shape:
                raise ValueError(f"{key}: shape {getattr(self, key).shape}, expected {shape}")
        if len(self.names) != j:
            raise ValueError("names and pos disagree")
        if not np.isfinite(self.pos).all() or not np.isfinite(self.rot).all():
            raise ValueError("non finite values")
        if np.abs(np.linalg.norm(self.rot, axis=-1) - 1).max() > 1e-3:
            raise ValueError("rot holds non unit quaternions")

    def save(self, path: str) -> None:
        """Write the take."""
        self.validate()
        check_target(path)
        np.savez_compressed(path, fps=self.fps, names=np.array(self.names), parents=self.parents,
                            rest_pos=self.rest_pos, pos=self.pos, rot=self.rot, conf=self.conf,
                            contacts=self.contacts, keyposes=self.keyposes, meta=json.dumps(self.meta))

    @classmethod
    def load(cls, path: str) -> "Motion":
        """Read a take written by save()."""
        with np.load(path, allow_pickle=False) as d:
            take = cls(float(d["fps"]), [str(n) for n in d["names"]], d["parents"], d["rest_pos"],
                       d["pos"], d["rot"], d["conf"], d["contacts"], d["keyposes"], json.loads(str(d["meta"])))
        take.validate()
        return take
