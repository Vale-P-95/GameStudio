"""Clips on the real character next to the source video, same frame timing.

python -m tools.mocap.studio.render --video v.mp4 --sync take.npz --kp2d take.kp2d.npz \
    --clip prima=a.glb --clip dopo=b.glb --out DIR/name [--views match,side,front] [--frames 0:131]

Needs bpy, numpy, scipy, opencv, Pillow and ffmpeg. For each view writes <out>_<view>.mp4,
<out>_<view>_half.mp4 and <out>_<view>_sheet.jpg. `match` is one still camera fitted to the
video's 2D points (video | clips | last clip over the video); `zoom` is the same, cropped on the
character; the others (side, right, left, front, back, threequarter) follow the hips.
--sync is the capture .npz of the same take: its meta["times"] says which video second each clip
frame shows. Without it the clip starts at --offset and runs at 30 fps.
The number under a clip is the height of its lowest vertex (negative: through the ground).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ..motion import check_target
from . import camera as cam
from .scene import Stage

CHARACTER = Path(__file__).resolve().parents[4] / "assets/art/3d/characters/wren/char_wren_v01.glb"


def video_frames(path: str, times: np.ndarray) -> tuple[list[np.ndarray], float]:
    """(RGB frame nearest to each time, video fps)."""
    capture = cv2.VideoCapture(path)
    fps = capture.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, image = capture.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    if not frames:
        raise ValueError(f"cannot read {path}")
    index = np.clip(np.round(times * fps).astype(int), 0, len(frames) - 1)
    return [frames[i] for i in index], fps


def label(image: Image.Image, text: str, bottom: str = "") -> Image.Image:
    draw, font = ImageDraw.Draw(image), ImageFont.load_default(size=18)
    for line, y in ((text, 4), (bottom, image.height - 26)):
        if line:
            box = draw.textbbox((6, y), line, font=font)
            draw.rectangle((box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3), fill=(0, 0, 0))
            draw.text((6, y), line, fill=(255, 255, 255), font=font)
    return image


def grid(panels: list[Image.Image], columns: int) -> Image.Image:
    w, h = panels[0].size
    rows = (len(panels) + columns - 1) // columns
    out = Image.new("RGB", (w * columns, h * rows), (40, 40, 40))
    for i, p in enumerate(panels):
        out.paste(p, (i % columns * w, i // columns * h))
    return out


def encode(folder: Path, out: str, fps: float) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", str(folder / "%05d.jpg"),
                    "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-crf", "21",
                    "-pix_fmt", "yuv420p", "-threads", "2", out], check=True)


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m tools.mocap.studio.render", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", required=True)
    ap.add_argument("--clip", action="append", required=True, help="label=file.glb, repeatable")
    ap.add_argument("--out", required=True, help="output prefix")
    ap.add_argument("--character", default=str(CHARACTER))
    ap.add_argument("--sync", help="capture .npz with meta times")
    ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("--kp2d", help="2D points of the take (needed by match and zoom)")
    ap.add_argument("--views", default="match,side,front")
    ap.add_argument("--frames", default="", help="first:last clip frame")
    ap.add_argument("--sheet-step", type=int, default=4)
    ap.add_argument("--sheet-only", action="store_true", help="render only the sheet frames, no MP4")
    a = ap.parse_args()

    labels, paths = zip(*[c.split("=", 1) if "=" in c else (Path(c).stem, c) for c in a.clip])
    stage = Stage(a.character, list(paths))
    total = max(stage.frames(i) for i in range(len(paths)))
    times = a.offset + np.arange(total) / 30
    if a.sync:
        with np.load(a.sync, allow_pickle=False) as d:
            stored = json.loads(str(d["meta"])).get("times")
        if stored:
            stored = np.array(stored)
            times[:len(stored)] = stored[:total]
    video, video_fps = video_frames(a.video, times)
    height, width = video[0].shape[:2]
    first, last = (int(v) for v in a.frames.split(":")) if a.frames else (0, total - 1)
    frames = range(first, min(last, total - 1) + 1)
    if a.sheet_only:
        frames = range(first, min(last, total - 1) + 1, a.sheet_step)
    views = a.views.split(",")
    check_target(a.out)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)

    fitted = None
    if {"match", "zoom"} & set(views):
        if not a.kp2d:
            raise SystemExit("error: the match and zoom views need --kp2d")
        with np.load(a.kp2d, allow_pickle=False) as d:
            kp, vis, names = d["kp"], d["vis"], [str(n) for n in d["names"]]
        ids = [names.index(n) for n in cam.PAIRS]
        clip = len(paths) - 1
        n = min(len(kp), stage.frames(clip))
        points = []
        for f in range(n):
            stage.pose(clip, f)
            points.append([stage.joint(b) for b in cam.PAIRS.values()])
        fitted, error = cam.fit(np.array(points).reshape(-1, 3), kp[:n][:, ids].reshape(-1, 2),
                                vis[:n][:, ids].reshape(-1), (width, height))
        print(f"camera fitted: median error {error:.1f} px, focal {fitted[5]:.0f} px")
        # zoom window on the person, smoothed: 3:4, the same for video and renders
        seen = np.where(vis[:, :, None] > 0.3, kp, np.nan)
        lo, hi = np.nanmin(seen, 1), np.nanmax(seen, 1)
        centre = (lo + hi) / 2
        centre = np.stack([np.convolve(np.pad(centre[:, k], 7, mode="edge"), np.ones(15) / 15, "valid")
                           for k in range(2)], 1)
        crop_h = min(height, float(np.percentile(hi[:, 1] - lo[:, 1], 98)) * 1.3)

    ground = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        png = str(tmp / "r.png")

        def shot(size):
            stage.render(png, size)
            return Image.open(png).convert("RGB")

        def window(image, f):
            w = crop_h * 0.75
            x, y = centre[min(f, len(centre) - 1)]
            box = (x - w / 2, y - crop_h / 2, x + w / 2, y + crop_h / 2)
            return image.crop(tuple(int(v) for v in box)).resize((480, 640), Image.LANCZOS)

        sheets = {v: [] for v in views}
        for v in views:
            (tmp / v).mkdir()
        for count, f in enumerate(frames):
            tag = f"f{f:03d}  t={times[f]:.2f}s"
            out = {v: [] for v in views}
            for v in views:
                if v in ("match", "zoom"):
                    source = Image.fromarray(video[f])
                    shown = source.resize((640, 360)) if v == "match" else window(source, f)
                    out[v].append(label(shown, f"VIDEO {tag}"))
            for i, name in enumerate(labels):
                stage.pose(i, f)
                low = ground.setdefault((i, f), stage.lowest())
                below = f"suola {low * 100:+.1f} cm"
                hips = stage.joint("DEF-hips")
                if fitted is not None:
                    stage.aim(fitted[:3], fitted[3], fitted[4], fitted[5], (width, height))
                    if "match" in views or "zoom" in views:
                        big = shot((width, height))
                    if "match" in views:
                        out["match"].append(label(big.resize((640, 360)), f"{name} {tag}", below))
                        if i == len(labels) - 1:
                            mix = Image.blend(Image.fromarray(video[f]), big, 0.5).resize((640, 360))
                            out["match"].append(label(mix, f"{name} sopra il video"))
                    if "zoom" in views:
                        out["zoom"].append(label(window(big, f), f"{name} {tag}", below))
                for v in views:
                    if v in cam.VIEWS:
                        size = (480, 640)
                        stage.orbit(cam.VIEWS[v], (hips[0], hips[1], 0.88), size)
                        out[v].append(label(shot(size), f"{name} {v} {tag}", below))
            for v in views:
                columns = 2 if v == "match" else len(out[v])
                image = grid(out[v], columns)
                image.save(tmp / v / f"{count:05d}.jpg", quality=93)
                if (f - first) % a.sheet_step == 0:
                    sheets[v].append(image)
        for v in views:
            if not a.sheet_only:
                encode(tmp / v, f"{a.out}_{v}.mp4", 30)
                encode(tmp / v, f"{a.out}_{v}_half.mp4", 15)
            w, h = sheets[v][0].size
            columns = 2 if w < 1000 else 1
            if v == "match":
                columns = 3
            scale = min(1.0, 2400 / (w * columns))
            small = [s.resize((int(w * scale), int(h * scale)), Image.LANCZOS) for s in sheets[v]]
            grid(small, columns).save(f"{a.out}_{v}_sheet.jpg", quality=88)
    worst = {name: round(min(g for (i, _), g in ground.items() if i == k) * 100, 1)
             for k, name in enumerate(labels)}
    print(json.dumps({"frames": len(frames), "views": views, "lowest_vertex_cm": worst}))


if __name__ == "__main__":
    main()
