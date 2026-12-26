"""Bare earth and mud: cart mud and red earth of Cedar Deep, peat mud of Stillmere, paddy mud of
Eight Vales. They take the place of the flat painted layers mud, red_earth, wetmud and mud.

One custom shader node per material, on the noise and the scattering of family_land_cedar.py. The
relief is written in metres: ruts and prints are carved in the bed (with the mud squeezed up around
them), then clods, stones, roots, reeds are laid on it and the highest one wins the pixel.
"""
from common import Material
from family_land_cedar import each, surface

EARTH = """
struct ge_M { float pit; float rim; float mark; };   // carved depth and squeezed rim in metres; print 0..1
float ge_path(float y, float slope, float seed) {     // a wandering line across the tile, periodic
    return slope * y + (cd_n(vec2(0.5, y), vec2(3.0, 3.0), seed) - 0.5) * 0.24
           + (cd_n(vec2(0.5, y), vec2(3.0, 9.0), seed + 1.0) - 0.5) * 0.055;
}
void ge_carve(inout ge_M m, float s, float depth, float soft, float rim, float k) {   // s > 0 inside, metres
    soft *= 1.25;
    float on = smoothstep(-soft * 0.6, soft, s);
    depth *= 0.45 + 0.55 * clamp(k, 0.0, 1.0);
    m.rim = max(m.rim * (1.0 - on), rim * exp(-pow((s + soft * 1.1) / (soft * 1.5), 2.0)) * (1.0 - on) * k);
    m.pit = max(m.pit, depth * on);
    m.mark = max(m.mark, on);
}
// A wheel rut: w = half width, T = metres of the tile.
void ge_rut(inout ge_M m, vec2 uv, float T, float x0, float slope, float bend, float seed, float w, float depth) {
    float x = fract(uv.x - x0 - ge_path(uv.y, slope, bend) + 0.5) - 0.5;
    float d = abs(x) * T / sqrt(1.0 + slope * slope) + 0.10 * (cd_f(uv, vec2(15.0), seed + 4.0) - 0.5);
    float on = smoothstep(0.36, 0.56, cd_f(uv, vec2(4.0), seed + 7.0));
    w *= (0.70 + 0.60 * cd_n(uv, vec2(7.0), seed + 2.0)) * (0.55 + 0.45 * on);
    float in_ = 1.0 - smoothstep(w * 0.50, w * 1.05, d);
    float lines = cd_n(vec2(fract(x), uv.y), vec2(T * 46.0, 9.0), seed);
    m.rim = max(m.rim * (1.0 - in_), 0.020 * on * exp(-pow((d - w * 1.5) / (w * 0.42), 2.0)) * (0.2 + 1.5 * cd_n(uv, vec2(19.0), seed + 5.0)));
    m.pit = max(m.pit, in_ * on * depth * (0.85 + 0.30 * lines));
    m.mark = max(m.mark, in_ * on);
}
float ge_oval(vec2 p, vec2 r) { return (1.0 - length(p / r)) * min(r.x, r.y); }
float ge_bar(vec2 p, vec2 a, vec2 b, float w) {
    vec2 e = b - a; return w - length(p - a - e * clamp(dot(p - a, e) / dot(e, e), 0.0, 1.0));
}
// One print, p in metres, x forward. 0 boot, 1 cloven hoof, 2 shod hoof, 3 wading bird, 4 small paw, 5 bare foot
void ge_print(inout ge_M m, vec2 p, float kind, float side, float deep, float k) {
    p.y *= side;
    if (dot(p, p) > 0.09) return;
    if (kind < 0.5) {
        float s = max(ge_oval(p - vec2(0.058, 0.004), vec2(0.098, 0.054)), ge_oval(p + vec2(0.088, 0.0), vec2(0.048, 0.042)));
        s = max(s, ge_bar(p, vec2(-0.09, 0.0), vec2(0.05, 0.0), 0.030));
        ge_carve(m, s, 0.027 * deep, 0.012, 0.012, k);
        m.pit -= 0.0035 * k * smoothstep(0.008, 0.016, s) * (0.5 + 0.5 * sin(p.x * 190.0));
    } else if (kind < 1.5) {
        float s = max(ge_oval(cd_rot(p - vec2(0.0, 0.036), -0.16), vec2(0.082, 0.031)), ge_oval(cd_rot(p + vec2(0.0, 0.036), 0.16), vec2(0.082, 0.031)));
        ge_carve(m, s, 0.040 * deep, 0.010, 0.015, k);
    } else if (kind < 2.5) {
        float s = min(ge_oval(p, vec2(0.082, 0.074)), p.x + 0.062);
        float frog = min(0.028 + p.x * -0.42 - abs(p.y), 0.035 - p.x);
        ge_carve(m, s, 0.034 * deep, 0.010, 0.015, k);
        m.pit -= 0.016 * smoothstep(-0.004, 0.006, frog) * smoothstep(0.0, 0.01, s);
        m.pit += 0.008 * smoothstep(0.0, 0.004, s) * (1.0 - smoothstep(0.018, 0.024, s));
    } else if (kind < 3.5) {
        float s = max(ge_bar(p, vec2(0.0), vec2(0.085, 0.0), 0.0070), ge_bar(p, vec2(0.0), vec2(-0.034, 0.004), 0.0055));
        s = max(s, max(ge_bar(p, vec2(0.0), vec2(0.056, 0.052), 0.0065), ge_bar(p, vec2(0.0), vec2(0.056, -0.052), 0.0065)));
        ge_carve(m, s, 0.014 * deep, 0.005, 0.002, k);
    } else if (kind < 4.5) {
        float s = ge_oval(p + vec2(0.016, 0.0), vec2(0.022, 0.027));
        for (int i = 0; i < 4; i++) {
            float a = (float(i) - 1.5) * 0.52;
            s = max(s, ge_oval(cd_rot(p, a) - vec2(0.034, 0.0), vec2(0.013, 0.0095)));
        }
        ge_carve(m, s, 0.016 * deep, 0.005, 0.002, k);
    } else {
        float s = max(ge_oval(p - vec2(0.045, 0.0), vec2(0.060, 0.047)), ge_oval(p + vec2(0.080, 0.0), vec2(0.036, 0.031)));
        s = max(s, ge_bar(p, vec2(-0.08, -0.004), vec2(0.04, -0.010), 0.026));
        for (int i = 0; i < 5; i++)
            s = max(s, ge_oval(p - vec2(0.118 - 0.0085 * abs(float(i) - 0.6) * 1.2, -0.036 + 0.0185 * float(i)), vec2(0.016, 0.0105) * (i == 0 ? 1.3 : 0.95)));
        ge_carve(m, s, 0.036 * deep, 0.010, 0.014, k);
    }
}
// Footsteps along a wandering line: n steps a tile, left and right of it by `gap` metres.
void ge_trail(inout ge_M m, vec2 uv, float T, float kind, float x0, float slope, float back, float n, float gap, float keep, float deep, float seed) {
    for (int j = -1; j <= 1; j++) {
        float k = floor(uv.y * n) + float(j), id = mod(k, n), side = mod(k, 2.0) * 2.0 - 1.0;
        if (cd_h(vec2(id, 3.0), seed) > keep) continue;
        float y = (k + 0.5 + (cd_h(vec2(id, 1.0), seed) - 0.5) * 0.5) / n;
        float x = x0 + ge_path(y, slope, seed), dx = ge_path(y + 0.01, slope, seed) - ge_path(y - 0.01, slope, seed);
        vec2 f = normalize(vec2(dx, 0.02));
        vec2 q = vec2(fract(uv.x - x + 0.5) - 0.5, uv.y - y) * T;
        q += (vec2(cd_n(uv, vec2(60.0), seed), cd_n(uv, vec2(60.0), seed + 1.0)) - 0.5) * 0.010;   // ragged edge
        vec2 p = vec2(dot(q, f), dot(q, vec2(-f.y, f.x)) - side * gap * (0.6 + 0.8 * cd_h(vec2(id, 4.0), seed)));
        p = cd_rot(p, (cd_h(vec2(id, 2.0), seed) - 0.5) * 0.7 - side * 0.12);
        p.x *= back;
        ge_print(m, p, kind, side, deep * (0.45 + 0.7 * cd_h(vec2(id, 5.0), seed)), 1.5 * cd_f(uv, vec2(31.0), seed) - 0.05 + 0.5 * (cd_h(vec2(id, 6.0), seed) - 0.5));
    }
}
// Ground poached by many feet: soft hollows with squeezed crests between them, 0 deep .. 1 crest.
float ge_poach(vec2 uv, float n, float seed) {
    uv += (vec2(cd_f(uv, vec2(9.0), seed), cd_f(uv, vec2(9.0), seed + 4.0)) - 0.5) * 0.07;
    vec2 p = uv * n; float sum = 0.0, dip = 0.0;
    for (int jy = -1; jy <= 1; jy++) for (int jx = -1; jx <= 1; jx++) {
        vec2 c = floor(p) + vec2(float(jx), float(jy)), id = mod(c, n);
        vec2 q = cd_rot(p - c - vec2(cd_h(id, seed + 10.0), cd_h(id, seed + 11.0)), 6.283 * cd_h(id, seed + 12.0)) * vec2(0.85, 1.2);
        float e = exp(-9.0 * dot(q, q)); sum += e; dip += e * cd_h(id, seed + 13.0);
    }
    return clamp(-log(sum) / 9.0 * 2.6 * (0.45 + 0.75 * dip / sum) + 0.25 * (1.0 - dip / sum), 0.0, 1.0);
}
// Crumbly clod: 0 outside, else its height 0..1. p in radii.
float ge_clod(vec2 p, vec2 uv, vec2 id, float seed) {
    p += (vec2(cd_f(uv, vec2(48.0), seed), cd_f(uv, vec2(48.0), seed + 9.0)) - 0.5) * 0.55;
    float st = cd_stone(p, id, seed);
    return st <= 0.0 ? 0.0 : clamp(st * (0.80 + 0.45 * (cd_f(uv, vec2(70.0), seed + 5.0))), 0.02, 1.0);
}
// A bent stick, straw or reed of half length hl and half width w (metres), lying on `base`.
// Returns the position along it -1..1, and across it in .y (|y| < 1 only when hit).
vec2 ge_stick(vec2 p, float ang, float hl, float w, float bend) {
    p = cd_rot(p, ang);
    float t = p.x / hl;
    if (abs(t) >= 1.0) return vec2(0.0, 9.0);
    return vec2(t, (p.y + bend * hl * (t * t - 0.3)) / w);
}
"""


