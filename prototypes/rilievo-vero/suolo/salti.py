"""PROTOTYPE - NOT FOR PRODUCTION
Finds jumps in the frames of a walk (prova.gd walk=60): mean difference between neighbours, share of
pixels that change a lot, and each frame against the median of its neighbours.
Usage: python3 suolo/salti.py <folder of frames>"""
import glob
import sys

import numpy as np
from PIL import Image

files = sorted(glob.glob(sys.argv[1] + "/*.png"))
frames = [np.asarray(Image.open(f).convert("L"), np.float32) for f in files]
mean = np.array([np.abs(b - a).mean() for a, b in zip(frames, frames[1:])])
over = np.array([(np.abs(b - a) > 25).mean() * 100 for a, b in zip(frames, frames[1:])])
print("mean difference  median %.2f  max %.2f (frame %d)" % (np.median(mean), mean.max(), mean.argmax() + 1))
print("pixels over 25   median %.2f%%  max %.2f%% (frame %d)" % (np.median(over), over.max(), over.argmax() + 1))
print("jump ratio max/median %.2f" % (mean.max() / max(np.median(mean), 1e-6)))
print(" ".join("%.1f" % m for m in mean))
