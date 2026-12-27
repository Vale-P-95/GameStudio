"""The network of Velatura: from the slopes and the baked light to the small shades between."""

import torch
import torch.nn.functional as F
from torch import nn

SEEN = 7  # what features() gives for each point, and the baked light besides
# name, reads, adds, stride, grows, side of the filter, whether it stops at zero.
STEPS = [
    ("e0", "x", "", 1, False, 3, True),
    ("d1", "e0", "", 2, False, 3, True),
    ("e1", "d1", "", 1, False, 3, True),
    ("d2", "e1", "", 2, False, 3, True),
    ("e2", "d2", "", 1, False, 3, True),
    ("d3", "e2", "", 2, False, 3, True),
    ("e3", "d3", "", 1, False, 3, True),
    ("u2", "e3", "e2", 1, True, 3, True),
    ("u1", "u2", "e1", 1, True, 3, True),
    ("k0", "e0", "", 1, False, 1, False),
    ("u0", "u1", "k0", 1, True, 3, True),
    ("out", "u0", "", 1, False, 1, False),
]


class Net(nn.Module):
    """a, b, c: numbers kept at each point of the three grids, multiples of 4. Every cell of the
    first grid stands for 2 by 2 points of the picture it reads."""

    def __init__(self, a=8, b=12, c=16):
        super().__init__()
        self.sizes = (a, b, c)
        wide = {"x": (SEEN + 1) * 4, "e0": a, "d1": b, "e1": b, "d2": c, "e2": c, "d3": c, "e3": c}
        wide |= {"u2": b, "u1": a, "k0": a, "u0": a, "out": 4}
        for name, reads, _, stride, _, side, _ in STEPS:
            mode = "replicate" if side > 1 else "zeros"
            layer = nn.Conv2d(wide[reads], wide[name], side, stride, side // 2, padding_mode=mode)
            setattr(self, name, layer)
        # It starts from the baked light as it is.
        nn.init.zeros_(self.out.weight)
        nn.init.zeros_(self.out.bias)

    def forward(self, seen, baked):
        baked = F.pixel_unshuffle(baked, 2)
        made = {"x": torch.cat([F.pixel_unshuffle(seen, 2), baked * 2 - 1], 1)}
        for name, reads, adds, _, grows, _, stops in STEPS:
            value = made[reads]
            if grows:
                value = F.interpolate(value, size=made[adds].shape[-2:], mode="nearest")
            if adds:
                value = value + made[adds]
            value = getattr(self, name)(value)
            made[name] = F.relu(value) if stops else value
        open_share = torch.logit(baked.clamp(0.02, 0.98)) + made["out"]
        return F.pixel_shuffle(torch.sigmoid(open_share), 2)


def load(path):
    kept = torch.load(path)
    net = Net(*kept["sizes"])
    net.load_state_dict(kept["weights"])
    return net.eval()
