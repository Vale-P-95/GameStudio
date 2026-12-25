"""Wood family of the 3D library. Grain that curves around knots, checks, nail heads and worn
paint cannot be drawn with the stock pattern nodes, so each recipe is one Material Maker custom
shader node (it opens and edits in the GUI) with three outputs: height, colour, roughness.
All noise is periodic in the tile and hashed from fixed constants: the recipes are deterministic.
Texture V runs down the walls and towards +Z on the floors.
"""
from common import Material

# --------------------------------------------------------------------------------------------
# GLSL shared by all recipes. Lengths are metres; T is the tile size.
COMMON = """
struct Wd { float h; vec3 c; float r; };

float wd_hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
vec2 wd_hash2(vec2 p) { return vec2(wd_hash(p), wd_hash(p + vec2(71.3, 19.7))); }

// value noise on uv (0..1) with an integer number of cycles f, so it tiles
float wd_noise(vec2 uv, vec2 f) {
    vec2 p = uv * f;
    vec2 i = floor(p);
    vec2 k = fract(p);
    k = k * k * (3.0 - 2.0 * k);
    float a = wd_hash(mod(i, f) + f * 0.37);
    float b = wd_hash(mod(i + vec2(1.0, 0.0), f) + f * 0.37);
    float c = wd_hash(mod(i + vec2(0.0, 1.0), f) + f * 0.37);
    float d = wd_hash(mod(i + vec2(1.0, 1.0), f) + f * 0.37);
    return mix(mix(a, b, k.x), mix(c, d, k.x), k.y);
}
float wd_fbm(vec2 uv, vec2 f) {
    return wd_noise(uv, f) * 0.55 + wd_noise(uv + 0.17, f * 2.0) * 0.28 + wd_noise(uv + 0.43, f * 4.0) * 0.17;
}
float wd_sat(float x) { return clamp(x, 0.0, 1.0); }

vec3 wd_pick(float x, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e) {
    float s = fract(x) * 5.0;
    if (s < 1.0) return a;
    if (s < 2.0) return b;
    if (s < 3.0) return c;
    if (s < 4.0) return d;
    return e;
}

// periodic cells, long along v: (distance to the border, id.x, id.y)
vec3 wd_cells(vec2 uv, vec2 f) {
    vec2 p = uv * f;
    vec2 i = floor(p);
    float d1 = 9.0;
    vec2 m1 = vec2(0.0);
    vec2 id = vec2(0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 w = mod(c, f);
        vec2 s = c + 0.12 + 0.76 * wd_hash2(w + f) - p;
        float d = dot(s, s);
        if (d < d1) { d1 = d; m1 = s; id = w; }
    }
    float border = 9.0;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 s = c + 0.12 + 0.76 * wd_hash2(mod(c, f) + f) - p;
        if (dot(s - m1, s - m1) > 0.0001) border = min(border, dot(0.5 * (m1 + s), normalize(s - m1)));
    }
    return vec3(border, id);
}

// wd_cells with the border distance measured as if the cells were not stretched: slim times
// longer than wide, so the gaps at the ends are as narrow as the ones along the sides. (distance to the border, id.x, id.y)
vec3 wd_plates(vec2 uv, vec2 f, float slim) {
    vec2 p = uv * f;
    vec2 i = floor(p);
    float d1 = 9.0;
    vec2 m1 = vec2(0.0);
    vec2 id = vec2(0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 w = mod(c, f);
        vec2 s = c + 0.12 + 0.76 * wd_hash2(w + f) - p;
        float d = dot(s, s);
        if (d < d1) { d1 = d; m1 = s; id = w; }
    }
    float border = 9.0;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 s = c + 0.12 + 0.76 * wd_hash2(mod(c, f) + f) - p;
        if (dot(s - m1, s - m1) > 0.0001) {
            vec2 e = normalize(s - m1);
            border = min(border, dot(0.5 * (m1 + s), e) / length(e / vec2(1.0, slim)));
        }
    }
    return vec3(border, id);
}

// Figure of a sawn face. a: metres across the board (from its centre), b: metres along it,
// uva: uv with y along the grain. Returns (latewood line, knot body, knot ring phase, fibre).
vec4 wd_grain(float a, float b, vec2 uva, vec2 id, float width, float len, float knots, float T) {
    float wob = (wd_noise(uva + wd_hash2(id), vec2(9.0, 3.0)) - 0.5) * 0.035
              + (wd_noise(uva, vec2(28.0, 11.0)) - 0.5) * 0.010;
    float ak = a + wob;
    float knot = 0.0;
    float kring = 0.0;
    for (int k = 0; k < 2; k++) {
        vec2 h = wd_hash2(id * 3.1 + float(k) * 17.0);
        if (wd_hash(id * 5.7 + float(k) * 3.0) > knots) continue;
        float R = 0.018 + 0.026 * wd_hash(id + float(k) * 9.0);
        float ka = (h.x - 0.5) * width * 0.6;
        float kb = (0.12 + 0.76 * h.y) * len;
        float da = a - ka;
        float db = b - kb;
        // the lines of the grain part and flow around the knot
        float push = exp(-pow(db / (R * 4.5), 2.0)) * exp(-abs(da) / (R * 2.2));
        ak -= (da >= 0.0 ? 1.0 : -1.0) * R * 1.35 * push;
        float e = length(vec2(da, db / 1.7)) / R + (wd_noise(uva, vec2(60.0, 40.0)) - 0.5) * 0.35;
        float body = 1.0 - smoothstep(0.85, 1.12, e);
        if (body > knot) { knot = body; kring = e; }
    }
    // growth rings cut by the saw: nested arches where the cut runs through them
    float c = (wd_hash(id + 4.2) - 0.5) * width * 0.55;
    float depth = 0.010 + 0.085 * wd_noise(uva + wd_hash2(id + 8.0), vec2(2.0, 3.0))
                + 0.035 * wd_noise(uva, vec2(3.0, 9.0));
    float ring = sqrt((ak - c) * (ak - c) * 1.6 + depth * depth) / 0.022;
    ring += wd_noise(uva + wd_hash2(id + 2.0), vec2(30.0, 2.0)) * 1.3;
    ring += wd_noise(uva, vec2(40.0, 6.0)) * 0.7;
    float t = fract(ring);
    float late = smoothstep(0.45, 0.82, t) * (1.0 - smoothstep(0.86, 0.99, t));
    late *= 0.55 + 0.45 * wd_noise(uva, vec2(14.0, 5.0));
    float fibre = wd_noise(uva + vec2((ak - a) / T, 0.0), vec2(260.0, 14.0));
    return vec4(late, knot, kring, fibre);
}

// Separate tapered strokes along the grain, like pen marks: x across and b along the board in
// metres. gap: spacing, seg: longest stroke, wide: half width, chance: share of the places used.
float wd_strokes(float x, float b, vec2 id, float gap, float seg, float wide, float chance) {
    float i = floor(x / gap);
    float v = 0.0;
    for (int k = -1; k <= 1; k++) {
        float j = i + float(k);
        vec2 h = wd_hash2(id * 3.7 + vec2(j * 1.31 + gap * 91.0, j * 0.73 + 2.0));
        float y = b / seg + h.x * 7.0;
        vec2 key = vec2(j + h.y * 40.0, floor(y)) + id * 5.1;
        if (wd_hash(key + 3.0) > chance) continue;
        vec2 r = wd_hash2(key);
        float l = 0.16 + 0.32 * r.y;
        float t = (fract(y) - 0.5) / l;
        if (abs(t) >= 1.0) continue;
        // thick near one end, a hairline at the other
        float taper = (1.0 - t * t) * (0.45 + 0.55 * (r.x > 0.5 ? t : -t) * 0.9 + 0.1);
        float centre = (j + 0.5 + (r.x - 0.5) * 0.8) * gap + (fract(y) - 0.5) * (h.y - 0.5) * gap * 0.9;
        float w = wide * wd_sat(taper) * (0.6 + 0.8 * h.x);
        v = max(v, (1.0 - smoothstep(w * 0.5, w + 0.0012, abs(x - centre))) * smoothstep(0.0, 0.12, taper));
    }
    return v;
}

// Drawn figure of a sawn face, calm with few marks: same outputs as wd_grain, but the lines are
// broken strokes that flow around the knots, and only some boards show the nested arches.
vec4 wd_figure(float a, float b, vec2 uva, vec2 id, float width, float len, float knots, float T) {
    float ak = a + (wd_noise(uva + wd_hash2(id), vec2(5.0, 3.0)) - 0.5) * 0.045
                 + (wd_noise(uva, vec2(13.0, 9.0)) - 0.5) * 0.012;
    float knot = 0.0, kring = 0.0, around = 0.0;
    if (wd_hash(id * 5.7) < knots) {
        vec2 h = wd_hash2(id * 3.1);
        float R = 0.016 + 0.018 * wd_hash(id + 3.0);
        float da = a - (h.x - 0.5) * width * 0.55;
        float db = b - (0.12 + 0.76 * h.y) * len;
        ak -= (da >= 0.0 ? 1.0 : -1.0) * R * 1.5 * exp(-pow(db / (R * 5.0), 2.0)) * exp(-abs(da) / (R * 2.4));
        float e = length(vec2(da, db / 1.5)) / R + (wd_noise(uva, vec2(60.0, 40.0)) - 0.5) * 0.35;
        knot = 1.0 - smoothstep(0.85, 1.12, e);
        kring = e;
        around = 1.0 - smoothstep(1.0, 3.2, e);
    }
    float dense = wd_noise(uva + wd_hash2(id + 6.0), vec2(9.0, 4.0));
    float fine = wd_strokes(ak, b, id, 0.015, 0.30, 0.0022, 0.30 + 0.45 * dense + 0.3 * around);
    float bold = wd_strokes(ak + 0.007, b, id + 50.0, 0.038, 0.62, 0.0046, 0.38);
    // nested arches, on some boards only, with rings of uneven spacing
    float arch = 0.0;
    if (wd_hash(id + 14.0) < 0.45) {
        float top = (0.2 + 0.6 * wd_hash(id + 15.0)) * len;
        float s = (b - top) * (wd_hash(id + 16.0) < 0.5 ? 1.0 : -1.0);
        float v = abs(ak - (wd_hash(id + 4.2) - 0.5) * width * 0.3);
        float ring = (s - (sqrt(v * v + 0.0002) - 0.0141) * 6.0) / 0.085;
        ring += (wd_noise(vec2(ring / 64.0, 0.3), vec2(45.0, 1.0)) - 0.5) * 0.9;
        float t = abs(fract(ring) - 0.5) * 2.0;
        float slope = 1.0 + 5.0 * v / sqrt(v * v + 0.0002); // keeps the line equally thin on the flanks
        arch = (1.0 - smoothstep(0.02, 0.06 * slope, t)) * smoothstep(0.28, 0.6, wd_noise(uva, vec2(12.0, 14.0)));
        arch *= smoothstep(-0.10, 0.05, s) * (1.0 - smoothstep(0.28, 0.55, s)) * (1.0 - smoothstep(0.35, 0.5, v / width));
    }
    float line = max(max(fine * 0.62, bold), arch * 0.6) * (1.0 - knot);
    float fibre = wd_noise(uva + vec2((ak - a) / T, 0.0), vec2(150.0, 9.0)) * 0.55
                + wd_noise(uva + vec2((ak - a) / T, 0.3), vec2(44.0, 4.0)) * 0.45;
    return vec4(line, knot, kring, fibre);
}

vec3 wd_iron(float dome) { return mix(vec3(0.13, 0.12, 0.13), vec3(0.42, 0.38, 0.37), dome * dome); }

// Boards side by side. u across (cycles the tile), v along. n boards, m boards in length.
// out: id, a (from board centre), width, b (from board start), len
void wd_boards(float u, float v, float T, float n, float m, float jit, float wav,
        out vec2 id, out float a, out float width, out float b, out float len) {
    float x = u * n;
    float i = floor(x);
    float lo = -1.0;
    float hi = 1.0;
    for (int k = -1; k <= 2; k++) {
        float j = i + float(k);
        float w = mod(j, n);
        float edge = j + (wd_hash(vec2(w, 3.3)) - 0.5) * jit
                   + (wd_noise(vec2(v, w / n), vec2(5.0, n)) - 0.5) * wav
                   + (wd_noise(vec2(v, w / n + 0.01), vec2(23.0, n)) - 0.5) * wav * 0.35;
        if (edge <= x) { lo = edge; i = j; }
        else { hi = edge; break; }
    }
    float col = mod(i, n);
    a = (x - (lo + hi) * 0.5) / n * T;
    width = (hi - lo) / n * T;
    float y = v * m + wd_hash(vec2(col, 11.0)) * 0.9 + col * 0.37;
    float row = floor(y);
    float s0 = (wd_hash(vec2(col, mod(row, m) + 20.0)) - 0.5) * 0.45;
    float s1 = (wd_hash(vec2(col, mod(row + 1.0, m) + 20.0)) - 0.5) * 0.45;
    if (y - row < s0) { row -= 1.0; s1 = s0; s0 = (wd_hash(vec2(col, mod(row, m) + 20.0)) - 0.5) * 0.45; }
    else if (y - row > 1.0 + s1) { row += 1.0; s0 = s1; s1 = (wd_hash(vec2(col, mod(row + 1.0, m) + 20.0)) - 0.5) * 0.45; }
    b = (y - row - s0) / m * T;
    len = (1.0 + s1 - s0) / m * T;
    id = vec2(col, mod(row, m));
}

// a split running with the grain from one end (or in the middle) of a board
float wd_check(float a, float b, float len, vec2 uva, vec2 id, float width, float amount, float wide) {
    float out_c = 0.0;
    for (int k = 0; k < 3; k++) {
        vec2 h = wd_hash2(id * 7.3 + float(k) * 5.0 + 2.0);
        if (wd_hash(id * 2.9 + float(k) * 13.0) > amount) continue;
        float at = (h.x - 0.5) * width * 0.7;
        float from = k == 0 ? 0.0 : (k == 1 ? len : len * (0.25 + 0.5 * h.y));
        float reach = len * (0.12 + 0.25 * h.y);
        float t = wd_sat(1.0 - abs(b - from) / reach);
        float d = abs(a - at - (wd_noise(uva + h, vec2(12.0, 9.0)) - 0.5) * 0.045
                - (wd_noise(uva, vec2(50.0, 34.0)) - 0.5) * 0.012);
        out_c = max(out_c, (1.0 - smoothstep(0.0, wide * sqrt(t) + 0.0006, d)) * smoothstep(0.0, 0.15, t));
    }
    return out_c;
}

// iron nail head: returns (dome, mask, rust stain)
vec3 wd_nail(vec2 d, float R, vec2 streak) {
    float e = length(d) / R;
    float m = 1.0 - smoothstep(0.88, 1.05, e);
    float dome = sqrt(wd_sat(1.0 - e * e * 0.8)) * m;
    float halo = 1.0 - smoothstep(0.9, 2.3, e);
    float run = (1.0 - smoothstep(0.2, 1.0, abs(dot(d, vec2(streak.y, streak.x))) / R))
              * wd_sat(dot(d, streak) / (R * 2.0)) * (1.0 - wd_sat(dot(d, streak) / (R * 9.0)));
    return vec3(dome, m, max(halo * 0.8, run * 0.75));
}

vec3 wd_wood(vec3 base, vec4 g, float tone, vec2 uva) {
    vec3 c = base;
    c *= mix(vec3(1.0), vec3(0.64, 0.56, 0.52), g.x * 0.72);
    c *= 0.86 + 0.28 * g.w;
    c *= 0.90 + 0.22 * wd_fbm(uva, vec2(16.0, 5.0));
    float rings = 0.5 + 0.5 * sin(g.z * 16.0);
    vec3 knot = mix(vec3(0.20, 0.12, 0.08), vec3(0.44, 0.27, 0.15), rings * smoothstep(0.1, 0.9, g.z));
    knot = mix(knot, vec3(0.16, 0.10, 0.08), smoothstep(0.75, 1.0, g.z));
    return mix(c, knot, g.y);
}
// colour for wd_figure: ink-like strokes on a calm face with broad warm and cool streaks
vec3 wd_drawn(vec3 base, vec4 g, float tone, vec2 uva) {
    vec3 c = base * vec3(1.13, 1.05, 0.93) * (0.80 + 0.40 * g.w);
    c *= 0.86 + 0.28 * wd_fbm(uva + 0.31, vec2(11.0, 3.0));
    c = mix(c, c * vec3(1.08, 0.96, 0.84), smoothstep(0.45, 0.75, wd_fbm(uva + 0.6 + tone, vec2(13.0, 3.0))));
    c *= mix(vec3(1.0), vec3(0.42, 0.34, 0.32), g.x * 0.85);
    float rings = 0.5 + 0.5 * sin(g.z * 15.0);
    vec3 knot = mix(base * 0.40, base * 0.80, rings * smoothstep(0.1, 0.9, g.z));
    knot = mix(knot, base * 0.28, smoothstep(0.72, 1.0, g.z));
    return mix(c, knot, g.y);
}
"""

