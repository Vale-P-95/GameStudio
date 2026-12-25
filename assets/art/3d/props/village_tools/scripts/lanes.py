"""Layout of the shared atlas: full-width strips ("lanes") that repeat along U."""

SIZE = 4096
# name: (height in pixels, roughness, metallic)
_HEIGHTS = {
    "ash_a": (256, 0.80, 0.0),
    "ash_b": (256, 0.80, 0.0),
    "ash_grey": (256, 0.90, 0.0),
    "end_grain": (256, 0.88, 0.0),
    "dark_a": (256, 0.72, 0.0),
    "dark_b": (256, 0.72, 0.0),
    "iron": (384, 0.62, 0.55),
    "steel": (256, 0.42, 0.65),
    "rust": (128, 0.85, 0.25),
    "straw": (320, 0.92, 0.0),
    "bristle": (192, 0.95, 0.0),
    "linen": (512, 0.98, 0.0),
    "leather": (256, 0.78, 0.0),
    "rope": (128, 0.95, 0.0),
    "cord": (128, 0.95, 0.0),
    "horn": (96, 0.45, 0.0),
    "feather": (160, 0.85, 0.0),
}

LANES = {}
_top = 0
for _name, (_height, _rough, _metal) in _HEIGHTS.items():
    LANES[_name] = {"top": _top, "height": _height, "rough": _rough, "metal": _metal}
    _top += _height
assert _top == SIZE, _top

# Texels kept free at both sides of a lane, so that mipmaps do not mix two materials.
MARGIN = 10
END_DISCS = 16
