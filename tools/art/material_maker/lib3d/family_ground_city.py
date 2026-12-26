"""Grounds of Scrivenhold: the setts of the main avenue, the blue mosaic of flags, the terrace turf.

Each ground is one custom shader node in the Material Maker graph (see family_roof.surface). Stones
are measured in metres; every stone has its own size, skew, tilt, height, chips and colour.
"""
import random

from common import Material
from family_land_scriven import STONE, tone
from family_roof import STABLE, surface

# Avenue: slate setts of uneven size laid by hand in wavy courses, deep joints with grit and moss.
SETTS = STONE + """
    const float ROWS = 28.0, TILE = 4.0;
    vec2 w = vec2(rf_f(uv, vec2(3.0), 1.0), rf_f(uv, vec2(3.0), 2.0)) - 0.5;
    vec2 w2 = vec2(rf_n(uv, vec2(17.0), 3.0), rf_n(uv, vec2(17.0), 4.0)) - 0.5;
    float y = uv.y * ROWS + w.y * 2.0 + w2.y * 0.26 + 0.22 * sin(6.28318 * uv.x);
    vec3 r = rf_cell(y, 0.0, ROWS, 0.36, 5.0);
    float n = 19.0 + floor(rf_h(vec2(r.x, 1.0), 6.0) * 7.0);
    vec3 c = rf_cell(uv.x * n + rf_h(vec2(r.x, 2.0), 7.0) + w.x * 1.6 + w2.x * 0.22, r.x, n, 0.56, 8.0);
    vec2 size = vec2(c.z * TILE / n, r.z * TILE / ROWS);
    vec2 p = vec2(c.y - 0.5, r.y - 0.5) * size;           // metres from the middle of the stone
    vec2 id = vec2(c.x + 40.0 * r.x, 1.0);
    if (size.x > 0.225 && rf_h(id, 9.0) < 0.6) {         // a long bed is filled with two stones
        float cut = (rf_h(id, 10.0) - 0.5) * 0.4 * size.x + p.y * 0.12;
        float side = step(cut, p.x);
        float lo = mix(-0.5 * size.x, cut, side), hi = mix(cut, 0.5 * size.x, side);
        p.x -= 0.5 * (lo + hi); size.x = hi - lo; id.y = 2.0 + side;
    }
    float rid = rf_h(id, 11.0), r2 = rf_h(id, 12.0), r3 = rf_h(id, 13.0), r4 = rf_h(id, 14.0);
    vec2 b = size * 0.5 - vec2(0.0035 + 0.0045 * r2, 0.0035 + 0.0050 * r3);
    float turn = (r4 - 0.5) * 0.16;
    vec2 q = vec2(p.x + turn * p.y, p.y - turn * p.x * 0.45);
    b.y -= (rf_h(id, 15.0) - 0.4) * 0.09 * q.x;           // no side is parallel to the other
    b.x -= (rf_h(id, 16.0) - 0.5) * 0.16 * q.y;
    float rad = min(0.018 + 0.026 * rf_h(id, 17.0), min(b.x, b.y) * 0.9);
    float d = BOX(q, b, rad) + chip * 0.013 + (mid - 0.5) * 0.008;
    vec2 corner = vec2(r2 > 0.5 ? 1.0 : -1.0, r3 > 0.5 ? 1.0 : -1.0);
    float broken = (b.x + b.y - dot(q, corner)) * 0.707 - (0.010 + 0.040 * r4) + chip * 0.022;
    float hit = step(0.66, rf_h(id, 18.0));
    d = mix(d, min(d, broken), hit);
    float in_ = clamp(d / 0.030, 0.0, 1.0);
    float body = sqrt(1.0 - (1.0 - in_) * (1.0 - in_));   // rounded shoulder
    float crown = clamp(d / 0.060, 0.0, 1.0);
    float joint = 1.0 - smoothstep(0.0, 0.004, d);
    float sunk = smoothstep(0.90, 0.93, rf_h(id, 19.0));
    float other = step(0.93, rf_h(id, 20.0));             // stone replaced at a later time
    vec2 tilt = vec2(r2, r4) - 0.5;
    float pit = smoothstep(0.62, 0.74, rf_f(uv + rid, vec2(70.0), 21.0));
    float cleft_n = rf_f(uv + rid * 0.7, vec2(9.0, 13.0), 22.0) + (mid - 0.5) * 0.10;
    float cleft = smoothstep(0.500, 0.515, cleft_n) * step(0.35, r3);
    float lip = LINE(cleft_n - 0.008, 0.013) * step(0.35, r3);
    float crack = LINE(rf_f(uv + r4, vec2(6.0), 23.0), 0.010) * step(0.86, rf_h(id, 24.0));
    h = 0.24 + 0.36 * body + 0.07 * crown + (rid - 0.5) * 0.17 + dot(tilt, p) * 1.5 + (broad - 0.5) * 0.14
        + cleft * 0.030 + (mid - 0.5) * 0.05 + (fine - 0.5) * 0.030 - pit * 0.025 - crack * 0.09 - sunk * 0.19 + other * 0.05;

    float hue = rf_h(id, 25.0);
    col = rf_pick(hue, rf_hex(0x4B5B82), rf_hex(0x5C6C94), rf_hex(0x6A7390), rf_hex(0x7D8498));
    if (r4 > 0.90) col = rf_hex(0x646688);
    if (r2 > 0.93) col = rf_hex(0x43568A);
    if (other > 0.5) col = mix(rf_hex(0x86888E), rf_hex(0x7E889E), r3);
    col *= 0.86 + 0.28 * rid;
    col *= 0.80 + 0.40 * stroke;
    col *= 0.86 + 0.28 * broad;
    col = mix(col, rf_hex(0xA7B1CB), crown * 0.17 * smoothstep(0.35, 0.65, mid));            // tops polished by feet
    float rim = smoothstep(0.003, 0.009, d) * (1.0 - smoothstep(0.009, 0.022, d));
    col = mix(col, rf_hex(0xB3BCD2), rim * 0.40 * smoothstep(0.32, 0.6, mid));
    col = mix(col, col * vec3(0.55, 0.58, 0.70), max(lip * 0.55, crack * 0.9));
    col *= 1.0 - pit * 0.16;
    col *= 1.0 - sunk * 0.22;
    // the joint: packed grit, blue-black, with a few pale grains, and moss only in some stretches
    float grit = rf_n(uv, vec2(230.0), 26.0), pebble = smoothstep(0.80, 0.92, rf_n(uv, vec2(120.0), 27.0));
    vec3 jc = mix(rf_hex(0x1D2333), rf_hex(0x3B4154), grit);
    jc = mix(jc, rf_hex(0x7A7D88), pebble * 0.75);
    float jh = 0.07 + 0.07 * grit + pebble * 0.09 + sunk * 0.02;
    float moss_n = rf_f(uv, vec2(6.0), 28.0) + (mid - 0.5) * 0.35;
    float moss = smoothstep(0.62, 0.72, moss_n) * (1.0 - smoothstep(0.001, 0.012, d - (fine - 0.5) * 0.014));
    float hair = rf_f(uv, vec2(110.0), 29.0);
    col = mix(col, jc, joint); h = mix(h, jh, joint);
    col = mix(col, mix(rf_hex(0x2C3B2A), rf_hex(0x6C7F4C), hair * 1.3 - 0.15), moss * 0.85);
    h = mix(h, max(h, 0.20 + 0.20 * hair), moss);
    rough = 0.80 - 0.26 * crown * smoothstep(0.3, 0.7, broad + rid * 0.3) + 0.12 * fine + joint * 0.14 + moss * 0.2;
"""