PLANKS = """
Wd wd_planks(vec2 uv) {
    float T = 2.0;
    vec2 id; float a, width, b, len;
    wd_boards(uv.x, uv.y, T, 8.0, 1.0, 0.55, 0.09, id, a, width, b, len);
    float edge = width * 0.5 - abs(a);
    float chip = (wd_fbm(uv, vec2(48.0, 20.0)) - 0.5) * 0.016;
    float end = min(b, len - b) + (wd_noise(uv, vec2(60.0, 4.0)) - 0.5) * 0.016;
    float gap = 0.008 + 0.006 * wd_noise(uv, vec2(16.0, 4.0));
    float inside = smoothstep(gap * 0.5, gap * 0.5 + 0.004, edge + chip) * smoothstep(0.004, 0.009, end);
    float bevel = smoothstep(0.0, 0.035, edge + chip - gap * 0.5) * 0.6 + smoothstep(0.0, 0.02, end) * 0.4;
    vec4 g = wd_figure(a, b, uv, id, width, len, 0.62, T);
    float crack = wd_check(a, b, len, uv, id, width, 0.55, 0.007);
    float lift = wd_hash(id + 1.7);
    float tilt = (wd_hash(id + 9.1) - 0.5) * 2.0;
    float h = 0.50 + lift * 0.22 + tilt * a / width * 0.16 + (b / len - 0.5) * (wd_hash(id + 2.0) - 0.5) * 0.12;
    h += bevel * 0.20 - 0.06;
    h += (0.5 - g.x) * 0.075 + (g.w - 0.5) * 0.06 + g.y * 0.05 + (wd_fbm(uv, vec2(12.0, 6.0)) - 0.5) * 0.07;
    h -= crack * 0.30;

    vec3 base = wd_pick(wd_hash(id + 6.6), vec3(0.60, 0.47, 0.33), vec3(0.50, 0.39, 0.29), vec3(0.66, 0.56, 0.43),
                        vec3(0.56, 0.50, 0.42), vec3(0.46, 0.32, 0.22));
    vec3 c = wd_drawn(base, g, lift, uv) * (0.94 + 0.12 * wd_hash(id + 12.3));
    // silver weathering in broad patches, warm wood where it is sheltered
    float silver = smoothstep(0.42, 0.72, wd_fbm(uv + wd_hash2(id), vec2(6.0, 3.0)));
    float lum = dot(c, vec3(0.35, 0.45, 0.2));
    c = mix(c, vec3(lum) * vec3(1.05, 1.02, 0.97) + 0.03, silver * 0.42);
    // damp darkening near the ends
    c *= mix(vec3(0.72, 0.68, 0.68), vec3(1.0), smoothstep(0.0, 0.16, end + (wd_fbm(uv, vec2(30.0, 12.0)) - 0.5) * 0.12));
    c = mix(c, vec3(0.18, 0.12, 0.10), crack * 0.85);
    float r = 0.74 + 0.16 * g.w - 0.08 * g.y + 0.08 * silver;

    // two nails at each end of every board
    float nb = b < len * 0.5 ? b - 0.085 : b - (len - 0.085);
    float side = a < 0.0 ? -1.0 : 1.0;
    vec2 nd = vec2(a - side * width * 0.24, nb - (wd_hash(id + side) - 0.5) * 0.03);
    vec3 nail = wd_nail(nd, 0.016, vec2(0.0, 1.0));
    c = mix(c, c * vec3(0.78, 0.52, 0.36), nail.z * (1.0 - nail.y));
    c = mix(c, wd_iron(nail.x), nail.y);
    h += nail.x * 0.09;
    r = mix(r, 0.5, nail.y);

    vec3 deep = mix(vec3(0.13, 0.09, 0.08), vec3(0.24, 0.17, 0.12), wd_fbm(uv, vec2(40.0, 40.0)));
    Wd o;
    o.h = wd_sat(mix(0.02, h, inside));
    o.c = mix(deep, c, inside);
    o.r = mix(0.95, r, inside);
    return o;
}
"""

