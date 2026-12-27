#!/usr/bin/env python3
"""Writes a trained network as Godot reads it: the shader with a version for each step, the steps
and the weights. With a lesson, its baked light too.

Usage: python tools/velatura/export.py <net.pt> [--out src/rendering/velatura]
       python tools/velatura/export.py --lesson <lesson.pt> --stem <out_dir>/<zone>
"""

import argparse
import json
from pathlib import Path

import baked
import net
import numpy as np
import torch

HERE = Path(__file__).parent


def flat(layer):
    """The weights in the order of the shader: for each four numbers out, for each point of the
    filter, for each four numbers in, a matrix by columns."""
    weight = layer.weight.detach().numpy()
    out, into, side, _ = weight.shape
    grouped = weight.reshape(out // 4, 4, into // 4, 4, side * side)
    return [layer.bias.detach().numpy(), grouped.transpose(0, 4, 2, 3, 1).reshape(-1)]


def write_net(trained, folder):
    values, versions, steps = [], [], []
    for name, reads, adds, stride, grows, side, stops in net.STEPS:
        layer = getattr(trained, name)
        words = [
            "LAYER",
            f"IN_LAYERS {layer.in_channels // 4}",
            f"OUT_LAYERS {layer.out_channels // 4}",
            f"SIDE {side}",
            f"STRIDE {stride}",
            f"START {sum(len(value) for value in values) // 4}",
        ]
        words += ["UP"] * grows + ["SKIP"] * bool(adds) + ["RELU"] * stops
        words += ["FIRST"] * (name == "e0") + ["LAST"] * (name == "out")
        lines = "\\n".join(f"#define {word}" for word in words)
        versions.append(f'{name} = "{lines}";')
        values += flat(layer)
        steps.append(
            {
                "name": name,
                "input": reads,
                # The first and the last step read the baked light besides.
                "skip": "known" if name in ("e0", "out") else adds,
                "layers": layer.out_channels // 4,
                "stride": stride,
                "up": grows,
            }
        )
    numbers = np.concatenate(values).astype("<f4")
    numbers.tofile(folder / "velatura_weights.bin")
    card = json.dumps({"passes": steps, "floats": len(numbers)}, indent="\t")
    (folder / "velatura_net.json").write_text(card + "\n")
    shader = (HERE / "velatura.glsl.in").read_text().replace("@LAYERS@", "\n".join(versions))
    (folder / "velatura.glsl").write_text(shader.replace("@VEC4S@", str(len(numbers) // 4)))
    print(f"{len(numbers)} numbers, {numbers.nbytes / 1024:.0f} KB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("net", type=Path, nargs="?")
    parser.add_argument("--out", type=Path, default=HERE.parents[1] / "src/rendering/velatura")
    parser.add_argument("--lesson", type=Path)
    parser.add_argument("--stem", type=Path)
    args = parser.parse_args()
    if args.net:
        write_net(net.load(args.net), args.out)
    if args.lesson:
        lesson = torch.load(args.lesson)
        baked.save(lesson["light"], lesson["corner"], args.stem)


if __name__ == "__main__":
    main()