def diamond_partition(n, sizes, seed):
    """Tiles the plane turned by 45 degrees: the square tile is the lattice (2n, 0), (n, n) in cells."""
    rng = random.Random(seed)

    def key(x, y):
        k = y // n
        return (x - k * n) % (2 * n), y - k * n

    taken, rects = set(), []
    for y in range(n):
        for x in range(2 * n):
            if (x, y) in taken:
                continue
            for w, h in rng.sample(sizes, len(sizes)) + [(1, 1)]:
                cells = {key(x + i, y + j) for i in range(w) for j in range(h)}
                if len(cells) == w * h and not cells & taken:
                    taken |= cells
                    rects.append((x, y, w, h))
                    break
    return rects


DIAMONDS = diamond_partition(10, [(2, 2), (2, 2), (2, 2), (2, 1), (1, 2), (1, 1), (3, 2)], 5)

# Mosaic: blue, slate and dull red diamonds of cut stone, worn, cracked and unevenly settled.
FLAGS = STONE + """
    const float N = 10.0, CELL = 0.35355;                 // the tile is 5 m, a cell 35 cm
    vec2 wv = uv + (vec2(rf_n(uv, vec2(5.0), 1.0), rf_n(uv, vec2(5.0), 2.0)) - 0.5) * 0.010;
    vec2 q = vec2(wv.x + wv.y, wv.x - wv.y) * N;
    vec4 slabs[%d] = {%s};
    vec2 lp = vec2(0.0), hs = vec2(0.5); float id = 0.0;
    for (int i = 0; i < %d; i++) {
        vec2 half_s = slabs[i].zw * 0.5, t = q - slabs[i].xy - half_s;
        float k = floor(t.y / N + 0.5);
        t -= vec2(k * N);
        t.x -= floor(t.x / (2.0 * N) + 0.5) * 2.0 * N;
        if (abs(t.x) <= half_s.x && abs(t.y) <= half_s.y) { lp = t; hs = half_s; id = float(i); }
    }
    vec2 p = lp * CELL, b = hs * CELL;
    float area = hs.x * hs.y * 4.0, kind = rf_h(vec2(id, 1.0), 3.0), sub = 0.0;
    bool setts = (area < 2.5 && kind > 0.62) || kind > 0.93;
    if (setts) {                                          // the gap is filled with little setts
        vec2 n = floor(hs * 2.0 * 2.6 + 0.5);
        vec2 g = (p / b * 0.5 + 0.5) * n;
        g += (vec2(rf_n(uv, vec2(24.0), 4.0), rf_n(uv, vec2(24.0), 5.0)) - 0.5) * 0.45;
        vec2 gi = clamp(floor(g), vec2(0.0), n - 1.0);
        sub = 1.0 + gi.x + gi.y * 9.0;
        p = (g - gi - 0.5) * 2.0 * b / n;
        b = b / n;
    } else if (kind < 0.34 && area > 1.5) {               // broken across, each piece settles on its own
        float ca = (rf_h(vec2(id, 2.0), 6.0) - 0.5) * 1.5 + (hs.y > hs.x ? 1.5708 : 0.0);
        float cl = dot(p, vec2(cos(ca), sin(ca))) + (rf_f(uv, vec2(11.0), 7.0) - 0.5) * 0.16 + (rf_h(vec2(id, 3.0), 8.0) - 0.5) * 0.2;
        sub = 1.0 + step(0.0, cl);
        kind = -abs(cl);                                  // kept: distance from the break
    }
    vec2 pid = vec2(id, sub);
    float rid = rf_h(pid, 9.0), r2 = rf_h(pid, 10.0), r3 = rf_h(pid, 11.0);
    float turn = (rf_h(pid, 12.0) - 0.5) * (setts ? 0.22 : 0.035);
    if (kind >= 0.0) p = vec2(p.x + turn * p.y, p.y - turn * p.x);
    b -= setts ? 0.006 : 0.007 + 0.005 * rf_h(vec2(id, 4.0), 13.0);
    float d = BOX(p, b, (setts ? 0.028 : 0.030)) + chip * (setts ? 0.012 : 0.016) + (mid - 0.5) * 0.010;
    vec2 corner = vec2(rf_h(vec2(id, 5.0), 14.0) > 0.5 ? 1.0 : -1.0, rf_h(vec2(id, 6.0), 15.0) > 0.5 ? 1.0 : -1.0);
    float bite = (b.x + b.y - dot(p, corner)) * 0.707 - 0.015 - 0.11 * rf_h(vec2(id, 7.0), 16.0) + chip * 0.05;
    if (!setts && rf_h(vec2(id, 8.0), 17.0) > 0.58) d = min(d, bite);
    if (kind < 0.0) d = min(d, -kind - 0.004 + chip * 0.006);
    float joint = 1.0 - smoothstep(0.0, 0.005, d);
    float in_ = clamp(d / (setts ? 0.026 : 0.034), 0.0, 1.0);
    float bevel = sqrt(1.0 - (1.0 - in_) * (1.0 - in_));
    float sunk = setts ? 0.0 : smoothstep(0.83, 0.86, r3);
    float layer_n = rf_f(uv + vec2(rf_h(vec2(id, 9.0), 18.0), rid), vec2(5.0), 19.0) + (mid - 0.5) * 0.14;
    float layer = setts ? 0.0 : smoothstep(0.500, 0.520, layer_n);
    float lip = setts ? 0.0 : LINE(layer_n - 0.009, 0.013) * smoothstep(0.25, 0.5, rf_n(uv, vec2(9.0), 20.0));
    float wear = clamp(d / 0.16, 0.0, 1.0);
    float crack = setts ? 0.0 : LINE(rf_f(uv + rid * 0.37, vec2(4.0), 21.0), 0.007) * step(0.55, r2) * smoothstep(0.45, 0.6, rf_n(uv, vec2(6.0), 22.0));
    float pit = smoothstep(0.64, 0.76, rf_f(uv, vec2(60.0), 23.0));
    vec2 tilt = vec2(r2, r3) - 0.5;
    h = 0.28 + 0.36 * bevel - 0.05 * wear * r2 + (rid - 0.5) * 0.18 + dot(tilt, p) * 0.60 + (broad - 0.5) * 0.10 + layer * 0.055
        + (mid - 0.5) * 0.07 + (fine - 0.5) * 0.03 - pit * 0.02 - crack * 0.10 - lip * 0.03 - sunk * 0.20;

    float hue = rf_h(vec2(id, 30.0), 31.0);              // spreads the colours evenly
    vec3 slate = mix(rf_hex(0x656E8A), rf_hex(0x7F889E), clamp(0.15 + rid * 0.7 + (broad - 0.5) * 0.7, 0.0, 1.0));
    vec3 blue = mix(rf_hex(0x3D5B96), rf_hex(0x5A76A3), clamp(0.1 + rid * 0.75 + (broad - 0.5) * 0.7, 0.0, 1.0));
    vec3 deep = mix(rf_hex(0x324981), rf_hex(0x3F5A99), rid);
    vec3 red = mix(rf_hex(0x6C464C), rf_hex(0x83585A), rid);
    if (!setts && area > 2.5) red = mix(red, slate, 0.35);
    vec3 warm = rf_hex(0x8C8A90);
    if (setts) { float s = rf_h(pid, 24.0); col = s < 0.34 ? blue : (s < 0.86 ? slate : warm); if (hue > 0.88) col = mix(red, slate, step(0.7, s)); }
    else col = hue < 0.38 ? blue : (hue < 0.47 ? deep : ((area < 2.5 && kind > 0.36) || (kind > 0.36 && kind < 0.43) ? red : (hue > 0.86 ? mix(slate, warm, 0.35) : slate)));
    col *= 0.92 + 0.15 * rf_h(vec2(id, 10.0 + sub), 25.0);
    col *= 0.76 + 0.32 * stroke + 0.18 * broad;
    col *= 0.93 + 0.13 * layer;
    // the trodden middle turns pale and dusty, the edge keeps colour; lit chipped rim
    col = mix(col, dot(col, vec3(0.33)) * vec3(1.02, 1.10, 1.30) + 0.02, 0.32 * wear * smoothstep(0.38, 0.62, broad + (mid - 0.5) * 0.4));
    float rim = smoothstep(0.004, 0.011, d) * (1.0 - smoothstep(0.011, 0.028, d));
    col = mix(col, rf_hex(0xB9C1D4), rim * 0.42 * smoothstep(0.30, 0.6, mid));
    col = mix(col, col * vec3(0.52, 0.55, 0.66), max(lip * 0.7, crack * 0.95));
    col *= (1.0 - pit * 0.14) * (1.0 - sunk * 0.13);
    float grit = rf_n(uv, vec2(250.0), 26.0), pebble = smoothstep(0.82, 0.93, rf_n(uv, vec2(130.0), 27.0));
    vec3 jc = mix(mix(rf_hex(0x20263A), rf_hex(0x414556), grit), rf_hex(0x85858C), pebble * 0.7);
    float moss_n = rf_f(uv, vec2(5.0), 28.0) + (mid - 0.5) * 0.35, hair = rf_f(uv, vec2(120.0), 29.0);
    float moss = smoothstep(0.61, 0.70, moss_n) * (1.0 - smoothstep(0.002, 0.016, d - (fine - 0.5) * 0.02));
    col = mix(col, jc, joint);
    h = mix(h, 0.09 + 0.06 * grit + 0.08 * pebble, joint);
    col = mix(col, mix(rf_hex(0x2C3B2A), rf_hex(0x6C7F4C), hair * 1.3 - 0.15), moss * 0.85);
    h = mix(h, max(h, 0.20 + 0.20 * hair), moss);
    rough = 0.80 - 0.24 * wear * smoothstep(0.3, 0.7, broad) + 0.10 * fine + joint * 0.14 + moss * 0.2;
""" % (len(DIAMONDS), ", ".join("vec4(%d.0, %d.0, %d.0, %d.0)" % r for r in DIAMONDS), len(DIAMONDS))