DECK = """
Wd wd_deck(vec2 uv) {
    float T = 2.0;
    vec2 q = uv.yx; // boards run along U
    vec2 id; float a, width, b, len;
    wd_boards(q.x, q.y, T, 10.0, 1.0, 0.45, 0.11, id, a, width, b, len);
    float edge = width * 0.5 - abs(a);
    float chip = (wd_fbm(q, vec2(56.0, 18.0)) - 0.5) * 0.022;
    float end = min(b, len - b) + (wd_noise(q, vec2(70.0, 5.0)) - 0.5) * 0.022;
    float gap = 0.016 + 0.012 * wd_noise(q, vec2(20.0, 5.0));
    float inside = smoothstep(gap * 0.5, gap * 0.5 + 0.004, edge + chip) * smoothstep(0.005, 0.011, end);
    float bevel = smoothstep(0.0, 0.045, edge + chip - gap * 0.5) * 0.65 + smoothstep(0.0, 0.03, end) * 0.35;
    vec4 g = wd_figure(a, b, q, id, width, len, 0.55, T);
    float crack = wd_check(a, b, len, q, id, width, 0.6, 0.007);
    float lift = wd_hash(id + 1.7);
    float h = 0.48 + lift * 0.22 + (wd_hash(id + 9.1) - 0.5) * a / width * 0.20;
    h += bevel * 0.24 - 0.08;
    h += (0.5 - g.x) * 0.08 + (g.w - 0.5) * 0.06 + g.y * 0.06 + (wd_fbm(q, vec2(10.0, 7.0)) - 0.5) * 0.09;
    h -= crack * 0.28;

    vec3 base = wd_pick(wd_hash(id + 3.1), vec3(0.52, 0.39, 0.27), vec3(0.42, 0.32, 0.25), vec3(0.58, 0.48, 0.36),
                        vec3(0.47, 0.43, 0.36), vec3(0.50, 0.33, 0.21));
    vec3 c = wd_drawn(base, g, lift, q);
    // trodden crowns are paler, pale and dry
    float worn = smoothstep(0.4, 0.8, wd_fbm(uv + 0.2, vec2(4.0, 4.0))) * smoothstep(0.01, 0.05, edge);
    c = mix(c, c * 1.18 + vec3(0.05, 0.045, 0.035), worn * 0.7);
    // standing water: broad wet patches, darker, cooler and glossy, mostly in the low boards
    float wet = smoothstep(0.50, 0.60, wd_fbm(uv, vec2(5.0, 4.0)) * 0.85 + (0.6 - h) * 0.55 + 0.05);
    c *= mix(vec3(1.0), vec3(0.77, 0.76, 0.80), wet);
    // green weed along the edges
    float weed = smoothstep(0.56, 0.72, wd_fbm(uv + 0.6, vec2(9.0, 9.0))) * (1.0 - smoothstep(0.004, 0.04, edge + chip * 2.0));
    weed *= 0.55 + 0.45 * wd_noise(uv, vec2(140.0, 140.0));
    c = mix(c, vec3(0.33, 0.38, 0.18), weed);
    h += weed * 0.04;
    c = mix(c, vec3(0.14, 0.10, 0.09), crack * 0.85);
    float r = mix(0.78 + 0.14 * g.w, 0.16 + 0.12 * g.w, wet);
    r = mix(r, 0.9, weed);

    // nails on the two joists under the pier, and at the ends
    float x = fract(uv.x * 2.0 + 0.27) / 2.0 * T - 0.5 * T / 2.0;
    float side = a < 0.0 ? -1.0 : 1.0;
    float na = a - side * width * 0.24;
    vec3 n1 = wd_nail(vec2(x + (wd_hash(id + side) - 0.5) * 0.035, na), 0.015, vec2(1.0, 0.0));
    float nb = b < len * 0.5 ? b - 0.07 : b - (len - 0.07);
    vec3 n2 = wd_nail(vec2(nb, na), 0.015, vec2(1.0, 0.0));
    vec3 nail = max(n1, n2);
    c = mix(c, c * vec3(0.76, 0.50, 0.36), nail.z * (1.0 - nail.y));
    c = mix(c, wd_iron(nail.x), nail.y);
    h += nail.x * 0.08;
    r = mix(r, 0.4, nail.y);

    vec3 deep = mix(vec3(0.07, 0.09, 0.10), vec3(0.16, 0.16, 0.13), wd_fbm(uv, vec2(30.0, 30.0)));
    Wd o;
    o.h = wd_sat(mix(0.02, h, inside));
    o.c = mix(deep, c, inside);
    o.r = mix(0.25, r, inside);
    return o;
}
"""

