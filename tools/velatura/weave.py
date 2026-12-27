#!/usr/bin/env python3
"""Impara a ricomporre l'immagine intera dai punti di `SplitShading`.

Rifà in torch il calcolo di `src/rendering/split_shading.glsl` e ne lascia imparare i numeri:
  numbers  i soli numeri fissi della formula (stesso costo di oggi)
  tiny     una rete minuscola che li corregge ogni due pixel: circa 70 moltiplicazioni a pixel, quello che possiamo pagare
  net      la stessa idea con 450 moltiplicazioni a pixel: troppo per la nostra scheda, dice quanto si potrebbe salire
Le lezioni le scrive `tools/godot/velatura/rebuild.tscn` con il modo `record`.

Uso: python3 tools/velatura/weave.py <lezioni> <uscita.pt> --kind numbers|tiny|net [--motion] [--steps 600]
"""

import argparse
import glob
import os
from collections import defaultdict

import numpy as np
import torch
import torch.nn.functional as F

POINTS = torch.tensor([[0.375, 0.125], [0.875, 0.375], [0.125, 0.625], [0.625, 0.875]])
TESTS = ("borgo", "prato", "cerchio")
# I numeri di prima: portata, tolleranza, fotogrammi raccolti, severità verso un passato piegato. I due nuovi:
# quanto ravvivare i contrasti e quanto un colore vale lontano dal centro del suo punto grande, dove è stato calcolato
# (grande = vale ovunque, come oggi). `crisp`: quanto è nitida la lettura del fotogramma prima (0,5 = Catmull-Rom).
TODAY = {
    "reach": 0.3,
    "leeway": 0.8,
    "patience": 6.0,
    "bent": 24.0,
    "sharp": 0.0,
    "centre": 4.0,
    "crisp": 0.5,
}
KNOBS = list(TODAY)
WIDTH = 16
# Fotogrammi di fila in una lezione.
SPAN = 8


def load(folder):
    walks = defaultdict(list)
    for path in sorted(glob.glob(os.path.join(folder, "*.npz"))):
        walks[os.path.basename(path).rsplit("_", 1)[0]].append(path)
    return walks


def matrix(values):
    return torch.tensor(np.asarray(values, np.float64).reshape(4, 4).T)


def place_of(values):
    # Godot stores the basis by rows and then the origin.
    m = torch.eye(4, dtype=torch.float64)
    v = torch.tensor(np.asarray(values, np.float64))
    m[:3, :3] = v[:9].reshape(3, 3)
    m[:3, 3] = v[9:]
    return m


class Frame:
    def __init__(self, path):
        z = np.load(path)
        self.c = torch.tensor(z["c"].astype(np.float32)).permute(0, 3, 1, 2)  # points, rgb, h, w
        self.d = torch.tensor(z["d"].astype(np.float32))
        self.m = torch.tensor(z["m"].astype(np.float32)).permute(2, 0, 1)
        self.ref = torch.tensor(z["ref"].astype(np.float32)).permute(2, 0, 1)
        lens = matrix(z["lens"])
        self.h, self.w = self.d.shape[1:]
        self.nudge = torch.tensor([-lens[0, 2] * 0.5 * self.w, -lens[1, 2] * 0.5 * self.h]).float()
        still = lens.clone()
        still[0, 2] = still[1, 2] = 0.0
        self.view = still @ torch.linalg.inv(place_of(z["place"]))


def crop_of(frame, box):
    """box = y, x, size in small pixels."""
    return box if box else (0, 0, frame.h, frame.w)


def gather(frame, box):
    """What every pixel of the screen sees around it: the 16 nearest points and how far they are."""
    y0, x0, h, w = crop_of(frame, box)
    ys = torch.arange(2 * h) + 2 * y0
    xs = torch.arange(2 * w) + 2 * x0
    ay = (ys + 0.5) / 2 + frame.nudge[1]
    ax = (xs + 0.5) / 2 + frame.nudge[0]
    cy = torch.floor(ay - 0.5).long()
    cx = torch.floor(ax - 0.5).long()
    colors, squares, depths, centres = [], [], [], []
    for i in range(4):
        py, px = cy + (i >> 1), cx + (i & 1)
        iy, ix = py.clamp(0, frame.h - 1), px.clamp(0, frame.w - 1)
        for s in range(4):
            colors.append(frame.c[s][:, iy][:, :, ix])
            depths.append(frame.d[s][iy][:, ix])
            dy = (py + POINTS[s, 1] - ay) * 2
            dx = (px + POINTS[s, 0] - ax) * 2
            squares.append(dy[:, None] ** 2 + dx[None, :] ** 2)
            centres.append(
                ((py + 0.5 - ay) * 2)[:, None] ** 2 + ((px + 0.5 - ax) * 2)[None, :] ** 2
            )
    colors, squares, depths = torch.stack(colors), torch.stack(squares), torch.stack(depths)
    nearest = squares.argmin(0, keepdim=True)
    depth = depths.gather(0, nearest)[0]
    wide = torch.exp(-squares / 2)[:, None]
    around = wide.sum(0)
    mean = (colors * wide).sum(0) / around
    spread = ((colors**2 * wide).sum(0) / around - mean**2).clamp(min=0).sqrt()
    uv = torch.stack(
        [
            ((xs + 0.5) / (2 * frame.w)).expand(2 * h, -1),
            ((ys + 0.5) / (2 * frame.h))[:, None].expand(-1, 2 * w),
        ]
    )
    return colors, squares, torch.stack(centres), depth, depths, mean, spread, uv


