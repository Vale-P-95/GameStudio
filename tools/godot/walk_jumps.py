"""Finds by itself what changes all at once in the pictures of a walk (walk_check.gd): a level of
detail that swaps, a thing that appears, a flicker.

Usage: python3 tools/godot/walk_jumps.py <dir> [prefix] [first] [last] [--sheet out.png]

How it tells a jump from the walk: things that are near move a lot from one picture to the next,
above all while one runs or the camera turns. So each square of 32 pixels is first looked for in
the pictures before and after it, wherever it has moved to; what is left is what really changed.
A square counts when this rest is much larger than in the pictures around it. The squares at the
border and those a near thing has just uncovered have nothing to be compared with: a square counts
only when it can be found neither before nor after.
A picture with CROWD of them close together is a jump: the last line counts them.
"""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

SHRINK = 4  # pictures are compared at a quarter of their size
SIDE = 8  # side of a square there: 32 pixels of the picture
REACH = 14  # farthest a square is looked for (56 pixels)
FAINT = 2.5  # smallest rest that counts, 0 to 255
TIMES = 2.5  # and how many times that of the pictures around
CROWD = 5  # touching squares that make a jump


def load(path):
    picture = Image.open(path).convert("RGB")
    return np.asarray(picture.reduce(SHRINK), np.int16)


def rest(pair):
    """For each square of the first picture, how much its mean colour differs from that of the
    place in the second one that looks most like it."""
    here, there = load(pair[0]), load(pair[1])
    rows, columns = here.shape[0] // SIDE, here.shape[1] // SIDE
    height, width = rows * SIDE, columns * SIDE
    here = here[:height, :width]
    wide = np.pad(there[:height, :width], ((REACH, REACH), (REACH, REACH), (0, 0)), "edge")
    best = np.full((rows, columns), 1e9, np.float32)
    left = np.zeros((rows, columns), np.float32)
    # Nearest places first: of two that look the same the one that moved less stays.
    reach = range(-REACH, REACH + 1)
    for y, x in sorted(((y, x) for y in reach for x in reach), key=lambda at: at[0] ** 2 + at[1] ** 2):
        off = here - wide[REACH + y : REACH + y + height, REACH + x : REACH + x + width]
        off = off.reshape(rows, SIDE, columns, SIDE, 3)
        look = np.abs(off).sum((1, 3, 4), dtype=np.int32) / (3.0 * SIDE * SIDE)
        better = look < best - 0.05
        best[better] = look[better]
        mean = np.abs(off.sum((1, 3), dtype=np.int32)).max(2) / float(SIDE * SIDE)
        left[better] = mean[better]
    return left


def largest_group(marks):
    """Squares of the largest group that touch each other."""
    left = {(int(y), int(x)) for y, x in np.argwhere(marks)}
    largest = []
    while left:
        group, edge = [], [left.pop()]
        while edge:
            y, x = edge.pop()
            group.append((y, x))
            for near in [(y + i, x + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if near in left:
                    left.remove(near)
                    edge.append(near)
        largest = max(largest, group, key=len)
    return largest


def jumps(paths):
    """The jumps of a walk: [(index of the picture, squares, rests)]; and all the rests."""
    ahead = list(zip(paths[1:], paths[:-1]))
    with ProcessPoolExecutor() as pool:
        back = np.array(list(pool.map(rest, ahead)))
        forth = np.array(list(pool.map(rest, [(b, a) for a, b in ahead])))
    # A change shows from either side; what a near thing uncovers, only from one.
    steps = np.minimum(back, forth)
    found = []
    for i in range(2, len(steps) - 2):
        around = np.sort(steps[[i - 2, i - 1, i + 1, i + 2]], 0)[2]
        marks = (steps[i] > FAINT) & (steps[i] > TIMES * around)
        group = largest_group(marks)
        if len(group) >= CROWD:
            found.append((i + 1, group, steps[i]))
    return found, steps


def main():
    words = sys.argv[1:]
    sheet = None
    if "--sheet" in words:
        at = words.index("--sheet")
        sheet = words[at + 1]
        del words[at : at + 2]
    prefix = words[1] if len(words) > 1 else "walk"
    first = int(words[2]) if len(words) > 2 else 0
    last = int(words[3]) if len(words) > 3 else 89
    paths = [f"{words[0]}/{prefix}_{i:03d}.jpg" for i in range(first, last + 1)]
    found, steps = jumps(paths)
    print(f"flicker (mean rest) {steps.mean():.2f}, 99th {np.percentile(steps, 99):.1f}")
    rows = []
    for i, group, rests in found:
        side = SIDE * SHRINK
        y, x = max(group, key=lambda at: rests[at])
        print(f"JUMP frame {first + i}: {len(group)} squares, most {rests[y, x]:.0f} at ({x * side}, {y * side})")
        pair = [Image.open(paths[i - 1]).convert("RGB"), Image.open(paths[i]).convert("RGB")]
        pen = ImageDraw.Draw(pair[1])
        for at in group:
            pen.rectangle((at[1] * side, at[0] * side, (at[1] + 1) * side, (at[0] + 1) * side), outline="red")
        rows.append(pair)
    if sheet and rows:
        width, height = rows[0][0].width // 2, rows[0][0].height // 2
        page = Image.new("RGB", (width * 2, height * len(rows)))
        for n, pair in enumerate(rows):
            for side, picture in enumerate(pair):
                page.paste(picture.resize((width, height)), (side * width, n * height))
        page.save(sheet)
    print(f"walk of {len(paths)} frames: {len(found)} jumps")


if __name__ == "__main__":
    main()