BEAMS = """
Wd wd_beams(vec2 uv) {
    float T = 1.8;
    vec2 q = uv.yx;
    vec2 id; float a, width, b, len;
    wd_boards(q.x, q.y, T, 6.0, 1.0, 0.35, 0.10, id, a, width, b, len);
    float edge = width * 0.5 - abs(a);
    float chip = (wd_fbm(q, vec2(36.0, 14.0)) - 0.5) * 0.024;
    float end = min(b, len - b) + (wd_noise(q, vec2(40.0, 4.0)) - 0.5) * 0.018;
    float gap = 0.032 + 0.022 * wd_noise(q, vec2(12.0, 6.0));
    float inside = smoothstep(gap * 0.5, gap * 0.5 + 0.005, edge + chip) * smoothstep(0.005, 0.012, end);
    // chamfered, rounded arrises
    float round_e = sqrt(wd_sat((edge + chip - gap * 0.5) / 0.06));
    float round_n = sqrt(wd_sat(end / 0.04));
    vec4 g = wd_figure(a, b, q, id, width, len, 0.75, T);
    float crack = max(wd_check(a, b, len, q, id, width, 0.85, 0.014), wd_check(a, b, len, q, id + 31.0, width, 0.5, 0.006));
    // adze strokes: irregular shallow facets, each tilted its own way
    vec2 aw = uv + (vec2(wd_noise(uv, vec2(17.0, 17.0)), wd_noise(uv + 0.3, vec2(17.0, 17.0))) - 0.5) * 0.035;
    vec3 adze = wd_cells(aw.yx, vec2(21.0, 9.0));
    float facet = smoothstep(0.0, 0.22, adze.x);
    float tone = wd_hash(adze.yz + 2.0);
    float slope = (fract(aw.x * 9.0 + tone) - 0.5) * (wd_hash(adze.yz + 8.0) - 0.5);
    float lift = wd_hash(id + 1.7);
    float h = 0.18 + round_e * (0.42 + lift * 0.18) * (0.6 + 0.4 * round_n);
    h += facet * 0.030 + tone * 0.035 + slope * 0.02;
    h += (0.5 - g.x) * 0.055 + (g.w - 0.5) * 0.04 + g.y * 0.055 + (wd_fbm(q, vec2(8.0, 5.0)) - 0.5) * 0.08;
    h -= crack * 0.34;

    vec3 base = wd_pick(wd_hash(id + 2.4), vec3(0.54, 0.38, 0.24), vec3(0.44, 0.31, 0.22), vec3(0.60, 0.45, 0.30),
                        vec3(0.48, 0.38, 0.29), vec3(0.50, 0.32, 0.20));
    vec3 c = wd_drawn(base, g, lift, q);
    c *= (0.91 + 0.18 * tone) * (0.76 + 0.50 * wd_hash(id + 12.3));
    c *= mix(0.90, 1.0, facet);
    float silver = smoothstep(0.48, 0.75, wd_fbm(uv + wd_hash2(id), vec2(3.0, 6.0)));
    c = mix(c, vec3(dot(c, vec3(0.35, 0.45, 0.2))) * vec3(1.06, 1.02, 0.95) + 0.03, silver * 0.55);
    c = mix(c, c * 1.25 + 0.03, (1.0 - smoothstep(0.015, 0.05, edge + chip)) * 0.5);
    c = mix(c, vec3(0.17, 0.11, 0.08), crack * 0.9);

    // wooden pegs near the ends
    float nb = b < len * 0.5 ? b - 0.11 : b - (len - 0.11);
    vec3 peg = wd_nail(vec2(nb, a), 0.027, vec2(0.0, 1.0));
    c = mix(c, vec3(0.34, 0.22, 0.14) * (0.8 + 0.5 * wd_noise(uv, vec2(180.0, 180.0))), peg.y);
    h = mix(h, h + 0.02 + peg.x * 0.07, peg.y);

    float clay = wd_fbm(uv, vec2(40.0, 40.0));
    vec3 deep = mix(vec3(0.12, 0.09, 0.08), vec3(0.34, 0.27, 0.19), clay);
    Wd o;
    o.h = wd_sat(mix(0.02 + clay * 0.10, h, inside));
    o.c = mix(deep, c, inside);
    o.r = mix(0.95, 0.72 + 0.2 * g.w, inside);
    return o;
}
"""