def look_back(frame, before, uv, depth, motion):
    """Where each pixel was in the frame before."""
    clip = torch.stack([uv[0] * 2 - 1, uv[1] * 2 - 1, depth, torch.ones_like(depth)]).double()
    last = torch.einsum("ij,jhw->ihw", before.view @ torch.linalg.inv(frame.view), clip)
    still = (last[:2] / last[3:].clamp(min=1e-9) * 0.5 + 0.5).float()
    if not motion:
        return still
    ix = (uv[0] * frame.w + frame.nudge[0]).long().clamp(0, frame.w - 1)
    iy = (uv[1] * frame.h + frame.nudge[1]).long().clamp(0, frame.h - 1)
    shift = torch.stack(
        [(before.nudge[0] - frame.nudge[0]) / frame.w, (before.nudge[1] - frame.nudge[1]) / frame.h]
    )
    moved = uv + frame.m[:, iy, ix] - shift[:, None, None] * frame.shift_sign
    # The bodies that move by themselves are few: the rest follows the camera, which is exact.
    own = ((moved - still) * torch.tensor([2.0 * frame.w, 2.0 * frame.h])[:, None, None]).norm(
        dim=0
    ) > 0.35
    return torch.where((own & (depth > 0))[None], moved, still)


def catmull(image, uv, box_origin, full, crisp=0.5):
    """Reads `image` (a crop starting at box_origin, in pixels of the screen) between its pixels."""
    c, h, w = image.shape
    x = uv[0] * full[1] - 0.5 - box_origin[1]
    y = uv[1] * full[0] - 0.5 - box_origin[0]
    fx, fy = torch.floor(x), torch.floor(y)
    tx, ty = x - fx, y - fy

    def weights(t):
        return [
            crisp * t * (-1.0 + t * (2.0 - t)),
            1.0 + t * t * (crisp - 3.0 + (2.0 - crisp) * t),
            t * (crisp + t * (3.0 - 2.0 * crisp + (crisp - 2.0) * t)),
            crisp * t * t * (t - 1.0),
        ]

    wx, wy = weights(tx), weights(ty)
    flat = image.reshape(c, -1)
    out = 0
    for j in range(4):
        iy = (fy.long() + j - 1).clamp(0, h - 1)
        for i in range(4):
            ix = (fx.long() + i - 1).clamp(0, w - 1)
            out = out + flat[:, (iy * w + ix).reshape(-1)].reshape(c, *x.shape) * (wx[i] * wy[j])
    inside = (x >= 0) & (y >= 0) & (x <= w - 1) & (y <= h - 1)
    return out.clamp(min=0), inside


def small_clues(frame, before, woven, trust, box, motion):
    """What the tiny net looks at, one answer per small pixel: all of it cheap to read in the shader."""
    y0, x0, h, w = crop_of(frame, box)
    ys, xs = torch.arange(h) + y0, torch.arange(w) + x0
    whole = frame.c.mean(0)
    cross = []
    for dy, dx in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
        cross.append(
            whole[:, (ys + dy).clamp(0, frame.h - 1)][:, :, (xs + dx).clamp(0, frame.w - 1)]
        )
    cross = torch.stack(cross)
    mean = cross.mean(0)
    spread = (cross - mean).abs().mean(0)
    own = frame.c[:, :, ys][:, :, :, xs]
    edge = (own.amax(0) - own.amin(0)).amax(0, keepdim=True)
    own_depth = frame.d[:, ys][:, :, xs]
    depth = own_depth.amax(0)
    far = (depth - own_depth.amin(0)) / (depth + 1e-5)
    uv = torch.stack(
        [
            ((xs + 0.5 - frame.nudge[0]) / frame.w).expand(h, -1),
            ((ys + 0.5 - frame.nudge[1]) / frame.h)[:, None].expand(-1, w),
        ]
    )
    if woven is None:
        old, old_trust, moved = mean, torch.zeros(1, h, w), torch.zeros(1, h, w)
    else:
        back = look_back(frame, before, uv, depth, motion)
        x = back[0] * 2 * frame.w - 2 * x0
        y = back[1] * 2 * frame.h - 2 * y0
        grid = torch.stack([x / w - 1, y / h - 1], -1)[None]
        old = F.grid_sample(
            torch.cat([woven, trust])[None], grid, padding_mode="border", align_corners=False
        )[0]
        inside = (x >= 0) & (y >= 0) & (x <= 2 * w) & (y <= 2 * h)
        old, old_trust = old[:3], old[3:] * inside
        moved = ((back - uv) * torch.tensor([2.0 * frame.w, 2.0 * frame.h])[:, None, None]).norm(
            dim=0, keepdim=True
        )
    return torch.cat(
        [
            mean.sqrt(),
            spread * 8,
            ((old - mean) / (spread + 0.02) / 4).clamp(-2, 2),
            edge * 4,
            far[None],
            old_trust,
            (moved / 8).clamp(0, 2),
        ]
    )


