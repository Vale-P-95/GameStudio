"""PROTOTYPE - NOT FOR PRODUCTION
Reads the images of prove.gd: check.py <shape|crack|dolly> <folder>. Needs numpy, scipy, pillow."""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

SMALL = 60  # px: a hole in the drawing this small is a crack, not the hole of a handle


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.int16)


def shape(folder):
    for path in sorted(glob.glob(folder + "/*_source_sagoma.png")):
        name = os.path.basename(path)[: -len("_source_sagoma.png")]
        cut = {k: load(f"{folder}/{name}_{k}_sagoma.png")[..., 1] > 127
               for k in ("source", "refined", "dense", "true") if os.path.exists(f"{folder}/{name}_{k}_sagoma.png")}
        for ref in ("dense", "true"):
            if ref not in cut:
                continue
            truth = cut[ref]
            away = np.where(truth, ndimage.distance_transform_edt(truth), ndimage.distance_transform_edt(~truth))
            for k in ("source", "refined", "dense"):
                if k == ref:
                    continue
                wrong = cut[k] ^ truth
                worst = away[wrong].max() if wrong.any() else 0
                print(f"{name:18} {k:8} vs {ref:6} wrong px {wrong.sum():6d} ({100*wrong.sum()/truth.sum():.2f}% of the shape), farthest {worst:.1f} px")
        a, b, c = (load(f"{folder}/{name}_{k}_luce.png") for k in ("source", "refined", "dense"))
        print(f"{name:18} lit image, mean difference from dense: source {np.abs(a-c).mean():.3f}, refined {np.abs(b-c).mean():.3f}")


def crack(folder):
    seen = {}
    for path in sorted(glob.glob(folder + "/*_crepe_*.png") + glob.glob(folder + "/*_rotto_*.png") + glob.glob(folder + "/*_fonte_*.png")):
        name = os.path.basename(path).rsplit("_", 1)[0]
        image = load(path)
        empty = (image[..., 0] > 127) & (image[..., 1] < 127)
        spots, n = ndimage.label(empty, np.ones((3, 3)))
        sizes = np.bincount(spots.ravel())[1:]
        rim = set(np.unique(np.concatenate([spots[0], spots[-1], spots[:, 0], spots[:, -1]])))
        small = [i for i in range(n) if sizes[i] <= SMALL and i + 1 not in rim]
        row = seen.setdefault(name, [0, 0, 0, 0, []])
        row[0] += 1
        row[1] += int((~empty).sum())
        row[2] += len(small)
        row[3] += int(sum(sizes[i] for i in small))
        if small:
            row[4].append(os.path.basename(path)[-6:-4])
    for name, r in seen.items():
        print(f"{name:26} views {r[0]:3d}, covered px {r[1]:9d}, holes {r[2]:5d} ({r[3]} px) in views {r[4][:12]}")


def dolly(folder):
    names = sorted({os.path.basename(p).split("_dolly_")[0] for p in glob.glob(folder + "/*_dolly_*.png")})
    for name in names:
        for kind in ("morph", "salto"):
            if not glob.glob(f"{folder}/{name}_dolly_{kind}_*.png"):
                continue
            before, gaps, jumps, spots = None, [], [], []
            for i in range(len(glob.glob(f"{folder}/{name}_dolly_{kind}_*.png"))):
                off = (load(f"{folder}/{name}_dolly_{kind}_{i:03d}.png") - load(f"{folder}/{name}_dolly_dense_{i:03d}.png")).sum(2) / 3.0
                gaps.append(np.abs(off).mean())
                if before is not None:
                    step = np.abs(off - before)
                    jumps.append(step.mean())
                    spots.append(ndimage.uniform_filter(step, 16).max())
                before = off
            gaps, jumps, spots = map(np.array, (gaps, jumps, spots))
            print(f"{name:18} {kind:6} away from dense: mean {gaps.mean():.4f} max {gaps.max():.4f} | frame-to-frame change: "
                  f"median {np.median(jumps):.4f} max {jumps.max():.4f} | worst 16x16 tile: median {np.median(spots):.2f} max {spots.max():.2f} at frame {spots.argmax()+1}")

    sweep(folder)


def sweep(folder):
    """Still camera, only the levels change: any change of the image is the technique's own."""
    for name in sorted({os.path.basename(p).split("_fermo_")[0] for p in glob.glob(folder + "/*_fermo_*.png")}):
        for kind in ("morph", "salto"):
            before, tiles, pixels = None, [], []
            for path in sorted(glob.glob(f"{folder}/{name}_fermo_{kind}_*.png")):
                now = load(path).mean(2)
                if before is not None:
                    step = np.abs(now - before)
                    tiles.append(ndimage.uniform_filter(step, 16).max())
                    pixels.append(int((step > 8).sum()))
                before = now
            tiles, pixels = np.array(tiles), np.array(pixels)
            print(f"{name:18} still, {kind:6} worst 16x16 tile a frame: median {np.median(tiles):.2f} p95 {np.percentile(tiles,95):.2f} "
                  f"max {tiles.max():.2f} | pixels changed by more than 8/255: median {np.median(pixels):.0f} max {pixels.max()}")


{"shape": shape, "crack": crack, "dolly": dolly}[sys.argv[1]](sys.argv[2])