def stones(n, seed, tile, r, dens, tints, up=0.75, sink=0.25, where="1.0"):
    """Embedded stones; r = (smallest, largest) radius in metres; `where` thins them out by place."""
    return each(n, seed, """
        if (r.z > %s) continue;
        float R = mix(%.4f, %.4f, r.x * r.x);
        float st = cd_stone(cd_rot(q * %.4f, r.y * 6.283) / R * vec2(0.84, 1.15), id, SEED + 11.0);
        if (st > 0.0) {
            vec3 c = cd_3(r.w, cd_x(%s), cd_x(%s), cd_x(%s));
            c *= (0.72 + 0.50 * cd_f(uv, vec2(64.0), 88.0)) * (0.42 + 0.58 * smoothstep(0.05, 0.50, st));
            cd_put(s, H0 - R * %.2f + R * %.2f * st, c, 0.58 + 0.2 * r.w);
        }
""" % ((where, r[0], r[1], tile / n) + tints + (sink, up + sink)), density=dens)


def sticks(n, seed, tile, hl, w, dens, tints, up=1.0, where="1.0", node=0.0):
    """Needles, straws and reeds lying on the bed; hl, w = half length and width in metres."""
    return each(n, seed, """
        if (r.z > %s) continue;
        float L = %.4f * (0.45 + 0.55 * r.x), W = %.4f * (0.75 + 0.5 * r.w);
        vec2 k = ge_stick(q * %.4f, 6.283 * r.y, L, W * 1.0, (r.w - 0.5) * 0.5);
        if (abs(k.y) < 1.0) {
            float o = sqrt(1.0 - k.y * k.y), nd = %.2f * (1.0 - smoothstep(0.0, 0.05, abs(abs(k.x) - 0.35 * r.x - 0.1)));
            vec3 c = cd_3(clamp(r.w + 0.25 * k.y + 0.6 * (cd_n(uv, vec2(30.0), 7.0) - 0.5), 0.0, 1.0), cd_x(%s), cd_x(%s), cd_x(%s));
            c *= (0.45 + 0.55 * smoothstep(0.1, 0.7, o)) * (1.0 - 0.45 * nd);
            // the ends sink in the mud here and there
            cd_put(s, H0 + W * %.2f * o - 0.006 * smoothstep(0.52, 0.70, cd_n(uv, vec2(26.0), SEED)), c, 0.72);
        }
""" % ((where, hl, w, tile / n, node) + tints + (up,)), density=dens)