class Weave(torch.nn.Module):
    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        self.free = torch.nn.Parameter(torch.zeros(len(KNOBS)))
        self.step = 2 if kind == "tiny" else 1
        if kind == "tiny":
            self.net = torch.nn.Sequential(
                torch.nn.Conv2d(13 * 4, 8, 1),
                torch.nn.ReLU(),
                torch.nn.Conv2d(8, 8, 3, padding=1),
                torch.nn.ReLU(),
                torch.nn.Conv2d(8, len(KNOBS) * 4, 1),
            )
        elif kind == "net":
            # Four by four pixels of the screen are one place of the net, which still answers for each of them.
            self.net = torch.nn.Sequential(
                torch.nn.Conv2d(12 * 4, WIDTH, 1),
                torch.nn.ReLU(),
                torch.nn.Conv2d(WIDTH, WIDTH, 3, padding=1),
                torch.nn.ReLU(),
                torch.nn.Conv2d(WIDTH, WIDTH, 3, padding=1),
                torch.nn.ReLU(),
                torch.nn.Conv2d(WIDTH, len(KNOBS) * 16, 1),
            )
        if kind != "numbers":
            torch.nn.init.zeros_(self.net[-1].weight)
            torch.nn.init.zeros_(self.net[-1].bias)

    def knobs(self, clues):
        free = self.free[:, None, None]
        if self.kind != "numbers":
            low = F.pixel_unshuffle(
                clues[None] if self.kind == "tiny" else F.avg_pool2d(clues[None], 2), 2
            )
            answer = F.pixel_shuffle(self.net(low), 4 // self.step)
            if self.step > 1:
                answer = F.interpolate(answer, scale_factor=self.step, mode="nearest")
            free = free + answer[0]
        out = {}
        for i, name in enumerate(KNOBS):
            start = TODAY[name]
            out[name] = free[i] if name == "sharp" else start * torch.exp(free[i].clamp(-4, 4))
        return out

    def forward(self, frame, before, woven, trust, box, motion):
        y0, x0 = crop_of(frame, box)[:2]
        colors, squares, centres, depth, depths, mean, spread, uv = gather(frame, box)
        full = (2 * frame.h, 2 * frame.w)
        crisp = TODAY["crisp"] * torch.exp(self.free[KNOBS.index("crisp")])
        if woven is not None:
            back = look_back(frame, before, uv, depth, motion)
            old, inside = catmull(torch.cat([woven, trust]), back, (2 * y0, 2 * x0), full, crisp)
            old, old_trust = old[:3], old[3:] * inside
            moved = ((back - uv) * torch.tensor([full[1], full[0]])[:, None, None]).norm(
                dim=0, keepdim=True
            )
        else:
            old, old_trust, moved = mean, torch.zeros_like(mean[:1]), torch.zeros_like(mean[:1])
        apart = (old - mean) / (spread + 0.02)
        far = depths.max(0)[0] - depths.min(0)[0]
        clues = torch.cat(
            [
                mean.sqrt(),
                spread * 4,
                (apart / 4).clamp(-2, 2),
                (far / (depth + 1e-5)).clamp(0, 2)[None],
                old_trust / 6,
                (moved / 8).clamp(0, 2),
            ]
        )
        if self.kind == "tiny":
            clues = small_clues(frame, before, woven, trust, box, motion)
        k = self.knobs(clues)
        near = torch.exp(-squares / (2 * k["reach"] ** 2))
        now = (colors * near[:, None]).sum(0) / near.sum(0).clamp(min=1e-6)
        weight = (near * torch.exp(-centres / (2 * k["centre"] ** 2))).sum(0) + 1e-3
        kept = torch.minimum(
            torch.maximum(old, mean - spread * k["leeway"]), mean + spread * k["leeway"]
        )
        bent = (kept - old).abs().sum(0)
        gathered = torch.minimum(old_trust[0], k["patience"].expand_as(depth)) / (
            1 + k["bent"] * bent
        )
        total = gathered + weight
        color = kept + (now - kept) * weight / total.clamp(min=1e-6)
        shown = (color + k["sharp"] * (color - mean)).clamp(0, 1)
        return color, total.clamp(max=60)[None], shown


def eye(c):
    """Closer to what is seen: the dark counts as on the screen."""
    return c.clamp(min=1e-5).sqrt()


def run(model, frames, box, motion):
    woven = trust = before = None
    out = []
    for frame in frames:
        woven, trust, shown = model(frame, before, woven, trust, box, motion)
        before = frame
        out.append(shown)
    return out


def target(frame, box):
    y0, x0, h, w = crop_of(frame, box)
    return frame.ref[:, 2 * y0 : 2 * (y0 + h), 2 * x0 : 2 * (x0 + w)]


def slopes(c):
    return c[:, :, 1:] - c[:, :, :-1], c[:, 1:] - c[:, :-1]


def loss_of(shown, wanted):
    a, b = eye(shown), eye(wanted)
    edge = sum((p - q).abs().mean() for p, q in zip(slopes(a), slopes(b)))
    return (a - b).abs().mean() + 0.5 * edge


def judge(model, frames, motion):
    """Error out of 255 and share of the sharpness, over the last frames of a walk."""
    with torch.no_grad():
        shown = run(model, frames, None, motion)
    errors, sharp = [], []
    for i in range(len(frames) // 2, len(frames)):
        a, b = eye(shown[i]), eye(frames[i].ref)
        errors.append((a - b).abs().mean().item() * 255)
        sharp.append(
            sum(s.abs().mean() for s in slopes(a)).item()
            / sum(s.abs().mean() for s in slopes(b)).item()
        )
    return np.mean(errors), np.mean(sharp), shown


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("lessons")
    parser.add_argument("out")
    parser.add_argument("--kind", choices=["today", "numbers", "tiny", "net"], default="numbers")
    parser.add_argument("--motion", action="store_true", help="segue anche i corpi che si muovono")
    parser.add_argument("--start", help="parte dai numeri già imparati in questo file")
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--size", type=int, default=96)
    args = parser.parse_args()
    torch.manual_seed(0)
    rng = np.random.default_rng(0)
    walks = load(args.lessons)
    model = Weave("numbers" if args.kind == "today" else args.kind)
    if args.start:
        model.free.data = torch.load(args.start)["state"]["free"]
    train = [n for n in walks if n not in TESTS and len(walks[n]) >= SPAN]
    cache = {}

    def frames_of(name, first, count):
        got = []
        for path in walks[name][first : first + count]:
            if path not in cache:
                cache[path] = Frame(path)
                cache[path].shift_sign = SHIFT_SIGN
            got.append(cache[path])
        return got

    if args.kind != "today":
        best = torch.optim.Adam(
            [{"params": [model.free], "lr": 0.02}]
            + (
                [{"params": model.net.parameters(), "lr": 2e-3}]
                if args.kind in ("tiny", "net")
                else []
            )
        )
        plan = torch.optim.lr_scheduler.CosineAnnealingLR(best, args.steps, 1e-5)
        total = 0.0
        for step in range(args.steps):
            name = train[rng.integers(len(train))]
            count = SPAN
            frames = frames_of(name, int(rng.integers(len(walks[name]) - count + 1)), count)
            h, w = frames[0].h, frames[0].w
            box = (
                int(rng.integers((h - args.size) // 2)) * 2,
                int(rng.integers((w - args.size) // 2)) * 2,
                args.size,
                args.size,
            )
            shown = run(model, frames, box, args.motion)
            loss = sum(loss_of(s, target(f, box)) for s, f in list(zip(shown, frames))[2:]) / (
                count - 2
            )
            best.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            best.step()
            plan.step()
            total += loss.item()
            if step % 50 == 49:
                print(
                    step + 1,
                    round(total / 50, 5),
                    {k: round(v.mean().item(), 2) for k, v in zip(KNOBS, model.free)},
                    flush=True,
                )
                total = 0.0
        torch.save({"kind": args.kind, "state": model.state_dict()}, args.out)
    for name in TESTS:
        if name in walks:
            error, sharp, _ = judge(model, frames_of(name, 0, 99), args.motion)
            print(
                f"{args.kind} {name}: errore {error:.2f} su 255, nitidezza {sharp:.0%}", flush=True
            )


SHIFT_SIGN = 1.0

if __name__ == "__main__":
    main()