LOGS = """
Wd wd_logs(vec2 uv) {
    float T = 2.1;
    float n = 7.0;
    // the logs sag and swell along their length
    float y = uv.y * n + (wd_noise(uv, vec2(3.0, n)) - 0.5) * 0.14 + (wd_noise(uv, vec2(11.0, n)) - 0.5) * 0.05;
    float i = floor(y);
    vec2 id = vec2(mod(i, n), 4.0);
    float t = (fract(y) - 0.5) * 2.0;
    float cell = T / n;
    float thick = 0.95 + (wd_hash(id + 0.5) - 0.5) * 0.10 + (wd_noise(uv + wd_hash2(id), vec2(5.0, 1.0)) - 0.5) * 0.09;
    float rt = t / thick;
    float inside = 1.0 - smoothstep(0.95, 1.0, abs(rt));
    float prof = sqrt(wd_sat(1.0 - rt * rt));
    float a = asin(clamp(rt, -1.0, 1.0)) * cell * 0.5; // metres around the log
    float b = fract(uv.x + wd_hash(id + 7.0)) * T;
    vec2 q = vec2(uv.y, uv.x);
    vec4 g = wd_grain(a, b, q, id, cell * 1.3, T, 0.9, T);
    float crack = 0.0;
    for (int k = 0; k < 3; k++) {
        vec2 hk = wd_hash2(id * 7.0 + float(k) * 5.0);
        float along = abs(fract(uv.x - hk.x + 0.5) - 0.5) * T;
        float len_k = 0.18 + 0.40 * hk.y;
        float fade = wd_sat(1.0 - along / len_k);
        float dk = abs(a - (wd_hash(id + float(k) * 9.0) - 0.6) * cell * 0.8
                - (wd_noise(uv + hk, vec2(9.0, 7.0)) - 0.5) * 0.05 - (wd_noise(uv, vec2(40.0, 28.0)) - 0.5) * 0.012);
        crack = max(crack, (1.0 - smoothstep(0.0, 0.012 * sqrt(fade) + 0.0006, dk)) * smoothstep(0.0, 0.2, fade));
    }
    // strips of bark left on the peeled log
    float bn = wd_fbm(uv + wd_hash2(id), vec2(5.0, 14.0)) + (wd_noise(uv, vec2(60.0, 90.0)) - 0.5) * 0.12;
    float bark = smoothstep(0.645, 0.665, bn);
    float torn = smoothstep(0.615, 0.645, bn) * (1.0 - bark);
    float furrow = wd_noise(uv, vec2(70.0, 34.0)) * 0.6 + wd_noise(uv, vec2(150.0, 70.0)) * 0.4;
    float lift = wd_hash(id + 1.7);
    float h = 0.16 + prof * (0.66 + lift * 0.10);
    h += g.x * 0.022 + (g.w - 0.5) * 0.03 + g.y * 0.04 * prof + (wd_fbm(uv, vec2(10.0, 24.0)) - 0.5) * 0.06;
    h += bark * (0.035 + furrow * 0.07);
    h -= crack * 0.24;

    vec3 base = wd_pick(wd_hash(id + 8.8), vec3(0.64, 0.42, 0.24), vec3(0.55, 0.36, 0.22), vec3(0.68, 0.49, 0.29),
                        vec3(0.52, 0.33, 0.21), vec3(0.60, 0.44, 0.30));
    vec3 c = wd_wood(base, g, lift, q);
    c *= 0.86 + 0.26 * wd_fbm(uv + 0.3, vec2(7.0, 21.0));
    vec3 skin = mix(vec3(0.25, 0.15, 0.11), vec3(0.50, 0.32, 0.21), furrow);
    c = mix(c, c * 1.3 + 0.06, torn);
    c = mix(c, skin, bark);
    c = mix(c, vec3(0.19, 0.11, 0.07), crack * 0.9);
    // damp underside
    c *= mix(vec3(1.0), vec3(0.74, 0.70, 0.74), smoothstep(0.35, 0.95, rt));
    float r = mix(0.66 + 0.2 * g.w, 0.92, bark);

    float grit = wd_fbm(uv, vec2(48.0, 48.0));
    float moss = smoothstep(0.50, 0.66, wd_fbm(uv + 0.11, vec2(6.0, 14.0)));
    vec3 deep = mix(vec3(0.20, 0.13, 0.09), vec3(0.46, 0.35, 0.22), grit);
    deep = mix(deep, mix(vec3(0.22, 0.27, 0.10), vec3(0.46, 0.49, 0.20), grit), moss);
    Wd o;
    float chink = 0.06 + grit * 0.16 + moss * 0.08;
    o.h = wd_sat(mix(chink, max(h, chink), inside));
    o.c = mix(deep, c, inside);
    o.r = mix(0.95, r, inside);
    return o;
}
"""