# 1. Cart mud of Cedar Deep -------------------------------------------------------------------
CART = """
    const float T = 5.0;
    ge_M m = ge_M(0.0, 0.0, 0.0);
    vec2 w = uv + (vec2(cd_f(uv, vec2(5.0), 1.0), cd_f(uv, vec2(5.0), 5.0)) - 0.5) * 0.09;
    float low = cd_f(uv, vec2(4.0), 11.0), lump = cd_f(w, vec2(13.0), 15.0), knob = cd_f(w, vec2(34.0), 19.0);
    float fine = cd_f(uv, vec2(120.0), 23.0);
    // carts passed over and over along V, one cut across; then the ox, the horse, and people
    ge_rut(m, uv, T, 0.10, 0.0, 30.0, 31.0, 0.085, 0.060);
    ge_rut(m, uv, T, 0.36, 0.0, 30.0, 36.0, 0.085, 0.055);
    ge_rut(m, uv, T, 0.20, 0.0, 34.0, 38.0, 0.070, 0.036);
    ge_rut(m, uv, T, 0.46, 0.0, 34.0, 39.0, 0.070, 0.034);
    ge_rut(m, uv, T, 0.72, 0.0, 44.0, 41.0, 0.085, 0.050);
    ge_rut(m, uv, T, 0.97, 0.0, 44.0, 46.0, 0.085, 0.052);
    ge_rut(m, uv, T, 0.60, 1.0, 40.0, 51.0, 0.070, 0.026);
    ge_rut(m, uv, T, 0.96, 1.0, 40.0, 56.0, 0.070, 0.026);
    ge_trail(m, uv, T, 1.0, 0.23, 0.0, 1.0, 14.0, 0.10, 0.85, 1.0, 60.0);
    ge_trail(m, uv, T, 2.0, 0.73, 1.0, 1.0, 18.0, 0.09, 0.80, 1.0, 64.0);
    ge_trail(m, uv, T, 0.0, 0.68, 0.0, 1.0, 10.0, 0.09, 0.95, 1.0, 68.0);
    ge_trail(m, uv.yx, T, 0.0, 0.15, 0.0, -1.0, 10.0, 0.10, 0.85, 0.9, 72.0);
    ge_trail(m, uv.yx, T, 0.0, 0.70, -1.0, 1.0, 14.0, 0.10, 0.80, 0.9, 76.0);
    float calm = 1.0 - 0.80 * m.mark;                        // pressed bottoms are smooth
    float po = mix(ge_poach(uv, 22.0, 80.0), ge_poach(uv, 41.0, 90.0), 0.35), much = 0.35 + 0.65 * smoothstep(0.38, 0.58, cd_f(uv, vec2(5.0), 29.0));
    s.h = 0.036 * low + calm * (0.030 * lump + 0.048 * po * much + 0.022 * knob) + 0.004 * fine - m.pit + m.rim;
    float dry = clamp(0.32 + 1.3 * (lump - 0.5) * calm + 0.7 * (low - 0.5) + 0.75 * (po - 0.35) * much * calm + 1.3 * (knob - 0.5) * calm + 14.0 * m.rim - 4.5 * m.pit, 0.0, 1.0);
    s.c = cd_3(dry, cd_x(0x2E1A12), cd_x(0x57341E), cd_x(0x94643A));
    s.c *= 0.86 + 0.28 * fine;
    s.c = mix(s.c, cd_x(0x5E3A2C), 0.35 * smoothstep(0.52, 0.66, cd_f(w, vec2(7.0), 27.0)));
    float wet = smoothstep(0.012, 0.034, m.pit) * smoothstep(0.34, 0.52, cd_f(uv, vec2(5.0), 81.0));
    wet = max(wet, 0.8 * smoothstep(0.30, 0.10, po) * much * calm * smoothstep(0.46, 0.60, cd_f(uv, vec2(6.0), 83.0)));
    s.c = mix(s.c, cd_x(0x2C2220), 0.55 * wet);
    s.r = mix(0.72 + 0.22 * dry, 0.16, wet);
    float H0 = s.h;
""" + each(70.0, 200, """
        // crumbs of mud thrown up by the wheels
        float R = (0.10 + 0.32 * r.x * r.x), st = cd_stone(cd_rot(q, 6.283 * r.y) / R, id, 201.0);
        if (st > 0.0) cd_put(s, H0 + 0.030 * R * (st - 0.15), cd_3(clamp(dry * 0.7 + 0.4 * r.w, 0.0, 1.0), cd_x(0x3A2216), cd_x(0x63401F), cd_x(0x9A6C40)) * (0.5 + 0.5 * smoothstep(0.1, 0.6, st)), 0.85);
""", density=0.45) + stones(
    26.0, 210, 5.0, (0.010, 0.034), 0.60, ("0x50403A", "0x705846", "0x8E7256")) + stones(
    9.0, 220, 5.0, (0.030, 0.075), 0.34, ("0x4A3E3C", "0x68564A", "0x84705A"), up=0.55, sink=0.35) + sticks(
    44.0, 230, 5.0, 0.055, 0.0036, 0.75, ("0x6A3214", "0xA85A26", "0xD08A44"),
    where="smoothstep(0.40, 0.62, cd_f(at, vec2(5.0), 91.0))") + sticks(
    8.0, 240, 5.0, 0.20, 0.0085, 0.30, ("0x3E2A20", "0x6A4A34", "0x8C6A4C")) + """
    s.h = (s.h + 0.040) / 0.15;
"""

