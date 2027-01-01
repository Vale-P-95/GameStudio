"""Realistic, tileable interior surfaces of the Narrows harbour (no ink lines; tile sizes in SPECS).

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
    float has = step(0.90, k.z);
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
    float h = 0.62 + l.x * 0.06 * (0.4 + wear) + (l.w - 0.5) * 0.045 + l.y * 0.06;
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
    vec3 c = mix(vec3(0.420, 0.322, 0.236), vec3(0.488, 0.380, 0.280), smoothstep(0.25, 0.75, mid));
    c = mix(c, vec3(0.485, 0.432, 0.368), smoothstep(0.40, 0.72, big) * 0.45);   // grey where the oil is gone
    c = mix(c, c * vec3(0.68, 0.63, 0.57), clamp(l.x, 0.0, 1.0) * 0.22);
    float grime = nz_f(uv, vec2(7.0, 11.0), 5, s + 87.0);
    c *= 0.82 + 0.36 * grime;                                                  // trodden dirt
    c = mix(c, c * 0.84, smoothstep(0.60, 0.78, nz_f(uv, vec2(23.0, 37.0), 4, s + 89.0)) * wear);
    c *= 0.945 + 0.11 * l.w;
    c *= 1.0 - 0.07 * smoothstep(0.66, 0.90, nz_v(uv + vec2(0.0, (nz_f(uv, vec2(2.0, 6.0), 4, s) - 0.5) * 0.047), vec2(210.0, 1100.0), s + 61.0)) * (0.4 + l.x);
    vec3 kk = nz_cell(uv, vec2(2.0, 5.0), s + 23.0);
    float kring = 0.5 + 0.5 * sin(kk.x * 170.0 + 4.0 * nz_v(uv, vec2(30.0), s + 4.0));
    c = mix(c, vec3(0.27, 0.19, 0.125) * (0.8 + 0.35 * kring + 0.3 * l.w), l.y * 0.50);
    if (kk.z > 0.90) c *= 1.0 - 0.28 * exp(-pow((kk.x - 0.13) * 22.0, 2.0));
    c = mix(c, vec3(0.20, 0.145, 0.10), l.z * 0.55);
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
    float r = 0.84 + 0.14 * (nz_f(uv, vec2(4.0, 9.0), 4, s + 101.0) - 0.5) - 0.10 * l.x + l.z * 0.2;
    r += (0.5 - l.w) * 0.12 - wear * 0.06;
    return clamp(r, 0.55, 0.97);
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
float plaster_crack(vec2 uv, float s) {   // a few short wandering hairlines
    float m = 0.0;
    for (int i = 0; i < 4; i++) {
        float fi = float(i);
        vec2 c = vec2(nz_h(vec2(fi, 1.0), s), nz_h(vec2(fi, 2.0), s));
        float ang = 1.2 + (nz_h(vec2(fi, 3.0), s) - 0.5) * 1.6;
        float len = 0.07 + 0.11 * nz_h(vec2(fi, 4.0), s);
        vec2 d = fract(uv - c + 0.5) - 0.5;
        vec2 q = vec2(cos(ang) * d.x + sin(ang) * d.y, -sin(ang) * d.x + cos(ang) * d.y);
        q.y += (nz_f(uv, vec2(23.0), 4, s + fi) - 0.5) * 0.035 + (nz_f(uv, vec2(90.0), 2, s + fi + 3.0) - 0.5) * 0.006;
        float end = 1.0 - smoothstep(0.35, 1.0, abs(q.x) / len);
        m = max(m, (1.0 - smoothstep(0.0002, 0.0004 + 0.0014 * end, abs(q.y))) * step(0.001, end));
    }
    return m;
}
float plaster_h(vec2 uv, float wear, float s) {
    float h = 0.16 + (nz_f(uv, vec2(5.0), 3, s + 21.0) - 0.5) * 0.95 + plaster_trowel(uv, s) * 0.55;
    h -= plaster_crack(uv, s) * (0.05 + 0.08 * wear);
    h += (nz_f(uv, vec2(160.0), 3, s + 23.0) - 0.5) * 0.085;               // sand grain
    vec3 p = nz_cell(uv + nz_w(uv, 190.0, s), vec2(60.0), s + 29.0);
    h -= step(0.975, p.z) * (1.0 - smoothstep(0.02, 0.30, p.x)) * 0.09;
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
    c *= 1.0 - 0.07 * step(0.975, p.z) * (1.0 - smoothstep(0.02, 0.20, p.x));
    c *= 1.0 - 0.22 * plaster_crack(uv, s);
    c *= 1.0 + (plaster_trowel(uv + vec2(0.006, -0.009), s) - plaster_trowel(uv, s)) * 0.20;   // edges of the passes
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
    vec2 w = uv + (vec2(nz_f(uv, vec2(14.0), 3, s + 1.0), nz_f(uv, vec2(8.0), 3, s + 2.0)) - 0.5) * vec2(0.007, 0.006)
                + (vec2(nz_f(uv, vec2(60.0), 3, s + 3.0), nz_f(uv, vec2(60.0), 3, s + 4.0)) - 0.5) * 0.0067;
    float tot = 0.0;
    for (int i = 0; i < ST_ROWS; i++) tot += 0.85 + 0.30 * nz_h(vec2(float(i), 3.0), s);
    float y = fract(w.y) * tot, y0 = 0.0, hh = 1.0; int row = 0;
    for (int i = 0; i < ST_ROWS; i++) { float h = 0.85 + 0.30 * nz_h(vec2(float(i), 3.0), s);
        if (y >= y0 && y < y0 + h) { row = i; hh = h; break; } y0 += h; }
    int n = 10 + int(nz_h(vec2(float(row), 7.0), s) * 2.99);
    float wt = 0.0;
    for (int i = 0; i < n; i++) wt += 0.75 + 0.5 * nz_h(vec2(float(row), float(i) + 11.0), s);
    float x = fract(w.x + (mod(float(row), 2.0) * 0.5 + 0.3 * nz_h(vec2(float(row), 5.0), s)) / float(n)) * wt, x0 = 0.0, ww = 1.0; int col = 0;
    for (int i = 0; i < n; i++) { float a = 0.75 + 0.5 * nz_h(vec2(float(row), float(i) + 11.0), s);
        if (x >= x0 && x < x0 + a) { col = i; ww = a; break; } x0 += a; }
    float dx = min(x - x0, x0 + ww - x) / wt, dy = min(y - y0, y0 + hh - y) / tot;
    float r = 0.002 + 0.005 * nz_h(vec2(float(row), float(col)), s + 2.0);   // rounded corners
    float d = min(dx, dy);
    if (dx < r && dy < r) d = r - length(vec2(r - dx, r - dy));
    return vec4(d, nz_h(vec2(float(row), float(col) + 31.0), s),
                (x - x0) / ww * 2.0 - 1.0, (y - y0) / hh * 2.0 - 1.0);
}
float st_chip(vec2 uv, float s) {   // bites out of the edges
    return smoothstep(0.55, 0.78, nz_f(uv, vec2(30.0), 4, s + 61.0));
}
float st_mortar(vec4 b, vec2 uv, float s) {   // 1 in the joint
    b.x -= st_chip(uv, s) * 0.0045;
    float gap = 0.0020 + 0.0043 * nz_f(uv, vec2(21.0), 3, s + 5.0);
    return 1.0 - smoothstep(gap - 0.0008, gap + 0.0008, b.x);
}
float stone_face(vec2 uv, vec4 b, float s) {
    vec2 off = vec2(b.y, fract(b.y * 7.13));
    vec3 c = nz_cell(uv + off * 0.3, vec2(20.0), s + 9.0);     // broken facets
    vec2 tilt = vec2(fract(b.y * 13.7), fract(b.y * 29.3)) - 0.5;
    float f = 0.62 + dot(tilt, b.zw) * 0.12 + (fract(b.y * 3.1) - 0.5) * 0.09;
    f += (c.z - 0.5) * 0.10 * smoothstep(0.0, 0.25, c.y - c.x);
    f += (nz_f(uv + off, vec2(21.0), 5, s + 11.0) - 0.5) * 0.28;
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
    float face = stone_face(uv, b, s) - (1.0 - round_edge) * 0.20 - st_chip(uv, s) * (1.0 - smoothstep(0.004, 0.022, b.x)) * 0.22;
    float mortar = 0.08 + (nz_f(uv, vec2(180.0), 3, s + 23.0) - 0.5) * 0.14 + (nz_f(uv, vec2(27.0), 3, s + 25.0) - 0.5) * 0.14;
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


# ---------------------------------------------------------------- pale sawn timber (roof, boat, furniture)
PALE = WOOD + """
float pale_saw(vec2 uv, float s) {   // teeth marks across the grain, in uneven runs
    float bend = (uv.y - 0.5) * (uv.y - 0.5);
    float ph = uv.x * 150.0 + sin(uv.y * 6.2831 * 3.0) * 0.9 + nz_f(uv, vec2(9.0, 7.0), 3, s + 111.0) * 4.0;
    float line = pow(0.5 + 0.5 * sin(ph * 6.2831), 6.0);
    return line * smoothstep(0.35, 0.65, nz_f(uv, vec2(3.0, 11.0), 3, s + 113.0));
}
float pale_h(vec2 uv, float wear, float s) {
    vec4 l = wood_layers(uv, s);
    float h = 0.62 + l.x * 0.03 + (l.w - 0.5) * 0.055 + (nz_f(uv, vec2(3.0, 7.0), 3, s + 71.0) - 0.5) * 0.16;
    h += (nz_f(uv, vec2(180.0, 420.0), 2, s + 115.0) - 0.5) * 0.09;
    return clamp(h - pale_saw(uv, s) * 0.11 - l.z * 0.30, 0.0, 1.0);
}
vec3 pale_c(vec2 uv, float wear, float s) {
    vec4 l = wood_layers(uv, s);
    float mid = nz_f(uv, vec2(4.0, 29.0), 4, s + 83.0), big = nz_f(uv, vec2(2.0, 5.0), 4, s + 81.0);
    vec3 c = mix(vec3(0.66, 0.545, 0.395), vec3(0.755, 0.645, 0.485), smoothstep(0.3, 0.7, mid));
    c = mix(c, vec3(0.62, 0.595, 0.54), smoothstep(0.45, 0.75, big) * wear);     // silvered by salt air
    c = mix(c, c * vec3(0.78, 0.70, 0.60), clamp(l.x, 0.0, 1.0) * 0.30);
    c *= 0.95 + 0.10 * l.w;
    c = mix(c, vec3(0.34, 0.245, 0.16), l.y * 0.60);
    c = mix(c, vec3(0.36, 0.28, 0.20), l.z * 0.5);
    c *= 1.0 - 0.07 * pale_saw(uv, s);
    c *= 0.90 + 0.20 * nz_f(uv, vec2(13.0, 17.0), 5, s + 117.0);
    return clamp(c, 0.0, 1.0);
}
float pale_r(vec2 uv, float wear, float s) { return clamp(0.86 + (nz_f(uv, vec2(5.0, 11.0), 4, s + 101.0) - 0.5) * 0.2, 0.0, 1.0); }
"""

# ---------------------------------------------------------------- dark hewn oak (beams, stair, counter)
OAK = WOOD + """
float oak_ray(vec2 uv, float s) {   // medullary flecks of quartered oak
    return smoothstep(0.70, 0.86, nz_v(vec2(uv.x + uv.y * 3.0, uv.y), vec2(130.0, 420.0), s + 121.0))
         * smoothstep(0.45, 0.7, nz_f(uv, vec2(5.0, 9.0), 3, s + 123.0));
}
float oak_check(vec2 uv, float s) {   // drying splits along the grain
    float y = uv.y + (nz_f(uv, vec2(3.0, 9.0), 4, s + 125.0) - 0.5) * 0.05;
    float line = abs(nz_v(vec2(uv.x, y), vec2(2.0, 31.0), s + 127.0) - 0.5);
    return (1.0 - smoothstep(0.0, 0.045, line)) * smoothstep(0.62, 0.78, nz_v(vec2(uv.x, y), vec2(4.0, 17.0), s + 129.0));
}
float oak_h(vec2 uv, float wear, float s) {
    vec4 l = wood_layers(uv, s);
    float h = 0.62 + l.x * 0.07 + (l.w - 0.5) * 0.055 + (nz_f(uv, vec2(3.0, 6.0), 3, s + 71.0) - 0.5) * 0.34;
    return clamp(h - oak_check(uv, s) * 0.42 - l.z * 0.2, 0.0, 1.0);
}
vec3 oak_c(vec2 uv, float wear, float s) {
    vec4 l = wood_layers(uv, s);
    float mid = nz_f(uv, vec2(5.0, 34.0), 3, s + 83.0), big = nz_f(uv, vec2(2.0, 4.0), 4, s + 81.0);
    vec3 c = mix(vec3(0.245, 0.170, 0.108), vec3(0.355, 0.255, 0.165), smoothstep(0.25, 0.75, mid));
    c = mix(c, vec3(0.34, 0.285, 0.225), smoothstep(0.5, 0.78, big) * wear);
    c = mix(c, c * 0.68, clamp(l.x, 0.0, 1.0) * 0.42);
    c *= 0.92 + 0.16 * l.w;
    c = mix(c, c * 1.45, oak_ray(uv, s) * 0.5);
    c = mix(c, vec3(0.13, 0.09, 0.06), max(l.y * 0.6, oak_check(uv, s) * 0.85));
    c *= 0.85 + 0.30 * nz_f(uv, vec2(9.0, 13.0), 5, s + 117.0);
    return clamp(c, 0.0, 1.0);
}
float oak_r(vec2 uv, float wear, float s) {   // hands have polished it here and there
    return clamp(0.78 - 0.22 * smoothstep(0.55, 0.75, nz_f(uv, vec2(3.0, 5.0), 4, s + 131.0)) + oak_check(uv, s) * 0.2, 0.0, 1.0);
}
"""

# ---------------------------------------------------------------- dressed stone without joints (flags, arches, troughs)
CHISEL = COMMON + """
// strokes of the point chisel: short grooves, each patch with its own direction
float chisel_marks(vec2 uv, float s) {
    float m = 0.0; vec2 f = vec2(30.0); vec2 p = uv * f; vec2 i = floor(p);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(x, y); vec2 w = mod(c, f);
        float a = 0.8 + (nz_v(w / f, vec2(5.0), s + 3.0) - 0.5) * 3.0 + (nz_h(w, s + 4.0) - 0.5) * 0.5;
        vec2 d = p - c - vec2(nz_h(w, s), nz_h(w, s + 1.0));
        d = vec2(cos(a) * d.x + sin(a) * d.y, -sin(a) * d.x + cos(a) * d.y);
        float e = length(d / vec2(0.95, 0.17));
        m = max(m, (1.0 - smoothstep(0.3, 1.0, e)) * step(0.52, nz_h(w, s + 2.0)));
    }
    return m;
}
float chisel_h(vec2 uv, float wear, float s) {
    float h = 0.55 + (nz_f(uv, vec2(5.0), 5, s + 11.0) - 0.5) * 0.55 + (nz_f(uv, vec2(40.0), 4, s + 13.0) - 0.5) * 0.18;
    h -= chisel_marks(uv, s) * (0.095 - 0.05 * wear);
    vec3 p = nz_cell(uv + nz_w(uv, 260.0, s), vec2(70.0), s + 17.0);
    h -= step(0.94, p.z) * (1.0 - smoothstep(0.1, 0.45, p.x)) * 0.10;
    return clamp(h, 0.0, 1.0);
}
vec3 chisel_c(vec2 uv, float wear, float s) {
    vec3 c = vec3(0.555, 0.545, 0.520) * (0.72 + 0.56 * nz_f(uv, vec2(4.0), 6, s + 31.0));
    c = mix(c, vec3(0.60, 0.535, 0.43), smoothstep(0.55, 0.75, nz_f(uv, vec2(3.0), 5, s + 37.0)) * 0.6);
    c *= 0.88 + 0.24 * nz_f(uv + nz_w(uv, 180.0, s), vec2(180.0), 3, s + 39.0);
    c = mix(c, vec3(0.70, 0.695, 0.66), smoothstep(0.64, 0.76, nz_f(uv, vec2(11.0), 5, s + 35.0)) * 0.4);
    c *= 1.0 + 0.035 * chisel_marks(uv, s);
    return clamp(c, 0.0, 1.0);
}
float chisel_r(vec2 uv, float wear, float s) { return clamp(0.80 - 0.18 * wear * smoothstep(0.45, 0.7, nz_f(uv, vec2(4.0), 4, s + 51.0)), 0.0, 1.0); }
"""

# ---------------------------------------------------------------- flaking paint on wood (shutters, doors, oars); B of ORM = paint
PAINT = PALE + """
float paint_m(vec2 uv, float wear, float s) {   // 1 where the paint holds; flakes run with the grain
    vec4 l = wood_layers(uv, s);
    float n = nz_f(uv, vec2(7.0, 26.0), 5, s + 141.0) * 0.75 + nz_f(uv, vec2(31.0, 90.0), 3, s + 143.0) * 0.25 - l.x * 0.06;
    float edge = 0.20 + 0.34 * wear;
    return smoothstep(edge - 0.006, edge + 0.006, n) * (1.0 - l.z);
}
float paint_h(vec2 uv, float wear, float s) {
    float m = paint_m(uv, wear, s);
    float wood = pale_h(uv, wear, s) - 0.16;
    return clamp(mix(wood, pale_h(uv, wear, s) * 0.25 + 0.52, m), 0.0, 1.0);
}
vec3 paint_c(vec2 uv, float wear, float s) {
    float m = paint_m(uv, wear, s);
    vec3 wood = pale_c(uv, 0.8, s) * 0.72;
    vec3 coat = vec3(0.78) * (0.86 + 0.28 * nz_f(uv, vec2(4.0, 9.0), 5, s + 145.0));
    coat *= 0.93 + 0.14 * nz_v(uv, vec2(8.0, 240.0), s + 147.0);                  // brush streaks
    coat *= 1.0 - 0.18 * smoothstep(0.6, 0.8, nz_f(uv, vec2(9.0, 5.0), 4, s + 149.0));
    return clamp(mix(wood, coat, m), 0.0, 1.0);
}
float paint_r(vec2 uv, float wear, float s) { return mix(0.88, 0.62, paint_m(uv, wear, s)); }
"""

# ---------------------------------------------------------------- coarse woven wool and canvas (neutral)
CLOTH = COMMON + """
// returns x: height of the top thread, y: its tone
vec2 cloth_weave(vec2 uv, float s) {
    const float N = 180.0;
    vec2 w = uv + (vec2(nz_f(uv, vec2(12.0), 3, s + 1.0), nz_f(uv, vec2(12.0), 3, s + 2.0)) - 0.5) * 0.012;
    vec2 p = w * N; vec2 i = mod(floor(p), N); vec2 f = fract(p) - 0.5;
    float over = mod(i.x + i.y, 2.0);
    float wx = 0.36 + 0.24 * nz_v(vec2(w.y, w.x), vec2(N, 9.0), s + 3.0);   // slubs
    float wy = 0.36 + 0.24 * nz_v(w, vec2(N, 9.0), s + 4.0);
    float a = sqrt(max(0.0, 1.0 - pow(f.x / wy, 2.0))) * (over > 0.5 ? 1.0 : 0.55);   // warp
    float b = sqrt(max(0.0, 1.0 - pow(f.y / wx, 2.0))) * (over > 0.5 ? 0.55 : 1.0);   // weft
    float tone = a > b ? nz_h(vec2(i.x, 0.0), s + 5.0) : nz_h(vec2(0.0, i.y), s + 6.0);
    return vec2(max(a, b), tone);
}
float cloth_h(vec2 uv, float wear, float s) {
    float h = cloth_weave(uv, s).x * 0.55 + (nz_f(uv, vec2(6.0), 4, s + 11.0) - 0.5) * 0.4 + 0.25;
    h += (nz_f(uv, vec2(420.0), 2, s + 13.0) - 0.5) * 0.18 * wear;              // fuzz
    return clamp(h, 0.0, 1.0);
}
vec3 cloth_c(vec2 uv, float wear, float s) {
    vec2 t = cloth_weave(uv, s);
    float v = 0.74 * (0.74 + 0.30 * t.x) * (0.88 + 0.24 * t.y);
    v *= 0.88 + 0.24 * nz_f(uv, vec2(4.0), 5, s + 15.0);
    v *= 1.0 - 0.14 * wear * smoothstep(0.55, 0.75, nz_f(uv, vec2(7.0), 4, s + 17.0));
    v += (nz_f(uv, vec2(500.0), 2, s + 19.0) - 0.5) * 0.12;
    return clamp(vec3(v) * vec3(1.0, 0.99, 0.965), 0.0, 1.0);
}
float cloth_r(vec2 uv, float wear, float s) { return 0.93; }
"""

# ---------------------------------------------------------------- wrought iron (hoops, straps, pots); B of ORM = metal
IRON = COMMON + """
float iron_rust(vec2 uv, float wear, float s) {   // only in the bottom of the hammer hollows
    vec3 c = nz_cell(uv + nz_w(uv, 70.0, s), vec2(46.0), s + 5.0);
    float d = c.x + (nz_f(uv, vec2(190.0), 3, s + 3.0) - 0.5) * 0.35;
    float some = smoothstep(0.56 - 0.2 * wear, 0.68 - 0.2 * wear, nz_f(uv, vec2(5.0), 5, s + 21.0));
    return (1.0 - smoothstep(0.16, 0.36, d)) * some;
}
float iron_m(vec2 uv, float wear, float s) { return 1.0 - iron_rust(uv, wear, s); }
float iron_h(vec2 uv, float wear, float s) {   // shallow hammer blows, then pitting
    vec3 c = nz_cell(uv + nz_w(uv, 70.0, s), vec2(46.0), s + 5.0);
    float h = 0.45 + min(c.x, 0.8) * 0.45 + (nz_f(uv, vec2(7.0), 4, s + 7.0) - 0.5) * 0.25;
    h += (nz_f(uv, vec2(220.0), 3, s + 9.0) - 0.5) * (0.07 + 0.22 * iron_rust(uv, wear, s));
    return clamp(h, 0.0, 1.0);
}
vec3 iron_c(vec2 uv, float wear, float s) {
    vec3 c = vec3(0.205, 0.200, 0.198) * (0.75 + 0.5 * nz_f(uv, vec2(9.0), 5, s + 11.0));
    c = mix(c, vec3(0.34, 0.33, 0.32), smoothstep(0.55, 0.85, nz_cell(uv + nz_w(uv, 70.0, s), vec2(46.0), s + 5.0).x) * wear * 0.6);
    vec3 rust = mix(vec3(0.24, 0.115, 0.06), vec3(0.46, 0.25, 0.11), nz_f(uv, vec2(60.0), 4, s + 13.0));
    return clamp(mix(c, rust, iron_rust(uv, wear, s)), 0.0, 1.0);
}
float iron_r(vec2 uv, float wear, float s) {
    return mix(0.46 + 0.2 * (nz_f(uv, vec2(17.0), 4, s + 15.0) - 0.5), 0.9, iron_rust(uv, wear, s));
}
"""

# ---------------------------------------------------------------- thrown terracotta (jugs, cups, jars)
CLAY = COMMON + """
float clay_rings(vec2 uv, float s) {   // grooves of the potter's fingers on the wheel
    float y = uv.y + (nz_f(uv, vec2(3.0, 5.0), 3, s + 1.0) - 0.5) * 0.012;
    return nz_v(vec2(uv.x, y), vec2(2.0, 120.0), s + 3.0) * 0.6 + nz_v(vec2(uv.x, y), vec2(3.0, 47.0), s + 4.0) * 0.4;
}
float clay_h(vec2 uv, float wear, float s) {
    float h = 0.35 + clay_rings(uv, s) * 0.34 + (nz_f(uv, vec2(5.0), 4, s + 7.0) - 0.5) * 0.3;
    h += (nz_f(uv, vec2(180.0), 3, s + 9.0) - 0.5) * 0.10;
    vec3 p = nz_cell(uv + nz_w(uv, 190.0, s), vec2(55.0), s + 11.0);
    return clamp(h - step(0.93, p.z) * (1.0 - smoothstep(0.05, 0.4, p.x)) * 0.14, 0.0, 1.0);
}
vec3 clay_c(vec2 uv, float wear, float s) {
    vec3 c = mix(vec3(0.60, 0.325, 0.195), vec3(0.72, 0.445, 0.285), nz_f(uv, vec2(3.0), 5, s + 21.0));
    c = mix(c, vec3(0.45, 0.235, 0.15), smoothstep(0.58, 0.78, nz_f(uv, vec2(4.0), 5, s + 23.0)) * 0.6);   // firing clouds
    c *= 0.90 + 0.20 * clay_rings(uv, s);
    c *= 0.90 + 0.20 * nz_f(uv, vec2(130.0), 3, s + 25.0);
    c = mix(c, vec3(0.80, 0.70, 0.58), smoothstep(0.66, 0.82, nz_f(uv, vec2(9.0), 5, s + 27.0)) * wear * 0.45);  // salt bloom
    return clamp(c, 0.0, 1.0);
}
float clay_r(vec2 uv, float wear, float s) { return clamp(0.82 + (nz_f(uv, vec2(9.0), 4, s + 31.0) - 0.5) * 0.2, 0.0, 1.0); }
"""

# ---------------------------------------------------------------- twisted hemp rope: U along the rope, V once around
ROPE = COMMON + """
// x: height, y: strand id, z: fibre
vec3 rope_l(vec2 uv, float s) {
    vec2 w = uv + (nz_v(uv, vec2(9.0, 3.0), s + 1.0) - 0.5) * vec2(0.0, 0.025);
    float t = w.y * 3.0 + w.x * 2.0;
    float id = mod(floor(t), 3.0), q = fract(t) * 2.0 - 1.0;
    float body = sqrt(max(0.0, 1.0 - q * q * q * q));
    float y = fract(fract(t) * 3.0 + w.x * 9.0);                       // yarns, laid against the twist
    float yarn = sqrt(max(0.0, 1.0 - pow(y * 2.0 - 1.0, 2.0)));
    float fib = nz_f(vec2(uv.x * 9.0 - uv.y * 4.0, uv.y * 7.0 + uv.x * 3.0), vec2(9.0, 40.0), 3, s + 5.0);
    return vec3(body * (0.72 + 0.20 * yarn) + (fib - 0.5) * 0.12, id, fib);
}
float rope_h(vec2 uv, float wear, float s) {
    return clamp(rope_l(uv, s).x + (nz_f(uv, vec2(120.0), 2, s + 9.0) - 0.5) * 0.14 * wear, 0.0, 1.0);
}
vec3 rope_c(vec2 uv, float wear, float s) {
    vec3 l = rope_l(uv, s);
    vec3 c = mix(vec3(0.54, 0.42, 0.25), vec3(0.72, 0.60, 0.40), nz_f(uv, vec2(17.0, 23.0), 4, s + 11.0));
    c *= 0.62 + 0.42 * smoothstep(0.0, 0.8, l.x);
    c *= 0.82 + 0.36 * l.z;
    c = mix(c, vec3(0.40, 0.34, 0.25), wear * smoothstep(0.5, 0.75, nz_f(uv, vec2(5.0), 4, s + 13.0)) * 0.7);  // tar and hands
    return clamp(c, 0.0, 1.0);
}
float rope_r(vec2 uv, float wear, float s) { return 0.90; }
"""

# ---------------------------------------------------------------- wicker: upright stakes, weavers over and under
WICKER = COMMON + """
// x: height, y: rod tone, z: 1 on a stake
vec3 wicker_l(vec2 uv, float s) {
    const float ST = 14.0, RW = 56.0;
    vec2 w = uv + vec2(nz_v(uv, vec2(7.0, 11.0), s + 1.0) - 0.5, nz_v(uv, vec2(13.0, 7.0), s + 2.0) - 0.5) * vec2(0.008, 0.007);
    float row = mod(floor(w.y * RW), RW), fy = fract(w.y * RW) * 2.0 - 1.0;
    float over = cos(3.14159265 * (w.x * ST + row));                   // +1 in front of a stake, -1 behind
    fy /= 0.82 + 0.36 * nz_h(vec2(row, 4.0), s + 6.0);                        // rods of uneven thickness
    float round_y = sqrt(max(0.0, 1.0 - fy * fy * 0.92));
    float weave = (0.30 + 0.34 * over + 0.30 * round_y) * step(0.02, round_y);
    float fx = fract(w.x * ST) * 2.0 - 1.0;                             // stake centred between the integers
    float stake = abs(fx) < 0.30 ? 0.24 + 0.40 * sqrt(max(0.0, 1.0 - pow(fx / 0.30, 2.0))) : 0.0;
    float sx = mod(floor(w.x * ST), ST);
    if (stake > weave) return vec3(stake, nz_h(vec2(sx, 1.0), s + 7.0), 1.0);
    return vec3(weave, nz_h(vec2(row, 2.0), s + 8.0), 0.0);
}
float wicker_h(vec2 uv, float wear, float s) {
    vec3 l = wicker_l(uv, s);
    return clamp(l.x + (nz_f(uv, vec2(40.0, 300.0), 3, s + 9.0) - 0.5) * 0.08, 0.0, 1.0);
}
vec3 wicker_c(vec2 uv, float wear, float s) {
    vec3 l = wicker_l(uv, s);
    vec3 c = mix(vec3(0.56, 0.40, 0.21), vec3(0.74, 0.58, 0.35), l.y);
    c *= 0.55 + 0.50 * smoothstep(0.0, 0.85, l.x);
    vec2 g = l.z > 0.5 ? vec2(400.0, 30.0) : vec2(30.0, 400.0);
    c *= 0.86 + 0.28 * nz_f(uv, g, 3, s + 11.0);
    c = mix(c, vec3(0.47, 0.42, 0.34), wear * smoothstep(0.5, 0.75, nz_f(uv, vec2(4.0), 5, s + 13.0)) * 0.6);   // weathered grey
    return clamp(c, 0.0, 1.0);
}
float wicker_r(vec2 uv, float wear, float s) { return clamp(0.62 + 0.3 * wear * nz_f(uv, vec2(5.0), 4, s + 15.0), 0.0, 1.0); }
"""

# ---------------------------------------------------------------- bark: U along the log, V once around
BARK = COMMON + """
// x: distance from a furrow, y: plate id
vec2 bark_l(vec2 uv, float s) {
    vec2 w = uv + (vec2(nz_f(uv, vec2(5.0, 9.0), 4, s + 1.0), nz_f(uv, vec2(5.0, 9.0), 4, s + 2.0)) - 0.5) * vec2(0.14, 0.07);
    w += (nz_f(uv, vec2(31.0), 3, s + 3.0) - 0.5) * 0.015;
    vec3 c = nz_cell(w, vec2(2.0, 14.0), s + 5.0);
    return vec2(c.y - c.x, c.z);
}
float bark_h(vec2 uv, float wear, float s) {
    vec2 l = bark_l(uv, s);
    float h = 0.18 + 0.50 * smoothstep(0.02, 0.38, l.x) + (l.y - 0.5) * 0.16;
    h += (nz_f(uv, vec2(23.0, 61.0), 4, s + 7.0) - 0.5) * 0.36 + (nz_f(uv, vec2(5.0, 90.0), 4, s + 12.0) - 0.5) * 0.45;
    return clamp(h, 0.0, 1.0);
}
vec3 bark_c(vec2 uv, float wear, float s) {
    vec2 l = bark_l(uv, s);
    vec3 c = mix(vec3(0.34, 0.27, 0.21), vec3(0.52, 0.45, 0.36), nz_f(uv, vec2(9.0, 23.0), 4, s + 11.0));
    c = mix(vec3(0.27, 0.205, 0.15), c, smoothstep(0.0, 0.45, l.x));
    c *= 0.72 + 0.56 * nz_f(uv, vec2(5.0, 90.0), 4, s + 12.0);                  // fibres along the log
    c *= 0.82 + 0.36 * nz_f(uv, vec2(60.0, 150.0), 3, s + 13.0);
    c = mix(c, vec3(0.62, 0.61, 0.54), wear * smoothstep(0.58, 0.72, nz_f(uv, vec2(7.0, 9.0), 5, s + 17.0)) * smoothstep(0.2, 0.4, l.x));  // lichen
    return clamp(c, 0.0, 1.0);
}
float bark_r(vec2 uv, float wear, float s) { return 0.92; }
"""

# ---------------------------------------------------------------- one sawn log end (not tiling): put it on the end cap
LOGEND = COMMON + """
// x: distance from the pith (1 = outer bark), y: angle 0..1
vec2 logend_p(vec2 uv, float s) {
    vec2 d = (uv - 0.5) * 2.0;
    float a = atan(d.y, d.x) / 6.2831853 + 0.5;
    float wob = 1.0 + (nz_v(vec2(a, 0.0), vec2(5.0, 1.0), s + 1.0) - 0.5) * 0.10;
    vec2 pith = vec2(nz_h(vec2(1.0), s), nz_h(vec2(2.0), s)) * 0.14 - 0.07;
    float rim = length(d) / (0.97 * wob);
    float r = mix(length(d - pith), length(d), smoothstep(0.1, 0.85, rim));
    return vec2(r / (0.97 * wob), a);
}
float logend_check(vec2 p, float s) {   // drying cracks from the pith outwards
    float m = 0.0;
    for (int i = 0; i < 5; i++) {
        float fi = float(i);
        float a = nz_h(vec2(fi, 3.0), s);
        float len = 0.30 + 0.60 * nz_h(vec2(fi, 4.0), s);
        float da = abs(fract(p.y - a + (nz_v(vec2(p.x, fi), vec2(11.0, 8.0), s + 2.0) - 0.5) * 0.035 + 0.5) - 0.5);
        float wid = (0.002 + 0.006 * nz_h(vec2(fi, 5.0), s)) * max(0.0, 1.0 - p.x / len);
        m = max(m, (1.0 - smoothstep(wid * 0.4, wid, da * p.x)) * step(0.001, wid));
    }
    return m * (1.0 - smoothstep(0.80, 0.86, p.x));
}
float logend_h(vec2 uv, float wear, float s) {
    vec2 p = logend_p(uv, s);
    float bark = smoothstep(0.84, 0.87, p.x);
    float ring = smoothstep(0.55, 0.95, fract(p.x * 17.0 + nz_v(vec2(p.y, p.x), vec2(9.0, 5.0), s + 3.0) * 1.6));
    float wood = 0.55 + ring * 0.07 + (nz_f(uv, vec2(60.0), 3, s + 5.0) - 0.5) * 0.12 - logend_check(p, s) * 0.45;
    wood += 0.012 * sin((uv.x + uv.y * 0.35) * 150.0);                     // saw strokes
    float bk = 0.62 + (nz_f(uv, vec2(31.0), 4, s + 7.0) - 0.5) * 0.7;
    return clamp(mix(wood, bk, bark), 0.0, 1.0);
}
vec3 logend_c(vec2 uv, float wear, float s) {
    vec2 p = logend_p(uv, s);
    float bark = smoothstep(0.84, 0.87, p.x);
    float ring = smoothstep(0.55, 0.95, fract(p.x * 17.0 + nz_v(vec2(p.y, p.x), vec2(9.0, 5.0), s + 3.0) * 1.6));
    vec3 c = mix(vec3(0.72, 0.58, 0.40), vec3(0.55, 0.40, 0.25), smoothstep(0.55, 0.20, p.x));   // heartwood
    c = mix(c, c * 0.68, ring);
    c *= 0.84 + 0.32 * nz_f(uv, vec2(40.0), 4, s + 9.0);
    c *= 1.0 + 0.02 * sin((uv.x + uv.y * 0.35) * 150.0);
    c = mix(c, vec3(0.50, 0.46, 0.40), wear * smoothstep(0.45, 0.75, nz_f(uv, vec2(4.0), 5, s + 11.0)) * 0.6);
    c = mix(c, vec3(0.20, 0.13, 0.08), logend_check(p, s));
    vec3 bk = mix(vec3(0.20, 0.14, 0.095), vec3(0.45, 0.37, 0.28), nz_f(uv, vec2(31.0), 4, s + 7.0));
    return clamp(mix(c, bk, bark), 0.0, 1.0);
}
float logend_r(vec2 uv, float wear, float s) { return 0.88; }
"""

# ---------------------------------------------------------------- shared masks: R soot, G edge wear, B water (V runs down)
MASKS = COMMON + """
vec3 masks_c(vec2 uv, float wear, float s) {
    vec2 w = uv + (vec2(nz_f(uv, vec2(5.0), 4, s + 1.0), nz_f(uv, vec2(5.0), 4, s + 2.0)) - 0.5) * 0.10;
    float soot = smoothstep(0.30, 0.78, nz_f(w, vec2(3.0), 6, s + 3.0));
    soot *= 0.72 + 0.28 * nz_f(w + vec2(0.0, uv.x * 0.0), vec2(17.0, 7.0), 4, s + 5.0);
    soot = clamp(soot + (nz_f(uv, vec2(220.0), 2, s + 7.0) - 0.5) * 0.16, 0.0, 1.0);
    float edge = nz_f(w, vec2(11.0), 6, s + 11.0) * 0.7 + nz_f(uv, vec2(60.0), 3, s + 13.0) * 0.3;
    edge = smoothstep(0.62 - 0.22 * wear, 0.70, edge);
    float x = uv.x + (nz_f(uv, vec2(3.0, 13.0), 4, s + 15.0) - 0.5) * 0.035;
    float run = smoothstep(0.54, 0.78, nz_f(vec2(x, uv.y), vec2(23.0, 2.0), 4, s + 17.0));
    run *= smoothstep(0.25, 0.60, nz_f(uv, vec2(5.0, 3.0), 3, s + 19.0));
    float pool = smoothstep(0.55, 0.66, nz_f(w, vec2(4.0), 5, s + 21.0));
    return vec3(soot, edge, clamp(max(run, pool * 0.85), 0.0, 1.0));
}
float masks_h(vec2 uv, float wear, float s) { return 0.5; }
float masks_r(vec2 uv, float wear, float s) { return 0.9; }
"""

# name: (glsl, function prefix, relief in metres, wear, seed, tile in metres, export pixels, ORM blue)
SPECS = {
    "porto_floor_wood": (WOOD, "wood", 0.007, 0.6, 3.0, 2.0, 4096, None),
    "porto_lime_plaster": (PLASTER, "plaster", 0.018, 0.4, 5.0, 2.0, 4096, None),
    "porto_stone_wall": (STONE, "stone", 0.045, 0.5, 2.0, 3.0, 4096, None),
    "porto_pale_wood": (PALE, "pale", 0.005, 0.5, 9.0, 2.0, 4096, None),
    "porto_dressed_stone": (CHISEL, "chisel", 0.014, 0.4, 4.0, 2.0, 4096, None),
    "porto_dark_oak": (OAK, "oak", 0.010, 0.5, 6.0, 2.0, 4096, None),
    "porto_flaking_paint": (PAINT, "paint", 0.003, 0.5, 8.0, 1.0, 2048, "paint"),
    "porto_coarse_cloth": (CLOTH, "cloth", 0.0025, 0.5, 2.0, 0.5, 2048, None),
    "porto_wrought_iron": (IRON, "iron", 0.006, 0.2, 7.0, 1.0, 2048, "iron"),
    "porto_terracotta": (CLAY, "clay", 0.003, 0.4, 3.0, 0.5, 2048, None),
    "porto_rope": (ROPE, "rope", 0.006, 0.4, 2.0, 0.1, 1024, None),
    "porto_wicker": (WICKER, "wicker", 0.008, 0.4, 4.0, 0.6, 1024, None),
    "porto_bark": (BARK, "bark", 0.009, 0.5, 6.0, 0.32, 1024, None),
    "porto_log_end": (LOGEND, "logend", 0.004, 0.4, 5.0, 0.12, 1024, None),
    "porto_masks": (MASKS, "masks", 0.001, 0.5, 3.0, 2.0, 1024, None),
}


# Masks have no relief: for them a flat normal map is right.
FLAT_ALLOWED = {"porto_masks"}


def graph(name):
    glsl, pre, depth, wear, seed, tile, size, mask = SPECS[name]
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
            {"type": "f", "f": "%s_m(fract($uv), $wear, $variant)" % mask if mask else "0.0"},
        ],
    }
    # slope of a normalised height -> Material Maker strength: relief over tile, times its own scale
    strength = depth / tile * 28.0
    mat = g.material(sh, sh, normal_strength=strength, size=12)
    for c in g.connections:  # albedo, roughness and height come from different ports of the shader
        if c["from"] == sh:
            if c["to"] == mat:
                c["from_port"] = 0 if c["to_port"] == 0 else 1
            else:
                c["from_port"] = 1
    g.link(sh, mat, 2, 2)
    if mask:
        g.link(sh, mat, 3, 1)
        next(n for n in g.nodes if n["name"] == mat)["parameters"]["metallic"] = 1.0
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
    ap.add_argument("--size", type=int, help="override the size of every surface")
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
        tile, size, mask = SPECS[name][5], a.size or SPECS[name][6], SPECS[name][7]
        for node in g.nodes:
            if node["type"] in ("material", "normal_map2"):
                node["parameters"]["size"] = size.bit_length() - 1
        ptex = os.path.join(work, name + ".ptex")
        g.save(ptex)
        cmd = [a.godot, "--rendering-driver", "vulkan", "--path", a.mm, "--export-material",
               "-t", "Godot/Godot 4 Standard", "-o", work, "--size", str(size), ptex]
        if shutil.which("xvfb-run"):
            cmd = ["xvfb-run", "-a"] + cmd
        base = os.path.join(work, name)
        for attempt in range(3):   # the export now and then writes a flat normal map
            log = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=1500)
            if not os.path.exists(base + "_normal.png") or os.path.getmtime(base + "_normal.png") < t:
                raise SystemExit(name + " failed:\n" + (log.stdout + log.stderr)[-3000:])
            flat = np.asarray(Image.open(base + "_normal.png").convert("RGB").resize((512, 512), 0), np.float32).std((0, 1))
            if name in FLAT_ALLOWED or flat[:2].max() > 2.0:
                break
        else:
            raise SystemExit(name + ": flat normal map after 3 exports")
        hm = Image.open(base + "_heightmap.png")
        h = np.asarray(hm, np.float32)
        h = (h[..., 0] if h.ndim == 3 else h) / (65535.0 if hm.mode.startswith("I") else 255.0)
        h = 1.0 - h  # Material Maker exports depth (white = deepest); the game wants height
        Image.fromarray((h * 255 + 0.5).astype(np.uint8)).save(base + "_heightmap.png")
        ao = occlusion(h, depth, tile)
        _, rough, blue = Image.open(base + "_orm.png").convert("RGB").split()
        Image.merge("RGB", (Image.fromarray((ao * 255).astype(np.uint8)), rough,
                            blue if mask else Image.new("L", rough.size, 0))).save(base + "_orm.png")
        print(name, "%.0f s" % (time.time() - t), "height mode", hm.mode, flush=True)


if __name__ == "__main__":
    main()