BARK = """
Wd wd_bark(vec2 uv) {
    // everything sways together, so the plates flow up the trunk
    vec2 w = uv;
    w.x += (wd_noise(uv, vec2(3.0, 2.0)) - 0.5) * 0.10 + (wd_noise(uv, vec2(7.0, 5.0)) - 0.5) * 0.050
         + (wd_noise(uv, vec2(27.0, 13.0)) - 0.5) * 0.016 + (wd_noise(uv, vec2(70.0, 38.0)) - 0.5) * 0.006;
    // long plates 10-15 cm wide that split and join again
    // the ends of the plates are staggered, or the rows of cells would show as bands
    float stag = wd_noise(vec2(w.x, 0.5), vec2(5.0, 1.0)) * 0.45;
    vec3 big = wd_plates(w + vec2(0.0, stag), vec2(10.0, 2.0), 5.0);
    vec3 mid = wd_plates(w + vec2(0.31, 0.17 + stag * 0.6), vec2(21.0, 4.0), 5.0);
    float wide = 0.02 + 0.13 * wd_noise(uv, vec2(13.0, 5.0));
    float ridge = smoothstep(wide * 0.3, wide + 0.09, big.x);
    float crown = smoothstep(0.05, 0.45, big.x);
    float open = smoothstep(0.35, 0.65, wd_noise(uv + 0.4, vec2(11.0, 6.0)));
    float split = (1.0 - smoothstep(0.02, 0.05 + 0.13 * open, mid.x)) * (0.25 + 0.75 * open);
    // pen strokes and fibres along the plate
    float ax = w.x * 1.2;
    float ink = max(wd_strokes(mod(ax, 1.2), uv.y * 1.2, vec2(3.0, 5.0), 0.0240, 0.20, 0.0028, 0.55),
                    wd_strokes(mod(ax, 1.2), uv.y * 1.2, vec2(8.0, 2.0), 0.0100, 0.12, 0.0014, 0.45) * 0.55);
    ink *= smoothstep(0.0, 0.02, fract(w.x)) * smoothstep(0.0, 0.02, 1.0 - fract(w.x))
         * smoothstep(0.0, 0.02, uv.y) * smoothstep(0.0, 0.02, 1.0 - uv.y);
    float fibre = wd_noise(w, vec2(64.0, 7.0)) * 0.55 + wd_noise(w, vec2(150.0, 15.0)) * 0.45;
    // loose ends: the plate breaks in ragged steps along its length
    float saw = w.y * 5.0 + wd_noise(w, vec2(30.0, 5.0)) * 1.8 + wd_hash(mid.yz) * 5.0;
    float step_h = fract(saw);
    float lip = 1.0 - smoothstep(0.0, 0.07, step_h);
    float lift = wd_hash(big.yz + 0.3), lift2 = wd_hash(mid.yz + 1.3);
    float h = 0.08 + ridge * (0.40 + lift * 0.10 + lift2 * 0.12) + crown * 0.16;
    h += ridge * (step_h - 0.5) * 0.11 + (fibre - 0.5) * 0.12;
    h -= split * 0.20 * (0.3 + 0.7 * ridge) + ink * 0.09;

    vec3 base = wd_pick(wd_hash(mid.yz + 5.0), vec3(0.64, 0.31, 0.17), vec3(0.58, 0.27, 0.16), vec3(0.68, 0.36, 0.20),
                        vec3(0.60, 0.33, 0.21), vec3(0.54, 0.25, 0.16));
    vec3 c = base * (0.90 + 0.52 * fibre) * (0.93 + 0.14 * lift);
    c *= 0.84 + 0.32 * wd_fbm(w + 0.5, vec2(17.0, 5.0));
    c *= mix(0.80, 1.10, crown);
    c = mix(c, c * 1.22 + 0.03, lip * ridge * 0.6);
    vec3 deep = mix(vec3(0.16, 0.08, 0.08), vec3(0.31, 0.14, 0.10), fibre);
    c = mix(deep, c, smoothstep(0.05, 0.75, ridge));
    c = mix(c, deep, max(split * 0.75, ink * 0.70));
    // moss: many small cushions in the furrows, none large enough to be a landmark
    float moss = smoothstep(0.71, 0.78, wd_fbm(uv + 0.2, vec2(11.0, 7.0)) + (0.45 - h) * 0.20);
    float tuft = wd_fbm(uv, vec2(67.0, 59.0));
    c = mix(c, mix(vec3(0.27, 0.24, 0.09), vec3(0.52, 0.47, 0.19), tuft), moss * (0.55 + 0.45 * tuft));
    h += moss * (0.03 + 0.05 * tuft);
    Wd o;
    o.h = wd_sat(h);
    o.c = c;
    o.r = 0.84 + 0.12 * (1.0 - fibre);
    return o;
}
"""

