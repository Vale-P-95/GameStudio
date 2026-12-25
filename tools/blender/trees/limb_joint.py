"""Joins the limbs of a tree to its trunk with a smooth web of bark, as real wood grows.

make_tree.py builds each limb as a tube of its own that starts inside its parent. Where two
tubes meet the light would show a hard cut. Here every limb is also a chain of round cones, and
the smooth minimum of their distances is the skin the joined tree would have: near a joint the
points move onto that skin and take its normal, so two tubes meet at the same place with the
same light. The point that belongs to the other limb sinks under it, and no face is doubled.
"""

import numpy as np


class Joints:
    """The limbs wide enough to have a visible joint, each a chain of points and radii."""

    def __init__(self, branches, widest):
        """`widest`: radius of the trunk (m); limbs thinner than a tenth of it are left out."""
        wide = [b for b in branches if max(b["r"]) > widest * 0.10]
        self.chains = [(np.asarray(b["p"], float), np.asarray(b["r"], float)) for b in wide]
        self.index = {id(b): i for i, b in enumerate(wide)}
        self.boxes = [((p - r[:, None]).min(0), (p + r[:, None]).max(0)) for p, r in self.chains]
        self.web = widest * 0.16

    def near(self, points, own):
        """The chains whose box is close to the points."""
        low, high = points.min(0) - 5 * self.web, points.max(0) + 5 * self.web
        return [own] + [i for i, (a, b) in enumerate(self.boxes)
                        if i != own and (a < high).all() and (b > low).all()]

    def distance(self, points, chain):
        """Distance (m) from the skin of a chain, negative inside."""
        p, r = self.chains[chain]
        best = np.full(len(points), np.inf)
        for k in range(len(p) - 1):
            along = p[k + 1] - p[k]
            t = np.clip((points - p[k]) @ along / max(along @ along, 1e-9), 0, 1)
            gap = np.linalg.norm(points - p[k] - t[:, None] * along, axis=1) - (r[k] + (r[k + 1] - r[k]) * t)
            best = np.minimum(best, gap)
        return best

    def skin(self, points, chains):
        """The joined skin, and the distances of each chain."""
        each = np.stack([self.distance(points, i) for i in chains])
        least = each.min(0)
        return least - self.web * np.log(np.exp(-(each - least) / self.web).sum(0)), each

    def slope(self, points, chains):
        step = 0.004
        out = np.stack([self.skin(points + axis, chains)[0] - self.skin(points - axis, chains)[0]
                        for axis in np.eye(3) * step], 1)
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)

    def join(self, branch, points, normals):
        """New points and normals, and how free each point is of other limbs (0 joint, 1 free)."""
        own = self.index.get(id(branch))
        if own is None:
            return points, normals, np.ones(len(points))
        chains = self.near(points, own)
        if len(chains) == 1:
            return points, normals, np.ones(len(points))
        first, each = self.skin(points, chains)
        others = each[1:].min(0)
        free = np.clip((others - each[0]) / (4.0 * self.web), 0, 1)
        free = free * free * (3 - 2 * free)
        hold = 1 - free
        busy = np.flatnonzero(hold > 1e-3)
        moved, faced = points.copy(), normals.copy()
        spot = points[busy]
        for _ in range(4):
            level, each = self.skin(spot, chains)
            under = np.maximum(each[0] - each[1:].min(0), 0)
            # Its own side lies on the skin; past the middle of the joint it dives.
            spot = spot + self.slope(spot, chains) * np.clip(-0.6 * under - level, -self.web, self.web)[:, None]
        moved[busy] = points[busy] + (spot - points[busy]) * hold[busy, None]
        turned = faced[busy] * free[busy, None] + self.slope(moved[busy], chains) * hold[busy, None]
        faced[busy] = turned / np.maximum(np.linalg.norm(turned, axis=1, keepdims=True), 1e-9)
        return moved, faced, free