# 2. Red forest earth -------------------------------------------------------------------------
RED = """
    const float T = 4.5;
    vec2 w = uv + (vec2(cd_f(uv, vec2(4.0), 1.0), cd_f(uv, vec2(4.0), 5.0)) - 0.5) * 0.10;
    float low = cd_f(uv, vec2(4.0), 11.0), lump = cd_f(w, vec2(12.0), 15.0), knob = cd_f(w, vec2(36.0), 19.0);
    float fine = cd_f(uv, vec2(130.0), 23.0), beat = smoothstep(0.42, 0.60, cd_f(uv, vec2(5.0), 27.0));   // beaten, smooth
    s.h = 0.050 * low + 0.045 * lump * (1.0 - 0.5 * beat) + 0.022 * knob * (1.0 - 0.7 * beat) + 0.005 * fine;
    float dry = clamp(0.45 + 1.7 * (lump - 0.5) + 0.8 * (low - 0.5) + 1.5 * (knob - 0.5) + 0.10 * (beat - 0.5), 0.0, 1.0);
    s.c = cd_3(dry, cd_x(0x45180E), cd_x(0x7A3216), cd_x(0xB4602E)) * (0.84 + 0.32 * fine);
    s.c = mix(s.c, cd_x(0x5A2A28), 0.40 * smoothstep(0.54, 0.68, cd_f(w, vec2(6.0), 31.0)));
    s.r = 0.80 + 0.16 * fine;
    float H0 = s.h;
""" + "".join(each(n, seed, """
        float loose = 1.0 - smoothstep(0.42, 0.60, cd_f(at, vec2(5.0), 27.0));
        if (r.z > %.2f + loose) continue;
        float R = %.4f * (0.35 + 0.65 * r.x);
        float st = ge_clod(cd_rot(q * T / N, 6.283 * r.y) / R * vec2(0.88, 1.12), uv, id, SEED + 3.0);
        if (st > 0.0) {
            float g = clamp(0.10 + 0.55 * r.w + 0.45 * st + 0.7 * (cd_f(uv, vec2(60.0), 33.0) - 0.5), 0.0, 1.0);
            vec3 c = cd_3(g, cd_x(0x4C1C10), cd_x(0x8A3A1A), cd_x(0xC06C34)) * (0.42 + 0.58 * smoothstep(0.05, 0.45, st)) * (0.86 + 0.28 * fine);
            cd_put(s, H0 - 0.004 + R * %.2f * st, c, 0.92);
        }
""" % args, density=dens) for n, seed, dens, args in (
    (64.0, 100, 0.85, (0.35, 0.026, 0.70)), (28.0, 110, 0.85, (0.12, 0.072, 0.60)), (13.0, 120, 0.70, (0.04, 0.150, 0.42)))) + stones(
    22.0, 130, 4.5, (0.012, 0.036), 0.42, ("0x5A3C36", "0x7E5A4A", "0xA07C60")) + stones(
    7.0, 140, 4.5, (0.045, 0.100), 0.40, ("0x543C3A", "0x745850", "0x927460"), up=0.50, sink=0.30) + each(5.0, 150, """
        // a small root, half out of the earth, with thinner branches
        vec2 p = cd_rot(q * T / N, 6.283 * r.y);
        p.y += (cd_f(uv, vec2(7.0), 151.0) - 0.5) * 0.22 + (cd_n(uv, vec2(24.0), 153.0) - 0.5) * 0.035;
        for (int i = 0; i < 4; i++) {
            float k = float(i), a = cd_h(id + k, 155.0), L = (i == 0 ? 0.44 : 0.20 + 0.10 * a);
            vec2 z = p - vec2(i == 0 ? -0.42 : -0.34 + 0.20 * k, 0.0);
            z = cd_rot(z, i == 0 ? 0.0 : (mod(k, 2.0) * 2.0 - 1.0) * (0.45 + 0.5 * a));
            float t = z.x / (2.0 * L);
            if (t <= 0.0 || t >= 1.0) continue;
            float W = (i == 0 ? 0.019 + 0.011 * r.x : 0.010) * (1.0 - 0.75 * t) * (0.8 + 0.5 * cd_n(uv, vec2(34.0), 157.0)), e = z.y / W;
            if (abs(e) >= 1.0) continue;
            float o = sqrt(1.0 - e * e), out_ = smoothstep(0.30, 0.52, cd_f(uv, vec2(9.0), 159.0 + r.z)) * smoothstep(0.0, 0.08, t);
            float bark = cd_n(vec2(uv.x + uv.y, uv.y - uv.x) , vec2(150.0), 161.0);
            vec3 c = cd_3(clamp(0.15 + 0.6 * o + 0.5 * (bark - 0.5) + 0.2 * r.w, 0.0, 1.0), cd_x(0x3C1E16), cd_x(0x885030), cd_x(0xC88E5A));
            cd_put(s, H0 + W * 1.5 * o + 0.022 * out_ - 0.024, c * (0.45 + 0.55 * smoothstep(0.1, 0.6, o)), 0.74);
        }
""", density=0.62) + each(38.0, 170, """
        // loose scales of cedar cones: a small fan with a pale lip
        if (r.z > 0.20 + smoothstep(0.42, 0.62, cd_f(at, vec2(6.0), 171.0))) continue;
        vec2 p = cd_rot(q * T / N, 6.283 * r.x) / (0.018 + 0.009 * r.y);
        float R = 0.55 + 0.45 * smoothstep(-0.9, 0.7, p.x), d = length(p * vec2(1.0, 1.0 / R));
        if (d < 1.0) {
            vec3 c = cd_3(clamp(0.5 + 0.5 * p.x + 0.4 * (r.w - 0.5), 0.0, 1.0), cd_x(0x4A2412), cd_x(0x9C5E2C), cd_x(0xDCA668));
            cd_put(s, H0 + 0.009 + 0.006 * p.x + 0.006 * (1.0 - d * d), c * (0.45 + 0.55 * smoothstep(0.0, 0.3, 1.0 - d)), 0.66);
        }
""", density=0.55) + sticks(
    46.0, 180, 4.5, 0.055, 0.0034, 0.70, ("0x74300F", "0xB45C24", "0xDC9048"),
    where="smoothstep(0.44, 0.64, cd_f(at, vec2(5.0), 91.0))") + """
    s.h = (s.h + 0.000) / 0.13;
"""

