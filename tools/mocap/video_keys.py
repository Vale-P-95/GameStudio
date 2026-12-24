"""Read arm, chest and head motion from a reference video, for hand-keyed clips.

Usage: python video_keys.py <video.mp4> <pose_landmarker_heavy.task> <out.json> [sheet.jpg]

Needs `mediapipe` and `opencv-python-headless` (CPU is enough). The model file is
pose_landmarker_heavy from storage.googleapis.com/mediapipe-models.

Positions are written in the actor's own torso frame (x = actor's left, y = up,
z = ahead) from each shoulder, in arm lengths, so they fit any rig and any
camera angle. Angles are degrees about the vertical, positive toward the actor's
left. With a sheet path, the detected skeleton is drawn over sampled frames to
check the reading before it is used."""

import json
import sys

import cv2
import mediapipe as mp
import numpy as np

NOSE, EAR_L, EAR_R = 0, 7, 8
SHOULDER = {"L": 11, "R": 12}
ELBOW = {"L": 13, "R": 14}
WRIST = {"L": 15, "R": 16}
HIP = {"L": 23, "R": 24}
BONES = [(11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (11, 23), (12, 24), (23, 24)]


def unit(v):
    return v / (np.linalg.norm(v) + 1e-9)


def frame_of(across, up):
    """Rows: the actor's left, up and ahead."""
    y = unit(up)
    x = unit(across - y * np.dot(across, y))
    return np.array([x, y, np.cross(x, y)])


def yaw(v):
    return float(np.degrees(np.arctan2(v[0], v[2])))


def detect(video, model):
    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=model),
        running_mode=mp.tasks.vision.RunningMode.VIDEO)
    capture = cv2.VideoCapture(video)
    fps = capture.get(cv2.CAP_PROP_FPS)
    images, world, flat = [], [], []
    with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
        while True:
            ok, image = capture.read()
            if not ok:
                break
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            found = landmarker.detect_for_video(
                mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(len(images) * 1000 / fps))
            images.append(image)
            if found.pose_world_landmarks:
                # MediaPipe: y down, z away is positive. Turn to y up, right handed.
                world.append(np.array([[p.x, -p.y, -p.z] for p in found.pose_world_landmarks[0]]))
                flat.append(np.array([[p.x, p.y] for p in found.pose_landmarks[0]]))
            else:
                world.append(None)
                flat.append(None)
    return fps, images, world, flat


def smooth(track, radius=2):
    """A median against one-frame jumps, then a short mean."""
    n = len(track)
    med = np.array([np.median(track[max(0, i - radius):i + radius + 1], axis=0) for i in range(n)])
    return np.array([med[max(0, i - radius):i + radius + 1].mean(axis=0) for i in range(n)])


def measure(world):
    seen = [i for i, w in enumerate(world) if w is not None]
    pts = np.array([world[min(seen, key=lambda j: abs(j - i))] for i in range(len(world))])
    arm = {s: float(np.median(np.linalg.norm(pts[:, ELBOW[s]] - pts[:, SHOULDER[s]], axis=1)
                              + np.linalg.norm(pts[:, WRIST[s]] - pts[:, ELBOW[s]], axis=1)))
           for s in "LR"}
    out = {k: [] for k in ("wrist_L", "wrist_R", "elbow_L", "elbow_R", "chest_yaw", "head_yaw")}
    for w in pts:
        hips = (w[HIP["L"]] + w[HIP["R"]]) / 2
        neck = (w[SHOULDER["L"]] + w[SHOULDER["R"]]) / 2
        base = frame_of(w[HIP["L"]] - w[HIP["R"]], neck - hips)
        chest = frame_of(w[SHOULDER["L"]] - w[SHOULDER["R"]], neck - hips)
        for s in "LR":
            out[f"wrist_{s}"].append(chest @ (w[WRIST[s]] - w[SHOULDER[s]]) / arm[s])
            out[f"elbow_{s}"].append(chest @ (w[ELBOW[s]] - w[SHOULDER[s]]) / arm[s])
        out["chest_yaw"].append([yaw(base @ chest[2])])
        ears = (w[EAR_L] + w[EAR_R]) / 2
        out["head_yaw"].append([yaw(chest @ (w[NOSE] - ears))])
    out = {k: smooth(np.array(v)) for k, v in out.items()}
    for k in ("chest_yaw", "head_yaw"):
        out[k] -= np.median(out[k][:8])  # measured from the standing start
    return out


def sheet(path, images, flat, columns=6, rows=4):
    cells = []
    for i in np.linspace(0, len(images) - 1, columns * rows).astype(int):
        image = images[i].copy()
        if flat[i] is not None:
            px = (flat[i] * [image.shape[1], image.shape[0]]).astype(int)
            for a, b in BONES:
                colour = (0, 0, 255) if a % 2 == 0 and b % 2 == 0 else (0, 200, 0)
                cv2.line(image, tuple(px[a]), tuple(px[b]), colour, 3)
        h, w = image.shape[:2]
        image = image[:, w // 4:3 * w // 4]
        cv2.putText(image, str(i), (8, 32), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
        cells.append(cv2.resize(image, (320, int(320 * h / (w // 2)))))
    grid = [np.hstack(cells[r * columns:(r + 1) * columns]) for r in range(rows)]
    cv2.imwrite(path, np.vstack(grid))


def main():
    video, model, out = sys.argv[1:4]
    fps, images, world, flat = detect(video, model)
    if not any(w is not None for w in world):
        sys.exit("No person found in the video.")
    tracks = measure(world)
    with open(out, "w") as f:
        json.dump({"fps": fps, "frames": len(images),
                   **{k: np.round(v, 4).tolist() for k, v in tracks.items()}}, f)
    if len(sys.argv) > 4:
        sheet(sys.argv[4], images, flat)
    missing = sum(w is None for w in world)
    print(f"{len(images)} frames at {fps:.0f} fps, {missing} without a person -> {out}")


if __name__ == "__main__":
    main()