BLADES = STABLE + """
// How trodden the turf is at a point (0 whole, 1 bare): long soft shapes, never one round spot.
float ct_thin(vec2 uv) {
    float n = rf_f(uv + (vec2(rf_n(uv, vec2(18.0), 90.0), rf_n(uv, vec2(18.0), 91.0)) - 0.5) * 0.08, vec2(5.0, 7.0), 2.0);
    return 0.76 * smoothstep(0.50, 0.76, n + (rf_n(uv, vec2(26.0), 92.0) - 0.5) * 0.10);
}
// Tufts of short blades, one tuft per cell of an n x n grid. Returns the height of the top blade
// (0 = none); info = (position along it, random of the blade, random of the tuft, side).
float ct_tufts(vec2 uv, float n, int count, float len, float wid, float spread, float s, float hold, out vec4 info) {
    vec2 g = uv * n; float top = 0.0; info = vec4(0.0);
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
        vec2 ci = floor(g) + vec2(float(i), float(j)), w = mod(ci, n);
        float tuft = rf_h(w, s), lean = rf_h(w, s + 1.0) * 6.28318;
        vec2 mid = ci + 0.5 + (vec2(rf_h(w, s + 2.0), rf_h(w, s + 3.0)) - 0.5) * 0.8;
        float thin = ct_thin(mid / n);
        if (rf_h(w, s + 90.0) < thin * hold) continue;    // whole tufts are missing, none is cut
        float full = (0.62 + 0.38 * tuft) * (1.0 - 0.4 * thin);
        for (int k = 0; k < count; k++) {
            float fk = float(k) * 3.0 + s + 4.0;
            float ra = rf_h(w, fk), rb = rf_h(w, fk + 1.0), rc = rf_h(w, fk + 2.0);
            float a = lean + (ra - 0.5) * spread, long_ = len * full * (0.55 + 0.45 * rb);
            vec2 v = g - mid - (vec2(rc, fract(ra * 7.3)) - 0.5) * 0.55, dir = vec2(cos(a), sin(a));
            float t = dot(v, dir) / long_;
            if (t < 0.0 || t > 1.0) continue;
            float side = dot(v, vec2(-dir.y, dir.x)) - (rc - 0.5) * 0.7 * t * t * long_;
            float e = 1.0 - abs(side) / (wid * (1.0 - 0.85 * t * t) * (0.7 + 0.6 * rb));
            if (e <= 0.0) continue;
            float z = (0.35 + 0.65 * sin(0.35 + t * 2.1)) * (0.55 + 0.45 * rc) * (0.7 + 0.3 * tuft) + 0.05 * e;
            if (z > top) { top = z; info = vec4(t, rb, tuft, side > 0.0 ? 1.0 : 0.0); }
        }
    }
    return top;
}
"""