# 3. Peat mud of Stillmere --------------------------------------------------------------------
PEAT_FN = """
float ge_hummock(vec2 uv) {      // soft mounds of peat, 25-70 cm wide, that melt into one another
    float sum = 0.0;
    uv += (vec2(cd_f(uv, vec2(8.0), 3.0), cd_f(uv, vec2(8.0), 7.0)) - 0.5) * 0.09;
    for (int jy = -1; jy <= 1; jy++) for (int jx = -1; jx <= 1; jx++) {
        vec2 c = floor(uv * 9.0) + vec2(float(jx), float(jy)), id = mod(c, 9.0);
        vec2 q = uv * 9.0 - c - vec2(cd_h(id, 1.0), cd_h(id, 2.0));
        float R = 0.45 + 0.55 * cd_h(id, 3.0), b = max(0.0, 1.0 - dot(q, q) / (R * R));
        sum += b * b * (0.30 + 0.70 * R);
    }
    return 1.0 - exp(-1.5 * sum);
}
"""
PEAT = """
    const float T = 5.0;
    ge_M m = ge_M(0.0, 0.0, 0.0);
    vec2 w = uv + (vec2(cd_f(uv, vec2(6.0), 1.0), cd_f(uv, vec2(6.0), 5.0)) - 0.5) * 0.10;
    float low = cd_f(uv, vec2(4.0), 11.0), hum = ge_hummock(uv), lump = cd_f(w, vec2(22.0), 15.0);
    float fine = cd_f(uv, vec2(120.0), 23.0), fib = 0.5 * cd_f(w, vec2(26.0, 110.0), 19.0) + 0.5 * cd_f(w, vec2(110.0, 26.0), 21.0);
    ge_trail(m, uv, T, 3.0, 0.20, 0.0, 1.0, 22.0, 0.035, 0.90, 1.0, 60.0);
    ge_trail(m, uv.yx, T, 3.0, 0.62, 1.0, 1.0, 30.0, 0.035, 0.85, 1.0, 64.0);
    ge_trail(m, uv, T, 4.0, 0.70, 1.0, 1.0, 30.0, 0.045, 0.90, 1.0, 68.0);
    ge_trail(m, uv.yx, T, 4.0, 0.25, 0.0, -1.0, 22.0, 0.045, 0.85, 1.0, 72.0);
    float po = ge_poach(uv, 34.0, 80.0), knob = cd_f(w, vec2(44.0), 29.0);
    float bed = 0.045 * (0.5 * cd_f(uv, vec2(7.0), 12.0) + 0.5 * low) + 0.050 * hum + 0.030 * lump + 0.018 * po + 0.012 * knob;
    float level = 0.054, hollow = 1.0 - smoothstep(level - 0.002, level + 0.020, bed);       // wet hollows
    s.h = bed + 0.010 * fib * (1.0 - hollow) + 0.003 * fine - m.pit * (1.0 - 0.5 * hollow) + m.rim;
    float dry = clamp(0.20 + 0.40 * hum + 1.4 * (lump - 0.5) + 0.6 * (low - 0.5) + 0.35 * (po - 0.3) + 1.1 * (knob - 0.5) + 1.1 * (fib - 0.5) + 9.0 * m.rim - 12.0 * m.pit, 0.0, 1.0);
    s.c = cd_3(dry, cd_x(0x4A3A24), cd_x(0x7A6038), cd_x(0xB09462)) * (0.86 + 0.28 * fine);
    s.c = mix(s.c, cd_x(0x6E6A34), 0.36 * smoothstep(0.53, 0.66, cd_f(w, vec2(7.0), 27.0)));       // a film of algae
    s.c = mix(s.c, cd_x(0x3E3428), 0.80 * hollow);
    float water = 1.0 - smoothstep(level - 0.012, level - 0.006, bed - m.pit);
    s.h = mix(s.h, level - 0.008, water * step(m.pit, 0.004));
    s.c = mix(s.c, mix(cd_x(0x3A3428), cd_x(0x5E5A42), cd_f(w, vec2(9.0, 30.0), 41.0)), 0.7 * water);
    s.r = mix(mix(0.62 + 0.30 * dry, 0.30, hollow), 0.08, water);
    float H0 = s.h;
""" + sticks(60.0, 200, 5.0, 0.040, 0.0032, 0.70, ("0x5E4A2C", "0x8E7444", "0xC0A468"),
             where="smoothstep(0.36, 0.62, cd_f(at, vec2(6.0), 91.0))") + sticks(
    17.0, 210, 5.0, 0.16, 0.0075, 0.75, ("0x8A703C", "0xBC9C5C", "0xE0C88C"), up=1.3,
    where="0.12 + smoothstep(0.42, 0.62, cd_f(at, vec2(5.0), 95.0))", node=1.0) + sticks(
    13.0, 220, 5.0, 0.22, 0.0100, 0.45, ("0x5C4C2C", "0x8C7644", "0xB49C60"), up=1.2, node=1.0,
    where="0.15 + smoothstep(0.42, 0.62, cd_f(at, vec2(5.0), 95.0))") + each(20.0, 230, """
        // cut stubs of reed in small groups: a pale ring with a dark hole
        if (cd_f(at, vec2(5.0), 97.0) < 0.54) continue;
        for (int i = 0; i < 7; i++) {
            float k = float(i), a = cd_h(id + k, 231.0), b = cd_h(id + k, 232.0), R = 0.007 + 0.009 * cd_h(id + k, 233.0);
            if (k > 2.0 + 6.0 * r.x) break;
            float d = length((q * T / N - (vec2(a, b) - 0.5) * 0.13) * vec2(1.0, 1.0 + 0.5 * r.y)) / R;
            if (d < 1.0) cd_put(s, H0 + 0.030 + 0.022 * b - 0.020 * (1.0 - smoothstep(0.35, 0.55, d)),
                mix(cd_x(0x5A462A), mix(cd_x(0x947A46), cd_x(0xD0B87C), b), smoothstep(0.25, 0.58, d)) * (1.0 - 0.45 * smoothstep(0.75, 1.0, d)), 0.7);
        }
""", density=0.70) + stones(30.0, 240, 5.0, (0.008, 0.026), 0.20, ("0x5C5648", "0x807460", "0xA49678")) + """
    s.h = (s.h - 0.020) / 0.12;
"""

