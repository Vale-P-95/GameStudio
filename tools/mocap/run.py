"""GEM-X body motion on CPU for one video with a plain backdrop (no person detector).

GEM-X runs on a 30 Hz timeline and would reach it with ffmpeg `fps=30`, which shows a 24 fps video
one picture in five twice: the motion then pulses. Here every true picture is given to it once
(stamped 1/30 s apart); extract.py records the real rate and from_gem puts the take back on it.
"""
import os, subprocess, sys, time
import numpy as np, torch
from scipy import ndimage
from gem.inference import body_video as bv
from gem.inference import video as gem_video
from gem.common.detectors.tracks import TrackResult, smooth_boxes, square_crops


def backdrop_boxes(frames, detector, **_):
    n = len(frames)
    boxes, seen = np.zeros((n, 4), np.float32), np.ones(n, bool)
    # Plain grey studio: the performer is what is coloured or very dark.
    for i in range(n):
        f = frames[i].astype(np.int16)
        mask = ((f.max(2) - f.min(2)) > 30) | (f.max(2) < 65)
        mask = ndimage.binary_opening(mask, iterations=1)
        lab, k = ndimage.label(mask)
        if not k:
            seen[i] = False
            continue
        size = ndimage.sum(mask, lab, range(1, k + 1))
        keep = np.isin(lab, 1 + np.flatnonzero(size > max(size.max() * 0.015, 150)))
        ys, xs = np.nonzero(keep)
        boxes[i] = xs.min(), ys.min(), xs.max(), ys.max()
    idx = np.flatnonzero(seen)
    for c in range(4):
        boxes[:, c] = np.interp(np.arange(n), idx, boxes[idx, c])
    empty = [np.zeros((0, 4), np.float32)] * n
    return TrackResult(np.arange(n), boxes, square_crops(smooth_boxes(boxes), 1.2), np.zeros(1, int), seen,
                       (int(idx[0]), int(idx[-1])), list(boxes[:, None]), empty, list(boxes[:, None]),
                       [np.ones(1)] * n, ["backdrop"] * n)


def true_frames(input_path, output_path, *, start=0.0, duration=None):
    """Replaces GEM's normalize_video: no repeated and no invented pictures."""
    if start or duration is not None:
        raise ValueError("run.py takes the whole clip")
    source = gem_video._metadata(input_path)
    stride = max(1, round(source["fps"] / 30))  # 60 fps: every other picture
    pick = f"select=not(mod(n\\,{stride}))," if stride > 1 else ""
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-i", str(input_path),
                    "-map", "0:v:0", "-vf", pick + "settb=1/30,setpts=N,pad=ceil(iw/2)*2:ceil(ih/2)*2",
                    "-r", "30", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-an",
                    str(output_path)], check=True)
    source["sample_fps"] = source["fps"] / stride
    return {"source": source, "normalized": gem_video._metadata(output_path)}


class NoDetector:
    def __init__(self, *a, **k): pass


bv.detect_track, bv.YOLOXONNX = backdrop_boxes, NoDetector
gem_video.normalize_video = true_frames  # run_body_video imports it when called
torch.set_num_threads(4)
t0 = time.time()
config = bv.load_body_video_config(os.path.join(os.environ["GEM_DIR"], "weights/body_video_native77.yaml"))
config["camera"] = {"mode": "static"}
config["pose"]["batch_size"] = 2
config["observations"]["batch_size"] = 2
result = bv.run_body_video(sys.argv[1], config, device="cpu",
                           progress=lambda m: print(f"[{time.time()-t0:6.0f}s] {m}", flush=True))
torch.save(result, sys.argv[2])
b = result["tracking"]["boxes_xyxy"]
np.save(sys.argv[2] + ".boxes.npy", np.asarray(b))
print("done", time.time() - t0)