PANEL = """
float wd_bump(float d, float w) { return sqrt(wd_sat(1.0 - (d * d) / (w * w))); }

Wd wd_panel(vec2 uv) {
    float T = 1.6;
    vec2 wob = vec2(wd_noise(uv, vec2(13.0, 13.0)), wd_noise(uv + 0.5, vec2(13.0, 13.0))) - 0.5;
    vec2 p = uv * 2.0 + wob * 0.012;       // 2x2 panels of 80 cm
    vec2 cell = mod(floor(p), 2.0);
    vec2 m = (fract(p) - 0.5) * 0.8;       // metres from the panel centre
    float kind = mod(cell.x + cell.y, 2.0);
    float box = max(abs(m.x), abs(m.y));
    float frame = smoothstep(0.292, 0.306, box);
    // frame: rails and stiles meeting with mitred corners, a rounded moulding inside
    bool horiz = abs(m.y) > abs(m.x);
    vec2 gq = horiz ? uv.yx : uv;
    float ga = horiz ? m.y : m.x;
    float gb = (horiz ? uv.x : uv.y) * T;
    vec2 gid = vec2(cell.x * 3.0 + cell.y + (horiz ? 10.0 : 20.0), ga > 0.0 ? 1.0 : 2.0);
    float gn = frame > 0.5 ? 1.0 : 0.0;
    vec4 g = wd_grain(mix(m.x, ga - (ga > 0.0 ? 0.35 : -0.35), gn), mix(uv.y * T, gb, gn),
                      frame > 0.5 ? gq : uv, frame > 0.5 ? gid : cell + 40.0, 0.2, T, 0.25, T);
    float outer = 0.4 - box;               // distance to the panel seam
    float seam = 1.0 - smoothstep(0.003, 0.009, outer);
    float mitre = (1.0 - smoothstep(0.001, 0.005, abs(abs(m.x) - abs(m.y)))) * frame;
    float h = 0.34;
    float mould = wd_bump(box - 0.318, 0.026);
    h = mix(h, 0.66 + smoothstep(0.0, 0.03, outer) * 0.12, frame);
    h += mould * 0.14;
    // a row of carved beads on the frame
    float along = horiz ? m.x : m.y;
    float bead = wd_bump(length(vec2(fract(along / 0.065) - 0.5, (box - 0.362) / 0.065)), 0.40) * frame * step(box, 0.39);
    h += bead * 0.11;

    // carved motif on the field
    float r = length(m);
    float an = atan(m.y, m.x);
    float carve = 0.0;
    float petal_col = 0.0;
    float heart = 0.0;
    if (kind < 0.5) {
        // rosette: two crowns of petals with a midrib, a boss, a ring
        float sa = 6.28318 / 8.0;
        float l = mod(an, sa) - sa * 0.5;
        vec2 e = vec2(r * cos(l), r * sin(l));
        float d = length((e - vec2(0.125, 0.0)) / vec2(0.090, 0.042));
        float petal = wd_bump(d, 1.0);
        float rib = wd_bump(e.y, 0.007) * step(d, 0.8);
        float l2 = mod(an + sa * 0.5, sa) - sa * 0.5;
        vec2 e2 = vec2(r * cos(l2), r * sin(l2));
        float leaf = wd_bump(length((e2 - vec2(0.19, 0.0)) / vec2(0.060, 0.026)), 1.0);
        float boss = wd_bump(r, 0.055);
        float ring = wd_bump(r - 0.262, 0.018);
        carve = max(max(petal * 0.8 - rib * 0.3, leaf * 0.6), max(boss, ring * 0.7));
        petal_col = step(0.05, petal);
        heart = max(step(0.05, boss), step(0.05, ring));
    } else {
        // four leaves on curling stems inside a lozenge
        vec2 s = abs(m);
        vec2 d = vec2(s.x + s.y, s.y - s.x) * 0.70711;
        float leaf = wd_bump(length((vec2(d.x - 0.155, d.y)) / vec2(0.105, 0.050 * (1.0 - wd_sat((d.x - 0.155) / 0.14)))), 1.0);
        float rib = wd_bump(d.y, 0.006) * step(0.07, d.x) * step(d.x, 0.23);
        vec2 sc = vec2(max(s.x, s.y), min(s.x, s.y)) - vec2(0.17, 0.0);
        float sr = length(sc);
        float sang = atan(sc.y, sc.x);
        float curl = wd_bump(sr - (0.022 + 0.011 * sang), 0.011) * step(0.0, sc.y + 0.008);
        float loz = wd_bump(s.x + s.y - 0.285, 0.020);
        float boss = wd_bump(length(m), 0.045);
        carve = max(max(leaf * 0.8 - rib * 0.35, curl * 0.6), max(loz * 0.55 * (1.0 - step(0.05, leaf)), boss));
        petal_col = step(0.05, leaf);
        heart = step(0.05, boss);
    }
    carve *= 1.0 - frame;
    h += carve * 0.36;
    // chisel marks and the grain under the paint
    float chisel = wd_fbm(uv, vec2(46.0, 46.0));
    h += (chisel - 0.5) * 0.045 + g.x * 0.022 + (g.w - 0.5) * 0.025;
    float crack = wd_check(m.x, fract(uv.y * 2.0 + cell.x * 0.3) * 0.8, 0.8, uv, cell + 3.0, 0.6, 0.8, 0.005);
    h -= crack * 0.12 + seam * 0.4 + mitre * 0.10;

    vec3 red = vec3(0.62, 0.24, 0.16);
    vec3 teal = vec3(0.20, 0.43, 0.43);
    vec3 ochre = vec3(0.80, 0.60, 0.24);
    vec3 cream = vec3(0.80, 0.71, 0.52);
    vec3 green = vec3(0.38, 0.47, 0.25);
    vec3 paint = kind < 0.5 ? teal : green * 0.85;
    if (petal_col > 0.5 && frame < 0.5) paint = kind < 0.5 ? cream : ochre;
    if (kind < 0.5 && frame < 0.5 && carve > 0.02 && petal_col < 0.5) paint = ochre;
    if (heart > 0.5 && frame < 0.5) paint = red;
    if (kind > 0.5 && frame < 0.5 && petal_col < 0.5 && heart < 0.5 && carve > 0.04) paint = cream;
    paint = mix(paint, red, frame);
    if (mould > 0.35) paint = ochre;
    if (bead > 0.15) paint = cream;
    paint *= 0.82 + 0.34 * wd_fbm(uv, vec2(7.0, 7.0));
    paint *= 0.92 + 0.16 * wd_noise(uv, horiz && frame > 0.5 ? vec2(9.0, 140.0) : vec2(140.0, 9.0));
    // paint worn off the high spots and along the grain
    float wn = wd_fbm(uv + 0.4, vec2(11.0, 11.0)) * 0.75 + g.w * 0.22;
    float high = max(max(smoothstep(0.5, 1.0, carve), bead), mould * 0.8);
    float bare = smoothstep(0.62, 0.66, wn + high * 0.10 + g.x * 0.05 + (1.0 - smoothstep(0.0, 0.05, outer)) * 0.14);
    vec3 wood = wd_wood(vec3(0.55, 0.39, 0.25), g, 0.0, gq);
    vec3 c = mix(paint, wood, bare);
    // grime settled around the carving
    c *= mix(vec3(1.0), vec3(0.70, 0.62, 0.60), wd_sat(smoothstep(0.0, 0.05, carve) * (1.0 - smoothstep(0.1, 0.45, carve))));
    c = mix(c, vec3(0.16, 0.10, 0.08), max(max(crack * 0.8, seam), mitre * 0.7));
    Wd o;
    o.h = wd_sat(h);
    o.c = c * vec3(0.90, 0.89, 0.90);
    o.r = mix(0.48 + 0.18 * chisel, 0.82, bare);
    return o;
}
"""