# 4. Paddy mud of Eight Vales -----------------------------------------------------------------
PADDY_FN = """
// Furrow traces along U: height of the ridge 0..1 at uv; 13 of them, wandering and worn out in places.
float ge_furrow(vec2 uv, out float line) {
    line = uv.y * 13.0 + (cd_n(uv, vec2(3.0, 2.0), 61.0) - 0.5) * 1.3 + (cd_f(uv, vec2(8.0, 7.0), 62.0) - 0.5) * 1.3;
    return 0.5 + 0.5 * cos(6.28318 * line);
}
"""
PADDY = """
    const float T = 6.0;
    ge_M m = ge_M(0.0, 0.0, 0.0);
    float line, fur = ge_furrow(uv, line);
    vec2 w = uv + (vec2(cd_f(uv, vec2(6.0), 1.0), cd_f(uv, vec2(6.0), 5.0)) - 0.5) * 0.08;
    float low = cd_f(uv, vec2(4.0), 11.0), lump = cd_f(w, vec2(14.0, 20.0), 15.0), knob = cd_f(w, vec2(44.0), 19.0);
    float fine = cd_f(uv, vec2(130.0), 23.0);
    float kept = 0.12 + 0.88 * smoothstep(0.40, 0.58, cd_f(uv, vec2(5.0), 27.0));       // where the furrow still stands
    ge_trail(m, uv, T, 5.0, 0.25, 0.0, 1.0, 12.0, 0.11, 0.75, 1.1, 60.0);
    ge_trail(m, uv.yx, T, 1.0, 0.55, 0.0, 1.0, 18.0, 0.12, 0.70, 1.1, 64.0);
    ge_trail(m, uv.yx, T, 5.0, 0.12, 1.0, -1.0, 16.0, 0.11, 0.65, 1.0, 68.0);
    float calm = 1.0 - 0.7 * m.mark;
    float po = ge_poach(uv, 30.0, 80.0);
    float bed = 0.034 * low + 0.036 * fur * kept + 0.032 * lump * calm + 0.026 * po * calm * (1.0 - 0.5 * kept);
    s.h = bed + 0.018 * knob * calm + 0.004 * fine - m.pit + m.rim;
    float dry = clamp(0.40 + 0.28 * (fur - 0.5) * kept + 1.3 * (lump - 0.5) + 0.7 * (low - 0.5) + 1.4 * (knob - 0.5) + 0.4 * (po - 0.35) + 10.0 * m.rim - 5.0 * m.pit, 0.0, 1.0);
    s.c = cd_3(dry, cd_x(0x3A3230), cd_x(0x625646), cd_x(0xA09274)) * (0.86 + 0.28 * fine);
    s.c = mix(s.c, cd_x(0x5C6040), 0.40 * smoothstep(0.54, 0.66, cd_f(w, vec2(8.0), 31.0)));
    float wet = 1.0 - smoothstep(0.040, 0.050, bed + 0.012 * (knob - 0.5) - 0.7 * m.pit);      // water lying in the furrows
    s.c = mix(s.c, cd_x(0x403E38), 0.58 * wet);
    s.h = mix(s.h, max(s.h, 0.046), wet * (1.0 - m.mark));
    s.r = mix(0.66 + 0.26 * dry, 0.10, wet);
    float H0 = s.h;
""" + each(24.0, 200, """
        // rice stubs: a tuft of short cut stalks, on the ridges only
        float l2, f2 = ge_furrow(at, l2), some = cd_f(at, vec2(5.0), 97.0);
        if (f2 < 0.45 || some < 0.40 + 0.22 * r.z) continue;
        vec2 p = q * T / N;
        float foot = length(p) / (0.075 + 0.030 * r.x) + 1.4 * (cd_f(uv, vec2(40.0), 205.0) - 0.5);
        if (foot < 1.0) cd_put(s, H0 + 0.020 * (1.0 - max(foot, 0.0)), mix(s.c, cd_x(0x5E5440), 0.7 * (1.0 - max(foot, 0.0))), 0.85);
        for (int i = 0; i < 9; i++) {      // dead leaves, most of them dragged the same way
            float k = float(i), a = cd_h(id + k, 201.0), b = cd_h(id + k, 202.0), len = 0.07 + 0.13 * b * b;
            float ang = i < 6 ? 0.6 + (r.y - 0.5) * 2.0 + (a - 0.5) * 1.5 : 6.283 * a;
            vec2 z = cd_rot(p - 0.03 * (vec2(cd_h(id + k, 204.0), cd_h(id + k, 205.0)) - 0.5), ang);
            float t = z.x / len, W = 0.0072 * (1.0 - 0.75 * t);
            z.y += (b - 0.5) * 0.5 * len * t * t;
            if (t < 0.0 || t > 1.0 || abs(z.y) > W) continue;
            float o = sqrt(1.0 - z.y * z.y / (W * W));
            cd_put(s, H0 + 0.022 * (1.0 - t) + 0.005 * o, cd_3(clamp(0.7 * a + 0.3 * r.w, 0.0, 1.0), cd_x(0x786844), cd_x(0xA48E5C), cd_x(0xD2BC84)) * (0.5 + 0.5 * o), 0.80);
        }
        for (int i = 0; i < 16; i++) {     // the cut stalks standing: pale rings with a dark heart
            float k = float(i), a = cd_h(id + k, 206.0), b = cd_h(id + k, 207.0), R = 0.0080 + 0.0050 * a;
            if (b < 0.18) continue;
            float ang = 2.4 * k + 1.6 * a, rad = 0.0165 * sqrt(k) * (0.75 + 0.35 * r.x);
            float d = length((p - rad * vec2(cos(ang), sin(ang))) * vec2(1.0, 1.0 + 0.4 * b)) / R;
            if (d < 1.0) cd_put(s, H0 + 0.030 + 0.022 * b - 0.012 * (1.0 - smoothstep(0.25, 0.50, d)),
                mix(cd_x(0x6A5834), mix(cd_x(0xA89260), cd_x(0xE4D09A), a), smoothstep(0.20, 0.50, d)) * (1.0 - 0.4 * smoothstep(0.7, 1.0, d)), 0.75);
        }
""", density=0.80) + sticks(56.0, 210, 6.0, 0.060, 0.0036, 0.60, ("0x74623E", "0xA8905C", "0xD8C48C"),
             where="smoothstep(0.38, 0.62, cd_f(at, vec2(6.0), 91.0))") + each(72.0, 230, """
        float R = 0.10 + 0.32 * r.x * r.x, st = cd_stone(cd_rot(q, 6.283 * r.y) / R, id, 231.0);
        if (st > 0.0) cd_put(s, H0 + 0.035 * R * (st - 0.15), cd_3(clamp(dry * 0.7 + 0.35 * r.w, 0.0, 1.0), cd_x(0x443A34), cd_x(0x70634E), cd_x(0xA89A7A)) * (0.5 + 0.5 * smoothstep(0.1, 0.6, st)), 0.88);
""", density=0.40) + stones(24.0, 220, 6.0, (0.010, 0.032), 0.18, ("0x565660", "0x7A7874", "0xA09A8A")) + """
    s.h = (s.h + 0.012) / 0.14;
"""

F = "ground"
MATERIALS = {
    "earth_mud": Material(surface(EARTH, CART, gain=(0.78, 0.67, 0.55)), 5.0, 0.15, F, ("cedar_deep",),
                          "Fango scuro battuto dai carri: solchi, orme di zoccoli e stivali, fondi umidi, ciottoli e aghi"),
    "earth_red": Material(surface(EARTH, RED, gain=(0.695, 0.60, 0.30), normal_strength=0.9), 4.5, 0.13, F, ("cedar_deep",),
                          "Terra rossa di bosco: zolle, radichette mezze fuori, sassi, squame di pigna"),
    "peat_mud": Material(surface(EARTH + PEAT_FN, PEAT, gain=(0.94, 0.90, 0.91), normal_strength=0.8), 5.0, 0.12, F, ("stillmere",),
                         "Fango bruno di palude: gobbe morbide di torba, canne spezzate, conche bagnate, piccole orme"),
    "vale_mud": Material(surface(EARTH + PADDY_FN, PADDY, gain=(0.94, 0.935, 0.92), normal_strength=0.8), 6.0, 0.14, F, ("eight_vales",),
                         "Fango di risaia: ceppi di riso, tracce di solchi, acqua ferma nelle righe"),
}
