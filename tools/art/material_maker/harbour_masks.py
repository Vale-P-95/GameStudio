"""Shared masks of the harbour surfaces, made in Material Maker: what life and weather leave on them.

  python tools/art/material_maker/harbour_masks.py <work_dir> --godot <bin> --mm <material-maker>
Writes the two graphs (.ptex, they open in the GUI) and, for each, <name>.png with four channels:
  porto_segni    R lichen, G moss, B water streaks (they run along V), A broad stains. Tile 2.5 m.
  porto_scaglie  R where plaster comes off first, G where paint leaves wood first (grain along V),
                 B hairline cracks, A grime. Tile 1.25 m.
Every channel is a field to cut with a threshold in the game shader, never a finished drawing: the
same picture gives three colonies of lichen or a wall covered with them.
"""
import sys

import numpy as np
from PIL import Image

import interior_surfaces as surfaces

MARKS = surfaces.COMMON + """
// a colony: 1 at the heart, 0 at its torn rim; the bigger ones win
float mk_colony(vec2 uv, float f, float s) {
    vec2 w = uv + nz_w(uv, f * 5.0, s) * 2.4 + nz_w(uv, f * 21.0, s + 5.0) * 2.2;
    vec2 p = w * f; vec2 i = floor(p); float best = 0.0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(x, y); vec2 m = mod(c, vec2(f));
        vec2 o = vec2(nz_h(m, s), nz_h(m, s + 3.7)); float r = 0.18 + 0.62 * pow(nz_h(m, s + 9.3), 2.0);
        best = max(best, (1.0 - length(c + o - p) / r) * (0.35 + 0.65 * nz_h(m, s + 15.0))); }
    return best;
}
float mk_lichen(vec2 uv, float s) {
    float where = nz_f(uv, vec2(3.0), 4, s + 1.0);
    float l = max(mk_colony(uv, 9.0, s), max(mk_colony(uv, 21.0, s + 31.0) * 0.95, mk_colony(uv, 52.0, s + 57.0) * 0.85));
    l *= smoothstep(0.30, 0.72, where);
    float crumbs = nz_f(uv, vec2(260.0), 3, s + 71.0);                // the crust is made of crumbs
    return clamp(l * 1.25 + (crumbs - 0.5) * 0.42 * step(0.02, l), 0.0, 1.0);
}
float mk_moss(vec2 uv, float s) {
    vec2 w = uv + nz_w(uv, 12.0, s);
    float big = smoothstep(0.34, 0.74, nz_f(w, vec2(4.0), 6, s + 81.0));
    vec3 t = nz_cell(uv, vec2(150.0), s + 83.0);                      // tufts, 15 mm
    vec3 u = nz_cell(uv, vec2(330.0), s + 85.0);
    float tuft = (1.0 - smoothstep(0.0, 0.8, t.x)) * 0.6 + (1.0 - smoothstep(0.0, 0.8, u.x)) * 0.4;
    return clamp(big * 0.78 + (tuft - 0.4) * 0.42, 0.0, 1.0);
}
float mk_streak(vec2 uv, float s) {
    float x = uv.x + (nz_f(uv, vec2(4.0, 9.0), 4, s + 91.0) - 0.5) * 0.03;
    float wide = nz_f(vec2(x, uv.y), vec2(17.0, 2.0), 3, s + 93.0);
    float thin = nz_f(vec2(x, uv.y), vec2(70.0, 3.0), 3, s + 95.0);
    return clamp(smoothstep(0.30, 0.80, wide * 0.62 + thin * 0.38) * (0.85 + 0.3 * nz_f(uv, vec2(90.0, 30.0), 3, s + 97.0)), 0.0, 1.0);
}
vec3 marks_c(vec2 uv, float wear, float s) { return vec3(mk_lichen(uv, s), mk_moss(uv, s + 11.0), mk_streak(uv, s + 23.0)); }
float marks_h(vec2 uv, float wear, float s) { return 0.5; }
float marks_r(vec2 uv, float wear, float s) {
    vec2 w = uv + (vec2(nz_f(uv, vec2(5.0), 4, s + 1.0), nz_f(uv, vec2(5.0), 4, s + 2.0)) - 0.5) * 0.16;
    return clamp((nz_f(w, vec2(3.0), 7, s + 101.0) - 0.5) * 1.9 + 0.5, 0.0, 1.0);
}
"""