ENDS = """
Wd wd_ends(vec2 uv) {
    float T = 1.6;
    float n = 7.0;                          // rows of logs, about 23 cm
    vec2 p = uv * n;
    p += (vec2(wd_noise(uv, vec2(21.0, 21.0)), wd_noise(uv + 0.4, vec2(21.0, 21.0))) - 0.5) * 0.07;
    float best = -1.0;
    vec2 bd = vec2(0.0), bid = vec2(0.0);
    float bR = 1.0, be = 9.0;
    for (int set = 0; set < 2; set++) {
        for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
            float row = floor(p.y) + float(y);
            vec2 off = set == 0 ? vec2(mod(row, 2.0) * 0.5, 0.5) : vec2(mod(row, 2.0) * 0.5 + 0.5, 0.0);
            vec2 c = vec2(floor(p.x) + float(x), row);
            vec2 id = mod(c, n) + float(set) * 17.0;
            // set 1: small splits that fill the holes between the logs
            float R = set == 0 ? 0.47 + 0.15 * wd_hash(id + 2.0) : 0.22 + 0.13 * wd_hash(id + 2.0);
            vec2 centre = c + off + (wd_hash2(id + 5.0) - 0.5) * (set == 0 ? 0.26 : 0.16);
            vec2 d = p - centre;
            float an = atan(d.y, d.x);
            float e = length(d) / (R * (1.0 + 0.06 * sin(an * 2.0 + wd_hash(id) * 6.0) + 0.035 * sin(an * 5.0 + wd_hash(id + 1.0) * 6.0)));
            if (e < 1.0) {
                // the log that sticks out more covers the other
                float z = (set == 0 ? 0.55 + 0.30 * wd_hash(id + 9.0) : 0.30 + 0.20 * wd_hash(id + 9.0));
                float score = z + (1.0 - e) * 0.25;
                if (score > best) { best = score; bd = d; bid = id; bR = R; be = e; }
            }
        }
    }
    float grit = wd_fbm(uv, vec2(40.0, 40.0));
    Wd o;
    if (best < 0.0) {
        o.h = grit * 0.14;
        o.c = mix(vec3(0.09, 0.06, 0.05), vec3(0.26, 0.18, 0.12), grit);
        o.r = 0.95;
        return o;
    }
    float an = atan(bd.y, bd.x);
    float barkw = 0.07 + 0.07 * wd_noise(uv, vec2(50.0, 50.0));
    float bark = smoothstep(1.0 - barkw - 0.015, 1.0 - barkw + 0.015, be);
    vec2 pith = (wd_hash2(bid + 12.0) - 0.5) * bR * 0.45;
    vec2 q = bd - pith * (1.0 - be);
    float rr = length(q) / n * T;           // metres from the pith
    float warp = (wd_noise(uv, vec2(30.0, 30.0)) - 0.5) * 0.9 + (wd_noise(uv, vec2(9.0, 9.0)) - 0.5) * 1.2;
    // rings drift apart and bunch up, and are drawn as broken arcs
    float drift = wd_noise(vec2(rr * 3.0 + wd_hash(bid + 21.0), 0.5), vec2(12.0, 1.0));
    float ring = rr / (0.0175 + 0.006 * wd_hash(bid + 22.0)) + warp * 1.3 + drift * 2.6;
    float t = abs(fract(ring) - 0.5) * 2.0;
    float arc = wd_noise(vec2(an / 6.28318 + 0.5, floor(ring) / 32.0), vec2(9.0, 32.0));
    float late = (1.0 - smoothstep(0.10, 0.42, t)) * smoothstep(0.25, 0.60, arc) * (0.55 + 0.45 * wd_hash(vec2(floor(ring), bid.x)));
    float band = wd_noise(vec2(rr * 2.0 + wd_hash(bid + 31.0), 0.2), vec2(14.0, 1.0));
    // radial drying splits, widest at the heart or at the rim
    float crack = 0.0;
    for (int k = 0; k < 6; k++) {
        float ha = wd_hash(bid + float(k) * 4.4) * 6.28318;
        if (k > 0 && wd_hash(bid + float(k) * 8.1) > 0.7) continue;
        float da = atan(sin(an - ha), cos(an - ha));
        // from the heart outwards (0, 1) or from the rim inwards
        float reach = 0.35 + 0.55 * wd_hash(bid + float(k));
        float rn = k < 2 ? length(q) / bR : 1.0 - length(q) / bR;
        float wide = (k == 2 ? 0.060 : 0.026) * bR * wd_sat(1.0 - rn / reach);
        float dist = abs(da + (wd_noise(uv, vec2(36.0, 36.0)) - 0.5) * 0.25) * length(q);
        crack = max(crack, (1.0 - smoothstep(wide * 0.4, wide + 0.004, dist)) * step(rn, reach));
    }
    float z = best - (1.0 - be) * 0.25;
    float tilt = dot(bd / bR, wd_hash2(bid + 3.0) - 0.5);
    float saw = wd_noise(uv + vec2(uv.y, 0.0), vec2(70.0, 9.0));
    float h = z + tilt * 0.16 + sqrt(wd_sat((1.0 - be) / 0.14)) * 0.10 - 0.05;
    h += (0.5 - late) * 0.045 + (saw - 0.5) * 0.045 + (wd_fbm(uv, vec2(22.0, 22.0)) - 0.5) * 0.06;
    h -= crack * 0.28;
    vec3 base = wd_pick(wd_hash(bid + 6.0), vec3(0.70, 0.45, 0.27), vec3(0.62, 0.36, 0.22), vec3(0.74, 0.53, 0.33),
                        vec3(0.55, 0.37, 0.26), vec3(0.66, 0.39, 0.23));
    vec3 c = base * mix(vec3(1.0), vec3(0.48, 0.38, 0.34), late * 0.85) * (0.80 + 0.36 * band);
    c *= 0.84 + 0.32 * wd_fbm(uv + 0.23, vec2(15.0, 15.0));
    float heartwood = 1.0 - smoothstep(0.30, 0.55, length(q) / bR + (grit - 0.5) * 0.15);
    c *= mix(vec3(1.0), vec3(0.83, 0.67, 0.58), heartwood);
    c *= 0.86 + 0.20 * saw + 0.14 * (wd_noise(uv, vec2(180.0, 180.0)) - 0.5);
    c = mix(c, vec3(dot(c, vec3(0.35, 0.45, 0.2))) * vec3(1.0, 0.97, 0.93), smoothstep(0.5, 0.75, wd_fbm(uv + 0.8, vec2(5.0, 5.0))) * 0.55);
    c = mix(c, vec3(0.20, 0.11, 0.07), crack * 0.9);
    c = mix(c, vec3(0.30, 0.17, 0.11), (1.0 - smoothstep(0.0, 0.02, length(q) / bR - 0.03)) * 0.8);
    float furrow = wd_noise(uv, vec2(64.0, 64.0));
    vec3 skin = mix(vec3(0.22, 0.13, 0.10), vec3(0.50, 0.33, 0.22), furrow);
    float cambium = smoothstep(1.0 - barkw - 0.06, 1.0 - barkw - 0.02, be) * (1.0 - bark);
    c = mix(c, c * 1.15 + 0.03, cambium);
    c = mix(c, skin, bark);
    h += bark * (furrow - 0.4) * 0.09;
    o.h = wd_sat(h);
    o.c = c;
    o.r = mix(0.78 + 0.14 * saw, 0.93, bark);
    return o;
}
"""


def wood(g, name, code, normal_strength):
    """One custom shader node with outputs height, colour, roughness."""
    node = g.node("shader")
    g.nodes[-1]["shader_model"] = {
        "name": "wd_" + name, "code": "", "instance": "", "global": COMMON + code,
        "inputs": [], "parameters": [],
        "outputs": [{"type": "f", "f": "wd_%s($uv).h" % name},
                    {"type": "rgb", "rgb": "wd_%s($uv).c" % name},
                    {"type": "f", "f": "wd_%s($uv).r" % name}],
    }
    g.material(node, node, roughness=node, normal_strength=normal_strength, depth_scale=0.5)
    for c in g.connections:  # pick the right output of the shader node for each map
        if c["from"] == node and c["to"] == "Material":
            c["from_port"] = {0: 1, 2: 2, 6: 0}[c["to_port"]]


def _recipe(name, code, normal_strength):
    return lambda g: wood(g, name, code, normal_strength)


MATERIALS = {
    "weathered_planks": Material(
        _recipe("planks", PLANKS, 1.0), 2.0, 0.045, "wood",
        ("stillmere", "cedar_deep", "hollow_plains", "narrows"),
        "Assi larghe e stagionate con fessure, nodi e teste di chiodo, per pareti, porte e staccionate"),
    "pier_decking": Material(
        _recipe("deck", DECK, 1.0), 2.0, 0.045, "wood",
        ("stillmere", "narrows", "floe", "eight_vales"),
        "Tavolato bagnato per pontili, passerelle e palafitte, con pozze lucide e alghe nelle fughe"),
    "timber_beams": Material(
        _recipe("beams", BEAMS, 0.9), 1.8, 0.07, "wood",
        ("stillmere", "hollow_plains", "cedar_deep", "scrivenhold"),
        "Travi squadrate a colpi d'ascia, con crepe, nodi e pioli, chiuse da argilla"),
    "log_wall": Material(
        _recipe("logs", LOGS, 0.9), 2.1, 0.13, "wood",
        ("cedar_deep", "floe", "narrows"),
        "Parete di tronchi tondi sovrapposti, con resti di corteccia, muschio e argilla nelle fughe"),
    "conifer_bark": Material(
        _recipe("bark", BARK, 1.0), 1.2, 0.07, "wood",
        ("cedar_deep", "stillmere", "narrows"),
        "Corteccia di conifera a solchi profondi, per tronchi giganti e radici", saturation=0.8),
    "carved_painted_panel": Material(
        _recipe("panel", PANEL, 1.0), 1.6, 0.045, "wood",
        ("eight_vales", "scrivenhold", "stillmere"),
        "Pannelli di legno intagliati e dipinti, con la vernice consumata sui rilievi", cavity=0.6),
    "log_ends": Material(
        _recipe("ends", ENDS, 0.9), 1.6, 0.10, "wood",
        ("cedar_deep", "hollow_plains", "stillmere", "floe"),
        "Catasta di legna vista di testa: anelli, spacchi radiali e corteccia"),
}