# Terrace: short turf in tufts, clover, trodden spots where the earth shows, some leaves of autumn.
TURF = STONE + """
    float hollow = rf_f(uv, vec2(4.0), 1.0);
    float thin = ct_thin(uv);
    float grain = rf_n(uv, vec2(200.0), 3.0), clod = rf_f(uv, vec2(40.0), 4.0);
    vec3 soil = mix(rf_hex(0x4C5830), rf_hex(0x868C58), clamp(clod * 2.2 - 0.62 + (grain - 0.5) * 0.35, 0.0, 1.0));
    float stone = smoothstep(0.80, 0.88, rf_n(uv, vec2(85.0), 5.0)) * thin;
    soil = mix(soil, rf_hex(0x9A9A90), stone * 0.8);
    col = mix(rf_hex(0x34502C), soil, smoothstep(0.0, 0.5, thin));
    h = 0.12 + 0.16 * hollow + 0.17 * clod + 0.04 * grain + stone * 0.07;
    rough = 0.94;
    float ground = h;
    float lush = rf_f(uv, vec2(3.0), 6.0), yellow = rf_f(uv, vec2(5.0), 7.0);
    vec4 q;
    // undergrowth, then a dense short sward, then the tufts that stand higher
    for (int k = 0; k < 3; k++) {
        float z = k == 0 ? ct_tufts(uv, 60.0, 8, 0.95, 0.085, 5.5, 100.0, 0.72, q)
               : (k == 1 ? ct_tufts(uv, 38.0, 13, 0.95, 0.062, 3.6, 200.0, 1.25, q)
                         : ct_tufts(uv, 21.0, 26, 0.84, 0.042, 4.0, 300.0, 2.4, q));
        if (z <= 0.0) continue;
        if (k == 2 && q.z < 0.40) continue;
        float base = ground + (k == 0 ? 0.02 : (k == 1 ? 0.07 : 0.13)), amp = k == 0 ? 0.16 : (k == 1 ? 0.24 : 0.42);
        float nh = base + amp * z;
        if (nh < h) continue;
        h = nh;
        vec3 dark = mix(rf_hex(0x3C7A3E), rf_hex(0x4A8A42), q.z), lit = mix(rf_hex(0x5FAA56), rf_hex(0x8CBC5E), q.y);
        if (k == 0) { dark *= 0.85; lit = mix(lit, dark, 0.45); }
        vec3 bl = mix(dark, lit, clamp(0.05 + 0.65 * q.x + 0.45 * (z - 0.4), 0.0, 1.0));
        bl = mix(bl, rf_hex(0xA9B45C), 0.40 * smoothstep(0.48, 0.70, yellow + (q.z - 0.5) * 0.25));
        bl = mix(bl, bl * vec3(0.72, 0.98, 0.98), 0.8 * smoothstep(0.48, 0.64, lush));
        if (q.y > 0.93) bl = rf_hex(0xBDB070);            // dry blade
        col = bl * (q.w > 0.5 ? 1.05 : 0.88);
        rough = 0.86;
    }
    // clover carpets: three round leaflets with a pale mark
    const float C = 40.0;
    float cl_n = rf_f(uv + (mid - 0.5) * 0.05, vec2(6.0), 8.0) + (rf_n(uv, vec2(30.0), 9.0) - 0.5) * 0.10;
    float carpet = smoothstep(0.585, 0.64, cl_n) * (1.0 - smoothstep(0.2, 0.6, thin));
    if (carpet > 0.0) {
        vec2 g = uv * C;
        for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) for (int k = 0; k < 2; k++) {
            vec2 ci = floor(g) + vec2(float(i), float(j)), m = mod(ci, C);
            float s = 400.0 + float(k) * 10.0, rr = rf_h(m, s + 2.0);
            if (rr > carpet) continue;
            vec2 v = g - ci - vec2(rf_h(m, s), rf_h(m, s + 1.0));
            float a = rf_h(m, s + 3.0) * 6.28318, sz = 0.24 + 0.12 * rf_h(m, s + 4.0), z0 = rf_h(m, s + 5.0);
            for (int l = 0; l < 3; l++) {
                float t = a + float(l) * 2.0944;
                vec2 u = vec2(dot(v, vec2(cos(t), sin(t))), dot(v, vec2(-sin(t), cos(t)))) / sz;
                float notch = 0.20 * (1.0 - smoothstep(0.0, 0.35, abs(u.y))) * step(1.0, u.x);
                float e = 1.0 - length(vec2(u.x - 0.95, u.y) / vec2(0.92, 0.86)) - notch;
                if (e <= 0.0) continue;
                float nh = ground + 0.28 + 0.16 * z0 + 0.055 * smoothstep(0.0, 0.5, e) - 0.03 * (1.0 - smoothstep(0.0, 0.10, abs(u.y)));
                if (nh < h) continue;
                h = nh; rough = 0.78;
                float mark = 1.0 - smoothstep(0.04, 0.14, abs(length(u - vec2(0.3, 0.0)) - 0.72));
                vec3 lc = mix(rf_hex(0x3C7A41), rf_hex(0x67A859), rf_h(m, s + 6.0));
                col = mix(lc * 0.42, lc, smoothstep(0.0, 0.20, e));
                col = mix(col, rf_hex(0xBADBA2), mark * 0.6);
            }
        }
    }
    // fallen leaves: each with its own shape, curl and stage of decay
    const float L = 11.0;
    vec2 lg = uv * L;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
        vec2 ci = floor(lg) + vec2(float(i), float(j)), m = mod(ci, L);
        float r0 = rf_h(m, 500.0);
        if (r0 > 0.46) continue;
        float r1 = rf_h(m, 501.0), r2 = rf_h(m, 502.0), a = rf_h(m, 503.0) * 6.28318;
        vec2 v = (lg - ci - vec2(rf_h(m, 504.0), rf_h(m, 505.0))) * 5.0 / L;         // metres
        vec2 u = vec2(dot(v, vec2(cos(a), sin(a))), dot(v, vec2(-sin(a), cos(a)))) / (0.042 + 0.022 * r1);
        u.y += (r2 - 0.5) * 0.35 * u.x * u.x;             // bent midrib
        float wide = (0.40 + 0.26 * r2) * pow(max(0.0, 1.0 - u.x * u.x), 0.75) * (1.0 - 0.28 * u.x);
        wide *= 1.0 + 0.12 * sin(u.x * 17.0 + r1 * 6.0);  // toothed edge
        float stalk = step(abs(u.y), 0.05) * step(-1.55, u.x) * step(u.x, -0.8);
        float e = wide - abs(u.y);
        if (e <= 0.0 && stalk < 0.5) continue;
        float rib = max(1.0 - smoothstep(0.02, 0.06, abs(u.y)), 0.6 * (1.0 - smoothstep(0.05, 0.16, abs(fract(u.x * 2.6 - abs(u.y) * 1.8) - 0.5))));
        float nh = ground + 0.40 + 0.12 * abs(u.y) / 0.6 * r1 + 0.08 * u.x * (r2 - 0.5) + 0.03 * rib;
        if (stalk > 0.5 && e <= 0.0) nh -= 0.06;
        if (nh < h - 0.10) continue;                      // some blades cross over the leaf
        h = max(h, nh); rough = 0.80;
        vec3 lc = rf_pick(rf_h(m, 506.0), rf_hex(0x7A4A2C), rf_hex(0xB0672F), rf_hex(0xC9963F), rf_hex(0xA68A4A));
        lc *= 0.84 + 0.35 * mid;
        lc = mix(lc, lc * 0.5, smoothstep(0.60, 0.68, rf_n(uv, vec2(70.0), 10.0)) * 0.6);
        lc = mix(lc, lc * 1.25 + 0.04, rib * 0.55);
        col = mix(lc * 0.55, lc, max(smoothstep(0.0, 0.14, e), stalk * 0.4));
    }
"""

CITY = ("scrivenhold",)
MATERIALS = {
    "city_setts": Material(surface(tone(SETTS, 0.95, 0.975, 1.055)), 4.0, 0.06, "ground", CITY,
        "Selciato del viale: cubetti d'ardesia posati a mano in corsi ondulati, fughe profonde con ghiaino.",
        0.40, ink=False),
    "city_flags": Material(surface(tone(FLAGS, 0.91, 0.935, 1.04)), 5.0, 0.055, "ground", CITY,
        "Mosaico a losanghe blu, ardesia e rosso spento: lastre smussate, crepate e assestate.", 0.40, ink=False),
    "city_turf": Material(surface(tone(TURF, 0.93, 1.07, 1.07), lib=BLADES), 5.0, 0.07, "ground", CITY,
        "Prato basso delle terrazze: ciuffi, trifoglio, tratti calpestati e qualche foglia caduta.", 0.40),
}