FLAKES = surfaces.COMMON + """
// plaster lets go in plates: every irregular plate has its moment, earlier where the wall is weak
float fl_plaster(vec2 uv, float s) {
    vec2 w = uv + nz_w(uv, 9.0, s) * 1.6 + nz_w(uv, 37.0, s + 3.0) * 1.3;
    float weak = nz_f(w, vec2(3.0), 4, s + 5.0);
    vec3 a = nz_cell(w, vec2(13.0), s + 7.0); vec3 b = nz_cell(w, vec2(41.0), s + 9.0);
    float f = (weak - 0.5) * 1.5 + 0.5 + (a.z - 0.5) * 0.30 + (b.z - 0.5) * 0.14;
    return clamp(f + (nz_f(uv, vec2(160.0), 3, s + 11.0) - 0.5) * 0.06, 0.0, 1.0);
}
// paint leaves wood in long scales along the grain
float fl_paint(vec2 uv, float s) {
    vec2 w = uv + vec2(nz_f(uv, vec2(30.0, 9.0), 3, s + 1.0) - 0.5, (nz_f(uv, vec2(40.0, 12.0), 3, s + 2.0) - 0.5) * 3.0) * 0.016;
    float weak = nz_f(w, vec2(7.0, 2.0), 5, s + 21.0);
    vec3 a = nz_cell(w, vec2(64.0, 11.0), s + 23.0); vec3 b = nz_cell(w, vec2(170.0, 30.0), s + 25.0);
    float grain = nz_f(w, vec2(190.0, 5.0), 3, s + 27.0);
    return clamp((weak - 0.5) * 1.45 + 0.5 + (a.z - 0.5) * 0.26 + (b.z - 0.5) * 0.14 + (grain - 0.5) * 0.55, 0.0, 1.0);
}
float fl_crack(vec2 uv, float s) {
    vec2 w = uv + nz_w(uv, 11.0, s) * 2.0 + nz_w(uv, 60.0, s + 4.0) * 1.2;
    vec3 a = nz_cell(w, vec2(6.0), s + 41.0);
    float line = 1.0 - smoothstep(0.0, 0.022, a.y - a.x);
    return line * smoothstep(0.42, 0.62, nz_f(uv, vec2(5.0), 4, s + 43.0));
}
vec3 flakes_c(vec2 uv, float wear, float s) { return vec3(fl_plaster(uv, s), fl_paint(uv, s + 13.0), fl_crack(uv, s + 29.0)); }
float flakes_h(vec2 uv, float wear, float s) { return 0.5; }
float flakes_r(vec2 uv, float wear, float s) { return clamp((nz_f(uv + nz_w(uv, 8.0, s), vec2(9.0), 7, s + 51.0) - 0.5) * 2.0 + 0.5, 0.0, 1.0); }
"""

surfaces.SPECS.clear()
surfaces.SPECS["porto_segni"] = (MARKS, "marks", 0.001, 0.5, 3.0, 2.5, 2048, None)
surfaces.SPECS["porto_scaglie"] = (FLAKES, "flakes", 0.001, 0.5, 8.0, 1.25, 2048, None)


def ranked(field):
    """Spreads a field evenly between 0 and 1, so a threshold in the game is a share of the surface."""
    some = np.sort(field[::8, ::8].ravel())
    noise = np.random.default_rng(1).uniform(-0.5, 0.5, field.shape) / 255.0
    return np.interp(field + noise, some, np.linspace(0, 1, some.size))


if __name__ == "__main__":
    # a mask has no relief of its own, so the check against flat normal maps does not apply
    surfaces.FLAT_ALLOWED = set(surfaces.SPECS)
    surfaces.main()
    work = sys.argv[1]
    for name, even in (("porto_segni", "GA"), ("porto_scaglie", "RGA")):
        colour = np.asarray(Image.open(f"{work}/{name}_albedo.png").convert("RGB"), np.float32) / 255
        last = np.asarray(Image.open(f"{work}/{name}_orm.png").convert("RGB"), np.float32)[..., 1:2] / 255
        four = np.concatenate([colour, last], -1)
        for i, c in enumerate("RGBA"):
            if c in even:
                four[..., i] = ranked(four[..., i])
        Image.fromarray((np.clip(four, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(f"{work}/{name}.png")
        print(name, four.mean((0, 1)).round(2))
