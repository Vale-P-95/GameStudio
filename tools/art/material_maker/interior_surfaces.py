"""Realistic, tileable interior surfaces of the Narrows harbour (2 m tiles, the wall 3 m, no ink lines).

Each surface is one custom shader node inside a Material Maker graph, so the .ptex opens in the
GUI and every slider (seed, wear, ...) re-makes a variant. Wear with a cause (footsteps, water,
smoke) is not baked here: it would repeat every 2 m, so the game shader adds it by position.

  python tools/art/material_maker/interior_surfaces.py <work_dir> --godot <bin> --mm <material-maker> [--size 4096] [names]
Writes <work_dir>/<name>.ptex and <name>_{albedo,normal,orm,height}.png. Needs numpy, Pillow, xvfb-run.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptex import Graph  # noqa: E402

# Periodic noise: every frequency is an integer number of cells across the tile.
COMMON = """
float nz_h(vec2 p, float s) { p = mod(p, 4096.0); vec3 q = fract(vec3(p.xyx) * 0.1031 + s * 0.0137);
    q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float nz_v(vec2 uv, vec2 f, float s) { vec2 p = uv * f; vec2 i = floor(p); vec2 t = fract(p); t = t*t*(3.0-2.0*t);
    float a = nz_h(mod(i, f), s), b = nz_h(mod(i + vec2(1,0), f), s);
    float c = nz_h(mod(i + vec2(0,1), f), s), d = nz_h(mod(i + vec2(1,1), f), s);
    return mix(mix(a, b, t.x), mix(c, d, t.x), t.y); }
float nz_f(vec2 uv, vec2 f, int oct, float s) { float sum = 0.0, amp = 0.5, tot = 0.0;
    for (int k = 0; k < oct; k++) { sum += amp * nz_v(uv, f, s + float(k) * 7.1); tot += amp; amp *= 0.55; f *= 2.0; }
    return sum / tot; }
// displacement that turns round cell dots into ragged holes
vec2 nz_w(vec2 uv, float f, float s) { return (vec2(nz_f(uv, vec2(f), 3, s + 1.3), nz_f(uv, vec2(f), 3, s + 2.9)) - 0.5) * (0.9 / f); }
// x: distance to nearest jittered point, y: distance to second, z: random id of the nearest
vec3 nz_cell(vec2 uv, vec2 f, float s) { vec2 p = uv * f; vec2 i = floor(p); vec3 r = vec3(9.0, 9.0, 0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(x, y); vec2 w = mod(c, f);
        vec2 o = vec2(nz_h(w, s), nz_h(w, s + 3.7)); float d = length(c + o - p);
        if (d < r.x) r = vec3(d, r.x, nz_h(w, s + 9.3)); else if (d < r.y) r.y = d; }
    return r; }
"""

# ---------------------------------------------------------------- worn wooden floor (grain along U)
WOOD = COMMON + """
// returns x: latewood, y: knot, z: crack, w: fibre
vec4 wood_layers(vec2 uv, float s) {
    float w1 = (nz_f(uv, vec2(2.0, 6.0), 4, s) - 0.5) * 0.62;
    float w2 = nz_f(uv, vec2(5.0, 24.0), 3, s + 11.0) - 0.5;
    vec3 k = nz_cell(uv, vec2(2.0, 5.0), s + 23.0);
    float has = step(0.83, k.z);
    vec2 kp = vec2(k.x, 0.0);
    float kn = has * (1.0 - smoothstep(0.05, 0.11, k.x * (1.0 + 1.2 * (nz_f(uv, vec2(40.0), 3, s + 2.0) - 0.5))));
    float flow = has * 0.55 * exp(-k.x * k.x * 22.0);
    float y = uv.y + w1 * 0.075 + w2 * 0.012 + flow * 0.07;
    float ring = y * 92.0 + nz_f(vec2(uv.x, y), vec2(1.0, 38.0), 3, s + 31.0) * 5.0;
    ring = fract(ring);
    float late = smoothstep(0.45, 0.93, ring) * (1.0 - smoothstep(0.93, 1.0, ring));
    late *= 0.45 + 0.85 * nz_v(vec2(uv.x, y), vec2(2.0, 57.0), s + 5.0);
    float yc = uv.y + w1 * 0.075 + (nz_f(uv, vec2(9.0, 3.0), 3, s + 41.0) - 0.5) * 0.02;
    float line = abs(nz_v(vec2(uv.x, yc), vec2(3.0, 46.0), s + 47.0) - 0.5);
    float gate = smoothstep(0.66, 0.8, nz_v(vec2(uv.x, yc), vec2(5.0, 23.0), s + 53.0));
    float crack = (1.0 - smoothstep(0.0, 0.055, line)) * gate;
    float fibre = nz_f(vec2(uv.x, y), vec2(70.0, 760.0), 3, s + 59.0);
    return vec4(late, kn, crack, fibre);
}
float wood_scratch(vec2 uv, float s) {
    float m = 0.0;
    for (int i = 0; i < 3; i++) {
        float fi = float(i);
        vec2 sh = i == 0 ? vec2(uv.x + uv.y, uv.y * 1.0) : (i == 1 ? vec2(uv.x, uv.y + uv.x) : vec2(uv.x - uv.y, uv.y));
        float l = abs(nz_v(sh, i == 1 ? vec2(9.0, 180.0) : vec2(7.0, 150.0), s + fi * 13.0) - 0.5);
        m = max(m, (1.0 - smoothstep(0.0, 0.03, l)) * smoothstep(0.7, 0.86, nz_v(uv, vec2(9.0), s + fi * 17.0 + 4.0)));
    }
    return m;
}
float wood_h(vec2 uv, float wear, float s) {
    vec4 l = wood_layers(uv, s);
    float h = 0.62 + l.x * 0.10 * (0.4 + wear) + (l.w - 0.5) * 0.07 + l.y * 0.06;
    h += (nz_f(uv, vec2(3.0, 7.0), 3, s + 71.0) - 0.5) * 0.30;          // hand-planed undulation
    vec3 d = nz_cell(uv, vec2(46.0), s + 73.0);
    h -= wear * 0.16 * step(0.86, d.z) * (1.0 - smoothstep(0.08, 0.26, d.x));   // dents
    h -= wear * wood_scratch(uv, s) * 0.07;
    h -= l.z * 0.38;
    return clamp(h, 0.0, 1.0);
}
vec3 wood_c(vec2 uv, float wear, float s) {
    vec4 l = wood_layers(uv, s);
    float big = nz_f(uv, vec2(2.0, 4.0), 4, s + 81.0);
    float mid = nz_f(uv, vec2(5.0, 34.0), 3, s + 83.0);
    vec3 c = mix(vec3(0.415, 0.290, 0.180), vec3(0.560, 0.420, 0.280), smoothstep(0.25, 0.75, mid));
    c = mix(c, vec3(0.50, 0.425, 0.335), smoothstep(0.45, 0.75, big) * 0.6);   // grey where the oil is gone
    c = mix(c, c * vec3(0.64, 0.57, 0.50), clamp(l.x, 0.0, 1.0) * 0.62);
    c *= 0.90 + 0.20 * l.w;
    c *= 1.0 - 0.15 * smoothstep(0.66, 0.90, nz_v(uv + vec2(0.0, (nz_f(uv, vec2(2.0, 6.0), 4, s) - 0.5) * 0.047), vec2(210.0, 1100.0), s + 61.0)) * (0.4 + l.x);
    vec3 kk = nz_cell(uv, vec2(2.0, 5.0), s + 23.0);
    float kring = 0.5 + 0.5 * sin(kk.x * 170.0 + 4.0 * nz_v(uv, vec2(30.0), s + 4.0));
    c = mix(c, vec3(0.23, 0.15, 0.09) * (0.75 + 0.45 * kring + 0.3 * l.w), l.y * 0.70);
    if (kk.z > 0.80) c *= 1.0 - 0.28 * exp(-pow((kk.x - 0.13) * 22.0, 2.0));
    c = mix(c, vec3(0.17, 0.12, 0.08), l.z * 0.8);
    vec3 d = nz_cell(uv, vec2(46.0), s + 73.0);
    c *= 1.0 - wear * 0.22 * step(0.86, d.z) * (1.0 - smoothstep(0.08, 0.24, d.x));
    float st = smoothstep(0.62, 0.78, nz_f(uv, vec2(4.0, 6.0), 4, s + 91.0));
    c *= 1.0 - 0.17 * st * wear;                                              // old spills
    c += wear * wood_scratch(uv, s) * 0.09;
    c *= 0.94 + 0.12 * nz_v(uv, vec2(620.0, 620.0), s + 97.0);                // pores
    return clamp(c, 0.0, 1.0);
}
float wood_r(vec2 uv, float wear, float s) {
    vec4 l = wood_layers(uv, s);
    float r = 0.66 + 0.20 * (nz_f(uv, vec2(4.0, 9.0), 4, s + 101.0) - 0.5) - 0.10 * l.x + l.z * 0.2;
    r += (0.5 - l.w) * 0.12 - wear * 0.06;
    return clamp(r, 0.25, 0.95);
}
"""

# ---------------------------------------------------------------- trowelled lime plaster (neutral)
PLASTER = COMMON + """
// overlapping trowel passes: each leaves a slightly raised flat with a soft ridge on one side
float plaster_trowel(vec2 uv, float s) {
    vec2 w = uv + (vec2(nz_f(uv, vec2(5.0), 3, s + 1.0), nz_f(uv, vec2(5.0), 3, s + 2.0)) - 0.5) * 0.09;
    float h = 0.0;
    for (int k = 0; k < 2; k++) {
        vec2 f = k == 0 ? vec2(5.0, 6.0) : vec2(8.0, 7.0);
        vec2 p = w * f; vec2 i = floor(p);
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
            vec2 c = i + vec2(x, y); vec2 m = mod(c, f); float sk = s + float(k) * 19.0;
            vec2 o = vec2(nz_h(m, sk), nz_h(m, sk + 5.0));
            float a = nz_h(m, sk + 8.0) * 6.2831;
            vec2 d = p - c - o; d = vec2(cos(a)*d.x + sin(a)*d.y, -sin(a)*d.x + cos(a)*d.y);
            float e = length(d / vec2(1.05, 0.55));
            float body = 1.0 - smoothstep(0.55, 1.0, e);
            float lip = exp(-pow((e - 0.78) * 7.0, 2.0)) * smoothstep(0.0, 0.5, d.x);
            h = mix(h, nz_h(m, sk + 13.0) * 0.55 + lip * 0.22, body * 0.8);
        }
    }
    return h;
}
float plaster_h(vec2 uv, float wear, float s) {
    float h = 0.20 + (nz_f(uv, vec2(6.0), 4, s + 21.0) - 0.5) * 0.42 + plaster_trowel(uv, s) * 0.62;
    h += (nz_f(uv, vec2(160.0), 3, s + 23.0) - 0.5) * 0.085;               // sand grain
    vec3 p = nz_cell(uv + nz_w(uv, 190.0, s), vec2(60.0), s + 29.0);
    h -= step(0.93, p.z) * (1.0 - smoothstep(0.02, 0.30 * (p.z - 0.9) * 8.0, p.x)) * 0.11;
    float l = abs(nz_f(uv, vec2(7.0), 4, s + 31.0) - 0.5);
    h -= wear * (1.0 - smoothstep(0.0, 0.006, l)) * smoothstep(0.6, 0.75, nz_v(uv, vec2(3.0), s + 33.0)) * 0.10;
    return clamp(h, 0.0, 1.0);
}
vec3 plaster_c(vec2 uv, float wear, float s) {
    float a = nz_f(uv, vec2(3.0), 5, s + 41.0), b = nz_f(uv, vec2(11.0), 4, s + 43.0);
    float c2 = nz_f(uv, vec2(45.0), 3, s + 45.0);
    float v = 0.815 + (a - 0.5) * 0.20 * (0.3 + wear) + (b - 0.5) * 0.12 + (c2 - 0.5) * 0.07;
    v += (plaster_trowel(uv, s) - 0.25) * 0.10;
    vec3 c = vec3(v) * vec3(1.0, 0.985, 0.955);
    c = mix(c, c * vec3(1.06, 1.02, 0.95), smoothstep(0.55, 0.8, nz_f(uv, vec2(5.0), 4, s + 47.0)));
    vec3 p = nz_cell(uv + nz_w(uv, 190.0, s), vec2(60.0), s + 29.0);
    c *= 1.0 - 0.09 * step(0.93, p.z) * (1.0 - smoothstep(0.02, 0.20, p.x));
    c *= 1.0 + (nz_f(uv, vec2(330.0), 3, s + 49.0) - 0.5) * 0.09;              // grain of the sand
    c = mix(c, c * 0.93, smoothstep(0.74, 0.92, nz_v(uv + nz_w(uv, 300.0, s), vec2(520.0), s + 51.0)));  // grains in the lime
    return clamp(c, 0.0, 1.0);
}
float plaster_r(vec2 uv, float wear, float s) {
    return clamp(0.86 + (nz_f(uv, vec2(9.0), 4, s + 61.0) - 0.5) * 0.18 - plaster_trowel(uv, s) * 0.07, 0.0, 1.0);
}
"""

# ---------------------------------------------------------------- rough grey ashlar with lime mortar
STONE = COMMON + """
const int ST_ROWS = 15;
// x: distance to the joint (tile units, >0 inside the stone), y: stone id, zw: position inside the stone -1..1
vec4 st_block(vec2 uv, float s) {
    vec2 w = uv + (vec2(nz_f(uv, vec2(14.0), 3, s + 1.0), nz_f(uv, vec2(8.0), 3, s + 2.0)) - 0.5) * vec2(0.028, 0.040)
                + (vec2(nz_f(uv, vec2(60.0), 3, s + 3.0), nz_f(uv, vec2(60.0), 3, s + 4.0)) - 0.5) * 0.0067;
    float tot = 0.0;
    for (int i = 0; i < ST_ROWS; i++) tot += 0.75 + 0.55 * nz_h(vec2(float(i), 3.0), s);
    float y = fract(w.y) * tot, y0 = 0.0, hh = 1.0; int row = 0;
    for (int i = 0; i < ST_ROWS; i++) { float h = 0.75 + 0.55 * nz_h(vec2(float(i), 3.0), s);
        if (y >= y0 && y < y0 + h) { row = i; hh = h; break; } y0 += h; }
    int n = 6 + int(nz_h(vec2(float(row), 7.0), s) * 3.99);
    float wt = 0.0;
    for (int i = 0; i < n; i++) wt += 0.55 + 0.9 * nz_h(vec2(float(row), float(i) + 11.0), s);
    float x = fract(w.x + nz_h(vec2(float(row), 5.0), s)) * wt, x0 = 0.0, ww = 1.0; int col = 0;
    for (int i = 0; i < n; i++) { float a = 0.55 + 0.9 * nz_h(vec2(float(row), float(i) + 11.0), s);
        if (x >= x0 && x < x0 + a) { col = i; ww = a; break; } x0 += a; }
    float dx = min(x - x0, x0 + ww - x) / wt, dy = min(y - y0, y0 + hh - y) / tot;
    float r = 0.008 + 0.0147 * nz_h(vec2(float(row), float(col)), s + 2.0);   // rounded corners
    float d = min(dx, dy);
    if (dx < r && dy < r) d = r - length(vec2(r - dx, r - dy));
    return vec4(d, nz_h(vec2(float(row), float(col) + 31.0), s),
                (x - x0) / ww * 2.0 - 1.0, (y - y0) / hh * 2.0 - 1.0);
}
float st_mortar(vec4 b, vec2 uv, float s) {   // 1 in the joint
    float gap = 0.0020 + 0.0043 * nz_f(uv, vec2(21.0), 3, s + 5.0);
    return 1.0 - smoothstep(gap - 0.0008, gap + 0.0008, b.x);
}
float stone_face(vec2 uv, vec4 b, float s) {
    vec2 off = vec2(b.y, fract(b.y * 7.13));
    vec3 c = nz_cell(uv + off * 0.3, vec2(20.0), s + 9.0);     // broken facets
    vec2 tilt = vec2(fract(b.y * 13.7), fract(b.y * 29.3)) - 0.5;
    float f = 0.62 + dot(tilt, b.zw) * 0.20 + (fract(b.y * 3.1) - 0.5) * 0.14;
    f += (c.z - 0.5) * 0.10 * smoothstep(0.0, 0.25, c.y - c.x);
    f += (nz_f(uv + off, vec2(21.0), 5, s + 11.0) - 0.5) * 0.34;
    f += (nz_f(uv + off, vec2(105.0), 3, s + 13.0) - 0.5) * 0.085;
    vec3 t = nz_cell(uv + off, vec2(87.0, 165.0), s + 15.0);   // chisel bites
    f -= (1.0 - smoothstep(0.1, 0.55, t.x)) * step(0.45, t.z) * 0.045;
    vec3 p = nz_cell(uv + nz_w(uv, 390.0, s), vec2(135.0), s + 17.0);
    f -= step(0.96, p.z) * (1.0 - smoothstep(0.1, 0.45, p.x)) * 0.05;
    float l = abs(nz_f(uv + off, vec2(8.0), 4, s + 19.0) - 0.5);
    f += (smoothstep(0.0, 0.03, l - 0.04) - 0.5) * step(0.5, fract(b.y * 17.9)) * 0.09;   // broken ledges
    return f;
}
float stone_h(vec2 uv, float wear, float s) {
    vec4 b = st_block(uv, s);
    float m = st_mortar(b, uv, s);
    float round_edge = smoothstep(0.002, 0.015 + 0.015 * wear * nz_f(uv, vec2(16.0), 3, s + 8.0) * 2.0, b.x);
    float face = stone_face(uv, b, s) - (1.0 - round_edge) * 0.26;
    float mortar = 0.22 + (nz_f(uv, vec2(180.0), 3, s + 23.0) - 0.5) * 0.14 + (nz_f(uv, vec2(27.0), 3, s + 25.0) - 0.5) * 0.14;
    mortar += smoothstep(0.6, 0.8, nz_v(uv + nz_w(uv, 390.0, s), vec2(450.0), s + 27.0)) * 0.05;
    return clamp(mix(face, min(mortar, face + 0.06), m), 0.0, 1.0);
}
vec3 stone_c(vec2 uv, float wear, float s) {
    vec4 b = st_block(uv, s);
    float m = st_mortar(b, uv, s);
    vec2 off = vec2(b.y, fract(b.y * 7.13));
    float id = fract(b.y * 5.77);
    vec3 c = mix(vec3(0.50, 0.49, 0.465), vec3(0.62, 0.60, 0.56), fract(b.y * 11.3));
    if (id > 0.72) c = mix(c, vec3(0.60, 0.545, 0.46), 0.5);       // warmer beds
    if (id < 0.16) c = mix(c, vec3(0.47, 0.48, 0.485), 0.6);         // bluer beds
    float a = nz_f(uv + off, vec2(9.0), 5, s + 31.0), d = nz_f(uv + off, vec2(42.0), 4, s + 33.0);
    c *= 0.74 + 0.52 * a;
    c *= 0.86 + 0.28 * d;
    float l = nz_f(uv + off, vec2(14.0), 5, s + 35.0);
    c = mix(c, vec3(0.70, 0.695, 0.66), smoothstep(0.62, 0.72, l) * 0.45);   // pale lichen and salt
    c = mix(c, vec3(0.50, 0.415, 0.29), smoothstep(0.64, 0.76, nz_f(uv, vec2(10.0), 5, s + 37.0)) * 0.30);
    float q = nz_f(uv + nz_w(uv, 270.0, s), vec2(360.0), 3, s + 39.0);
    c *= 1.0 + (q - 0.5) * 0.22;                                                // grain of the limestone
    c = mix(c, c * 1.09, smoothstep(0.76, 0.93, nz_v(uv + nz_w(uv, 315.0, s), vec2(465.0), s + 40.0)));
    c += wear * 0.07 * (1.0 - smoothstep(0.004, 0.015, b.x)) * smoothstep(0.45, 0.7, d);  // chipped arrises
    vec3 mc = vec3(0.60, 0.575, 0.52) * (0.80 + 0.40 * nz_f(uv, vec2(90.0), 4, s + 41.0));
    mc *= 1.0 + (nz_f(uv + nz_w(uv, 450.0, s), vec2(570.0), 3, s + 43.0) - 0.5) * 0.22;
    return clamp(mix(c, mc, m), 0.0, 1.0);
}
float stone_r(vec2 uv, float wear, float s) {
    vec4 b = st_block(uv, s);
    float r = 0.74 + (nz_f(uv, vec2(18.0), 4, s + 51.0) - 0.5) * 0.24;
    return clamp(mix(r, 0.93, st_mortar(b, uv, s)), 0.0, 1.0);
}
"""

# name: (glsl, function prefix, relief in metres, wear, seed, normal strength)
SPECS = {
    "porto_floor_wood": (WOOD, "wood", 0.007, 0.6, 3.0),
    "porto_lime_plaster": (PLASTER, "plaster", 0.018, 0.4, 5.0),
    "porto_stone_wall": (STONE, "stone", 0.032, 0.5, 2.0),
}
TILE_M = {"porto_floor_wood": 2.0, "porto_lime_plaster": 2.0, "porto_stone_wall": 3.0}


def graph(name):
    glsl, pre, depth, wear, seed = SPECS[name]
    g = Graph(name)

    def slider(n, lo, hi, v, label):
        return {"name": n, "type": "float", "min": lo, "max": hi, "step": 0.01 if hi <= 1 else 1.0,
                "default": v, "label": label, "control": "None"}

    sh = g.node("shader", wear=wear, variant=seed)
    g.nodes[-1]["shader_model"] = {
        "name": name, "global": glsl, "instance": "", "code": "", "inputs": [], "longdesc": "", "shortdesc": name,
        "parameters": [slider("wear", 0, 1, wear, "Wear"), slider("variant", 0, 99, seed, "Variant")],
        "outputs": [
            {"type": "rgb", "rgb": "%s_c(fract($uv), $wear, $variant)" % pre},
            {"type": "f", "f": "%s_h(fract($uv), $wear, $variant)" % pre},
            {"type": "f", "f": "%s_r(fract($uv), $wear, $variant)" % pre},
        ],
    }
    # slope of a normalised height -> Material Maker strength: relief over tile, times its own scale
    strength = depth / TILE_M[name] * 28.0
    mat = g.material(sh, sh, normal_strength=strength, size=12)
    for c in g.connections:  # albedo, roughness and height come from different ports of the shader
        if c["from"] == sh:
            if c["to"] == mat:
                c["from_port"] = 0 if c["to_port"] == 0 else 1
            else:
                c["from_port"] = 1
    g.link(sh, mat, 2, 2)
    return g, depth


def blur(a, sigma):
    """Periodic gaussian blur (FFT), so the occlusion also tiles."""
    h, w = a.shape
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None, :]
    k = np.exp(-2 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy))
    return np.fft.irfft2(np.fft.rfft2(a) * k, s=a.shape).astype(np.float32)


def occlusion(height, depth, tile):
    n = height.shape[0]
    ao = np.zeros_like(height)
    for metres, weight in ((0.006, 0.35), (0.02, 0.4), (0.06, 0.25)):
        sigma = metres / tile * n
        hole = np.maximum(blur(height, sigma) - height, 0) * depth / metres
        ao += weight * np.clip(hole * 1.6, 0, 1)
    return np.clip(1.0 - ao, 0.25, 1.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("names", nargs="*", default=list(SPECS))
    ap.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    ap.add_argument("--mm", required=True)
    ap.add_argument("--size", type=int, default=4096)
    a = ap.parse_args()
    work = os.path.abspath(a.work)
    os.makedirs(work, exist_ok=True)
    env = dict(os.environ)
    if os.path.isfile("/opt/lavapipe/lvp_icd.json"):
        env["VK_ICD_FILENAMES"] = "/opt/lavapipe/lvp_icd.json"
        env.pop("VK_DRIVER_FILES", None)
    for name in a.names or SPECS:
        t = time.time()
        g, depth = graph(name)
        for node in g.nodes:
            if node["type"] in ("material", "normal_map2"):
                node["parameters"]["size"] = a.size.bit_length() - 1
        ptex = os.path.join(work, name + ".ptex")
        g.save(ptex)
        cmd = [a.godot, "--rendering-driver", "vulkan", "--path", a.mm, "--export-material",
               "-t", "Godot/Godot 4 Standard", "-o", work, "--size", str(a.size), ptex]
        if shutil.which("xvfb-run"):
            cmd = ["xvfb-run", "-a"] + cmd
        log = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=1500)
        base = os.path.join(work, name)
        if not os.path.exists(base + "_normal.png") or os.path.getmtime(base + "_normal.png") < t:
            raise SystemExit(name + " failed:\n" + (log.stdout + log.stderr)[-3000:])
        hm = Image.open(base + "_heightmap.png")
        h = np.asarray(hm, np.float32)
        h = (h[..., 0] if h.ndim == 3 else h) / (65535.0 if hm.mode.startswith("I") else 255.0)
        h = 1.0 - h  # Material Maker exports depth (white = deepest); the game wants height
        Image.fromarray((h * 255 + 0.5).astype(np.uint8)).save(base + "_heightmap.png")
        ao = occlusion(h, depth, TILE_M[name])
        rough = Image.open(base + "_orm.png").convert("RGB").split()[1] if os.path.exists(base + "_orm.png") \
            else None
        if rough is None:
            raise SystemExit(name + ": no ORM exported")
        Image.merge("RGB", (Image.fromarray((ao * 255).astype(np.uint8)), rough,
                            Image.new("L", rough.size, 0))).save(base + "_orm.png")
        print(name, "%.0f s" % (time.time() - t), "height mode", hm.mode, flush=True)


if __name__ == "__main__":
    main()
