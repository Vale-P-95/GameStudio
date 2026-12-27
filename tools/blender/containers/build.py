"""Builds the container GLBs.

Usage: python build.py <out folder> [names...]   (names may end with * to take a family)
Every `land_*.py` beside this file defines CONTAINERS = {name: function() -> kit.Container}."""

import fnmatch
import glob
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit  # noqa: E402


def registry():
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "land_*.py"))):
        out.update(importlib.import_module(os.path.basename(path)[:-3]).CONTAINERS)
    return out


def main(args):
    os.makedirs(args[0], exist_ok=True)
    wanted = args[1:]
    for name, make in registry().items():
        if wanted and not any(fnmatch.fnmatch(name, w) for w in wanted):
            continue
        print("CONTAINER", name, kit.export(make(), os.path.join(args[0], "prop_%s.glb" % name)), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
