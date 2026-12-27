#!/usr/bin/env python3
"""Trains the network on the lessons, and tries it on zones that it never sees.

Usage: python tools/velatura/train.py <lessons_dir> <net.pt> --held vuoto,borgo_b \
    [--sizes 8,12,16] [--minutes 13] [--threads 4]
It runs on the processor: no graphics card is needed.
"""

import argparse
import math
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from net import Net

KEYS = ("seen", "open", "baked", "held", "calm", "moved")
BATCH = 6
CROP = (160, 256)
RATE = 2.5e-3
# How much more the shade of people, creatures and objects counts: they cover few points.
MOVED = 2.0


def pick(lessons, names):
    return {key: torch.cat([lessons[name][key] for name in names]).float() for key in KEYS}


def even(picture):
    """Rows for the three halvings: the last one is repeated."""
    return F.pad(picture, (0, 0, 0, -picture.shape[-2] % 8), mode="replicate")


def guess(net, batch):
    height = batch["open"].shape[-2]
    return net(even(batch["seen"]), even(batch["baked"][:, None]))[:, 0, :height]


def loss(answer, wanted, weight):
    """The error, and that of the steps from point to point, which keeps the edges."""
    off = answer - wanted
    across = (off.diff(dim=-1).abs() * weight[..., 1:] * weight[..., :-1]).sum()
    down = (off.diff(dim=-2).abs() * weight[..., 1:, :] * weight[..., :-1, :]).sum()
    return ((off.abs() * weight).sum() + 0.5 * (across + down)) / weight.sum()


def random_batch(data):
    index = torch.randint(len(data["open"]), (BATCH,))
    height, width = data["open"].shape[-2:]
    top = 2 * int(torch.randint(0, (height - CROP[0]) // 2 + 1, ()))
    left = 2 * int(torch.randint(0, (width - CROP[1]) // 2 + 1, ()))
    rows, columns = slice(top, top + CROP[0]), slice(left, left + CROP[1])
    batch = {key: value[index][..., rows, columns] for key, value in data.items()}
    if torch.rand(()) < 0.5:
        batch = {key: value.flip(-1) for key, value in batch.items()}
        batch["seen"][:, 1] *= -1  # the slope to the right is now to the left
    return batch


@torch.no_grad()
def errors(net, data):
    held, moved = data["held"] > 0, data["moved"] > 0
    parts = [{key: value[i : i + 4] for key, value in data.items()} for i in range(0, len(held), 4)]
    answer = torch.cat([guess(net, part) for part in parts])
    return [
        (value - data["open"])[where].abs().mean()
        for where in (held, moved)
        for value in (answer, data["baked"])
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lessons", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--held", default="", help="zones kept for the trial only")
    parser.add_argument("--sizes", default="8,12,16")
    parser.add_argument("--minutes", type=float, default=13)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    torch.set_num_threads(args.threads)
    torch.manual_seed(3)
    lessons = {path.stem: torch.load(path) for path in sorted(args.lessons.glob("*.pt"))}
    kept = [name for name in args.held.split(",") if name in lessons]
    data = pick(lessons, [name for name in lessons if name not in kept])
    net = Net(*(int(size) for size in args.sizes.split(",")))
    count = sum(value.numel() for value in net.parameters())
    print(f"{count} numbers to learn from {len(data['open'])} views", flush=True)
    learner = torch.optim.AdamW(net.parameters(), RATE, weight_decay=1e-4)
    start, steps = time.monotonic(), 0
    while (done := (time.monotonic() - start) / (args.minutes * 60)) < 1:
        warm = min(1, steps / 100)
        for group in learner.param_groups:
            group["lr"] = RATE * warm * (0.5 * (1 + math.cos(math.pi * done)) + 0.01)
        batch = random_batch(data)
        # Grass and leaves count less: their light is mostly chance.
        weight = batch["held"] * (0.3 + 0.7 * batch["calm"]) * (1 + MOVED * batch["moved"])
        learner.zero_grad()
        loss(guess(net, batch), batch["open"], weight).backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        learner.step()
        steps += 1
    torch.save({"sizes": net.sizes, "weights": net.state_dict()}, args.out)
    print(f"{steps} steps")
    for name in kept:
        ours, baked, near, near_baked = errors(net, pick(lessons, [name]))
        print(f"{name}: error {ours:.4f}, of the baked light alone {baked:.4f}")
        print(f"  near the things {near:.4f}, of the baked light alone {near_baked:.4f}")


if __name__ == "__main__":
    main()
