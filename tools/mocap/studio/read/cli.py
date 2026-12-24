"""Command line of the reader."""
from __future__ import annotations

import argparse
import json
import os
import sys

import cv2
import numpy as np

from ..motion import Motion
from . import board, build, check, draw, merge, observe


def _finish(out: str, take: Motion, pictures, extra, size, video: str) -> None:
    if not out.endswith(".npz"):
        out += ".npz"
    take.meta["source"] = os.path.abspath(video) if video else take.meta.get("source", "")
    take.meta["frames"] = build.write_pictures(out, pictures, extra["kp"], extra["vis"], size, take.names)
    take.save(out)
    print(json.dumps(check.measure(take, extra["kp"], extra["vis"])))


def run_video(video: str, out: str, fps: float = 30.0, hands: bool = True) -> None:
    """The `video` command."""
    frames, source_fps = observe.read_video(video)
    obs = observe.read_frames(frames, source_fps, hands=hands)
    take, seen, extra = build.motion_from_observation(obs, source_fps, fps)
    pictures = (frames[min(len(frames) - 1, int(round(t * source_fps)))] for t in take.meta["times"])
    take.meta["source_fps"] = source_fps
    _finish(out, take, pictures, extra, obs.size, video)


def run_merge(gem_path: str, video: str, out: str, offset: float | None = None, hands: bool = True) -> None:
    """The `merge` command."""
    gem = Motion.load(gem_path)
    frames, source_fps = observe.read_video(video)
    obs = observe.read_frames(frames, source_fps, hands=hands)
    take, seen, extra = merge.merge(gem, obs, source_fps, offset)
    pictures = (frames[int(np.clip(round(t * source_fps), 0, len(frames) - 1))] for t in take.meta["times"])
    take.meta["source_fps"] = source_fps
    height = np.ptp(seen.px[:, :, 1], axis=1).mean()
    if take.meta["camera_error_px"] > 0.08 * height:
        print(f"warning: take and video match badly ({take.meta['camera_error_px']} px): "
              "is it the same clip?", file=sys.stderr)
    _finish(out, take, pictures, extra, obs.size, video)


def run_image(image: str, out: str, panels: str, hands: bool = True) -> None:
    """The `image` command."""
    picture = cv2.imread(image)
    if picture is None:
        raise ValueError(f"cannot read {image}")
    cells = board.split(picture, panels)
    take, obs, extra = board.read_board(cells, hands=hands)
    _finish(out, take, cells, extra, obs.size, image)


def main(argv: list[str] | None = None) -> None:
    """Entry point of python -m tools.mocap.studio.read."""
    parser = argparse.ArgumentParser(prog="python -m tools.mocap.studio.read", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("video", help="clip -> take (MediaPipe only)")
    p.add_argument("clip")
    p.add_argument("out")
    p.add_argument("--fps", type=float, default=30.0)
    p = sub.add_parser("merge", help="GEM take + the same clip -> take (best path)")
    p.add_argument("gem", help="Motion file made by from_gem")
    p.add_argument("clip")
    p.add_argument("out")
    p.add_argument("--offset", type=float, help="second of the clip where the take starts (found by itself)")
    p = sub.add_parser("image", help="pose board -> key-pose take")
    p.add_argument("board")
    p.add_argument("out")
    p.add_argument("--panels", required=True, help="N or COLSxROWS")
    for p in sub.choices.values():
        p.add_argument("--no-hands", action="store_true")
    p = sub.add_parser("overlay", help="contact sheet of the frames with the skeleton and hidden joints")
    p.add_argument("take")
    p.add_argument("out")
    p.add_argument("--frames", type=int, default=8)
    p = sub.add_parser("check", help="print quality numbers of a take")
    p.add_argument("take")
    a = parser.parse_args(argv)
    if a.command == "video":
        run_video(a.clip, a.out, a.fps, not a.no_hands)
    elif a.command == "merge":
        run_merge(a.gem, a.clip, a.out, a.offset, not a.no_hands)
    elif a.command == "image":
        run_image(a.board, a.out, a.panels, not a.no_hands)
    elif a.command == "overlay":
        draw.sheet(a.take, a.out, a.frames)
    else:
        print(json.dumps(check.measure_file(a.take), indent=1))
