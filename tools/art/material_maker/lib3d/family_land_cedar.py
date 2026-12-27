"""Cedar Deep (deep conifer gorge): the four grounds and two rock surfaces of the approved board
cedar-deep-1-rocce-terreni.jpg.

Each surface is one custom shader node inside the Material Maker graph (as in family_roof.py).
Elements (needle sprays, cones, ferns, stones) are scattered on jittered wrapping cells and piled
by height: the highest one wins the pixel, so colour, relief and overlaps always agree.
"""
from common import Material

LIB = """
struct cd_S { vec3 c; float h; float r; };
const float cd_PI = 3.14159265;
float cd_ink = 0.42;   // darkness of the outline of a blade, 1 = none
float cd_h(vec2 p, float s) { return fract(sin(dot(p + s * 7.31, vec2(127.1, 311.7))) * 43758.5453); }
float cd_n(vec2 uv, vec2 f, float s) {
    vec2 p = uv * f; vec2 i = floor(p); vec2 t = fract(p); t = t * t * (3.0 - 2.0 * t);
    float a = cd_h(mod(i, f), s), b = cd_h(mod(i + vec2(1.0, 0.0), f), s);
    float c = cd_h(mod(i + vec2(0.0, 1.0), f), s), d = cd_h(mod(i + vec2(1.0, 1.0), f), s);
    return mix(mix(a, b, t.x), mix(c, d, t.x), t.y);
}
float cd_f(vec2 uv, vec2 f, float s) {
    return (cd_n(uv, f, s) + 0.5 * cd_n(uv, f * 2.0, s + 1.0) + 0.25 * cd_n(uv, f * 4.0, s + 2.0)
            + 0.125 * cd_n(uv, f * 8.0, s + 3.0)) / 1.875;
}
vec2 cd_rot(vec2 p, float a) { float c = cos(a), s = sin(a); return vec2(c * p.x + s * p.y, c * p.y - s * p.x); }
vec3 cd_x(int v) { return vec3(float((v >> 16) & 255), float((v >> 8) & 255), float(v & 255)) / 255.0; }
vec3 cd_3(float t, vec3 a, vec3 b, vec3 c) { return t < 0.5 ? mix(a, b, t * 2.0) : mix(b, c, t * 2.0 - 1.0); }
void cd_put(inout cd_S s, float h, vec3 c, float r) { if (h > s.h) { s.h = h; s.c = c; s.r = r; } }

// A spray of `n` pointed blades that open from one root. p in cells, half = half its length.
void cd_spray(inout cd_S s, vec2 p, float ang, float hl, float w, int n, float open, vec2 id, float seed,
              float base, float amp, vec3 dark, vec3 mid, vec3 light) {
    if (dot(p, p) > hl * hl * 1.7) return;
    p = cd_rot(p, ang);
    p.x += hl;
    for (int i = 0; i < n; i++) {
        float k = float(i), r1 = cd_h(id + k * 3.0, seed), r2 = cd_h(id + k * 5.0, seed + 1.0);
        float a = ((k + 0.5) / float(n) - 0.5) * open + (r1 - 0.5) * open * 0.45;
        float len = 2.0 * hl * (0.55 + 0.45 * r2);
        vec2 q = cd_rot(p - vec2(hl * 0.35 * cd_h(id + k, seed + 2.0), (r2 - 0.5) * w * 3.0), a);
        float t = q.x / len;
        if (t <= 0.0 || t >= 1.0) continue;
        q.y += (r1 - 0.5) * 0.5 * len * t * t;
        float ww = w * (0.75 + 0.5 * r1) * pow(sin(cd_PI * pow(t, 0.75)), 0.75);
        float d = abs(q.y) / ww;
        if (d >= 1.0) continue;
        float ridge = 1.0 - smoothstep(0.0, 0.45, abs(q.y / ww + 0.15));
        vec3 c = cd_3(clamp(r2 * 0.65 + t * 0.35, 0.0, 1.0), dark, mid, light);
        c = mix(c, light, ridge * 0.5 * smoothstep(0.1, 0.6, t));
        c *= mix(1.0, cd_ink, smoothstep(0.55, 1.0, d)) * (0.55 + 0.45 * smoothstep(0.0, 0.4, t));
        cd_put(s, base + amp * (sqrt(1.0 - d * d) * 0.7 + r1 * 0.35) * (0.7 + 0.3 * sin(cd_PI * t)), c, 0.80);
    }
}

// Cone: an egg covered by overlapping scales. p in units of its half length.
void cd_cone(inout cd_S s, vec2 p, float ang, vec2 id, float base, float amp) {
    p = cd_rot(p, ang);
    if (abs(p.x) >= 1.0) return;
    float R = 0.66 * sqrt(1.0 - p.x * p.x) * (1.0 - 0.22 * p.x);
    float e = abs(p.y) / R;
    if (e >= 1.0) return;
    float v = asin(p.y / R) / cd_PI * 5.0, u = p.x * 3.9;
    vec3 c = cd_x(0x2A1208);
    float hs = 0.0;
    for (int j = -2; j <= 2; j++) {           // the scale nearer the base covers the next one
        float k = floor(u) + float(j);
        float off = mod(k, 2.0) * 0.5;
        float m = floor(v - off) + 0.5 + off;
        vec2 q = vec2((u - k) / 1.35, (v - m) * 1.75);
        float d = length(q * vec2(q.x > 0.0 ? 1.0 : 0.6, 1.0));
        if (d < 1.0) {
            float tip = smoothstep(-0.3, 0.75, q.x);
            float r = cd_h(vec2(k, m) + id, 5.0);
            c = cd_3(clamp(tip * 1.0 + r * 0.3 - 0.2, 0.0, 1.0), cd_x(0x5A260C), cd_x(0xBC6C24), cd_x(0xFFC860));
            c *= mix(1.0, 0.30, smoothstep(0.74, 0.98, d));
            hs = 0.35 + 0.65 * tip * (1.0 - d * d * 0.5);
            break;
        }
    }
    float dome = sqrt(1.0 - e * e);
    cd_put(s, base + amp * (dome * 0.78 + hs * 0.22 * (0.4 + 0.6 * dome)), c * (0.45 + 0.55 * smoothstep(0.0, 0.5, dome)), 0.62);
}

// Rounded stone with a few flattened faces: returns its height 0..1 (0 = outside). p in radii.
float cd_stone(vec2 p, vec2 id, float seed) {
    float a = atan(p.y, p.x), r = length(p);
    float R = 0.86 + 0.09 * sin(2.0 * a + 6.3 * cd_h(id, seed)) + 0.06 * sin(3.0 * a + 6.3 * cd_h(id, seed + 1.0))
              + 0.025 * sin(7.0 * a + 6.3 * cd_h(id, seed + 2.0));
    if (r >= R) return 0.0;
    float d = r / R, h = sqrt(1.0 - pow(d, 3.0));
    for (int i = 0; i < 4; i++) {
        float t = 6.283 * (float(i) + cd_h(id + float(i), seed + 3.0)) / 4.0;
        h = min(h, 1.12 + 0.2 * cd_h(id + float(i), seed + 4.0) - 0.62 * dot(p, vec2(cos(t), sin(t))) - 0.22);
    }
    return max(h, 0.02);
}

// Fern frond from the origin along +x: slanted leaflets on both sides of a curved stem.
void cd_frond(inout cd_S s, vec2 q, float len, float bend, float r, float base, float amp, vec3 dark, vec3 light) {
    float t = q.x / len;
    if (t <= 0.0 || t >= 1.0) return;
    q.y += bend * len * t * t;
    float y = abs(q.y), w = len * 0.36 * pow(1.0 - t, 0.7) * smoothstep(0.0, 0.22, t + 0.04);
    if (y >= w) return;
    float yy = y / w, u = (q.x - y * 0.55) / len * 8.0 + (q.y > 0.0 ? 0.35 : 0.0);
    float f = abs(fract(u) - 0.5) * 2.0, e = 0.92 * sqrt(max(0.0, 1.0 - yy * yy));
    float stem = 1.0 - smoothstep(0.0, 0.10, yy);
    if (f > e && stem <= 0.0) return;
    float lf = clamp(1.0 - f / max(e, 0.01), 0.0, 1.0);
    vec3 c = mix(dark, light, clamp(0.15 + 0.55 * sqrt(lf) + 0.35 * r + 0.1 * cd_h(vec2(floor(u), r * 90.0), 3.0) - 0.15 * yy, 0.0, 1.0));
    c = mix(c, light * 1.15, stem * 0.6) * (0.5 + 0.5 * smoothstep(0.0, 0.3, max(lf, stem)));
    cd_put(s, base + amp * (0.55 * sqrt(max(lf, stem)) + 0.45 * sin(cd_PI * min(t + 0.25, 1.0))) , c, 0.72);
}
"""


def each(n, seed, body, density=1.0, jitter=1.0, reach=1):
    """GLSL loop over the wrapping cells around the pixel. The body sees `q` (offset from the
    element, in cells), `id`, `at` (uv of the element) and `r` (four randoms of the element)."""
    return """
    for (int jy = -%(k)d; jy <= %(k)d; jy++) for (int jx = -%(k)d; jx <= %(k)d; jx++) {
        const float N = %(n).1f, SEED = %(s).1f;
        vec2 cell = floor(uv * N) + vec2(float(jx), float(jy)), id = mod(cell, N);
        if (cd_h(id, SEED + 9.0) >= %(d).3f) continue;
        vec2 at = cell + 0.5 + (vec2(cd_h(id, SEED), cd_h(id, SEED + 1.0)) - 0.5) * %(j).2f;
        vec2 q = uv * N - at;
        at = fract(at / N);
        vec4 r = vec4(cd_h(id, SEED + 2.0), cd_h(id, SEED + 3.0), cd_h(id, SEED + 4.0), cd_h(id, SEED + 5.0));
        %(b)s
    }
""" % dict(k=reach, n=n, s=seed, d=density, j=jitter, b=body)


def surface(helpers, body, gain=(1, 1, 1), ink=0.42, normal_strength=1.0, depth_scale=0.6):
    """A recipe from GLSL: `body` fills the cd_S `s`; `gain` trims the mean colour to the board."""
    def recipe(g):
        fn = "cd_" + g.name
        code = helpers + "\ncd_S %s_all(vec2 uv) {\n    uv = fract(uv);\n    cd_S s = cd_S(vec3(0.0), 0.0, 0.9);\n    cd_ink = %.2f;\n" % (fn, ink)
        code += body + "\n    s.c *= vec3(%.3f, %.3f, %.3f);\n    return s;\n}\n" % tuple(gain)
        for t, k in (("vec3", "c"), ("float", "h"), ("float", "r")):
            code += "%s %s_%s(vec2 uv) { return clamp(%s_all(uv).%s, 0.0, 1.0); }\n" % (t, fn, k, fn, k)
        node = g.node("shader")
        g.nodes[-1]["shader_model"] = {
            "code": "", "instance": "", "inputs": [], "parameters": [], "name": g.name,
            "global": (LIB + code).split("\n"),
            "outputs": [{"rgb": "%s_c($uv)" % fn, "type": "rgb"},
                        {"f": "%s_h($uv)" % fn, "type": "f"},
                        {"f": "%s_r($uv)" % fn, "type": "f"}],
        }
        albedo = g.link(node, g.node("blend", blend_type=0, amount=1.0), 0, 0)
        height = g.link(node, g.node("math", op=0, default_in1=0.0, default_in2=0.0, clamp=True), 1, 0)
        rough = g.link(node, g.node("math", op=0, default_in1=0.0, default_in2=0.0, clamp=True), 2, 0)
        g.material(albedo, height, roughness=rough, normal_strength=normal_strength, depth_scale=depth_scale)
    return recipe


# 1. Rust needle carpet: sprays of long pointed blades in swirling drifts, golden cones.
NEEDLES = """
    float low = cd_f(uv, vec2(3.0), 1.0), mid = cd_f(uv, vec2(7.0), 5.0), fine = cd_f(uv, vec2(60.0), 9.0);
    float lit = smoothstep(0.36, 0.66, mid);          // golden drifts and dark hollows
    s.h = 0.05 + 0.20 * low + 0.05 * fine;
    s.c = mix(cd_x(0x32150F), cd_x(0x6A3216), 0.5 * fine + 0.5 * lit);
    s.c = mix(s.c, cd_x(0x38243A), smoothstep(0.55, 0.7, cd_f(uv, vec2(5.0), 21.0)) * 0.6);
""" + "".join(each(n, seed, """
        float z = 0.20 * cd_f(at, vec2(3.0), 1.0), gold = smoothstep(0.36, 0.66, cd_f(at, vec2(7.0), 5.0));
        float ang = (cd_f(at, vec2(4.0), 31.0) - 0.5) * 3.0 + (r.x - 0.5) * 1.7 + (r.y > 0.5 ? cd_PI : 0.0);
        if (r.z > %s + gold * 0.5) continue;
        vec3 a = mix(cd_x(%s), cd_x(%s), gold), b = mix(cd_x(%s), cd_x(%s), gold), c = mix(cd_x(%s), cd_x(%s), gold);
        cd_spray(s, q, ang, %.2f * (0.75 + 0.35 * r.w), %.3f, 6, 0.85, id, SEED + 20.0, z + %.2f + 0.10 * r.z, 0.11, a, b, c);
""" % args) for n, seed, args in (
    (40.0, 40, ("1.0", "0x4A1C0E", "0x5E260E", "0x7A3214", "0x9A4A18", "0xA04A1C", "0xC46C26", 0.98, 0.112, 0.10)),
    (34.0, 60, ("0.8", "0x5E240E", "0x7A3410", "0x9C4216", "0xC2641E", "0xC46426", "0xEE9E3E", 0.94, 0.100, 0.18)),
    (27.0, 80, ("0.42", "0x7A3010", "0x984412", "0xB4541C", "0xDA8028", "0xD67C30", "0xFFC058", 0.84, 0.080, 0.27)),
)) + each(5.0, 100, """
        float size = 0.13 + 0.17 * r.x * r.x;
        cd_cone(s, q / size, 6.283 * r.y, id, 0.36, 0.30 + 1.0 * size);
""", density=0.62) + each(14.0, 120, """
        cd_cone(s, q / 0.17, 6.283 * r.y, id, 0.34, 0.24);
""", density=0.09) + each(30.0, 130, """
        float ok = smoothstep(0.64, 0.70, cd_f(at, vec2(5.0), 140.0));
        if (r.z > ok) continue;
        cd_spray(s, q, 6.283 * r.x, 0.60, 0.085, 4, 1.3, id, 131.0, 0.42, 0.12, cd_x(0x2E3A14), cd_x(0x5C6A20), cd_x(0x94983A));
""")

# 2. Deep forest moss: cushions of short tufts, ferns, grey-violet stones, a few red needles.
MOSS_BED = """
float cd_cush(vec2 uv) {
    float best = 0.0;
    uv += (vec2(cd_n(uv, vec2(18.0), 3.0), cd_n(uv, vec2(18.0), 4.0)) - 0.5) * 0.03;
    for (int jy = -1; jy <= 1; jy++) for (int jx = -1; jx <= 1; jx++) {
        vec2 c = floor(uv * 9.0) + vec2(float(jx), float(jy)), id = mod(c, 9.0);
        vec2 q = uv * 9.0 - c - vec2(cd_h(id, 1.0), cd_h(id, 2.0));
        float R = 0.45 + 0.5 * cd_h(id, 3.0);
        best = max(best, sqrt(max(0.0, 1.0 - dot(q, q) / (R * R))) * (0.45 + 0.55 * R));
    }
    return best;
}
"""
MOSS = """
    float low = cd_f(uv, vec2(3.0), 1.0), mid = cd_f(uv, vec2(8.0), 5.0), fine = cd_f(uv, vec2(70.0), 9.0);
    float cu = cd_cush(uv);
    float bare = smoothstep(0.50, 0.57, cd_f(uv, vec2(5.0), 25.0)) * (1.0 - smoothstep(0.2, 0.5, cu));
    s.h = 0.06 + 0.14 * low + 0.24 * cu + 0.05 * fine;
    s.c = mix(cd_x(0x1C2210), cd_x(0x3A4218), 0.6 * cu + 0.5 * fine);
    s.c = mix(s.c, mix(cd_x(0x3A2418), cd_x(0x5E3C22), fine), bare);
""" + "".join(each(n, seed, """
        float cu2 = cd_cush(at), tone = cd_f(at, vec2(8.0), 5.0), lo = cd_f(at, vec2(3.0), 1.0);
        if (cd_f(at, vec2(5.0), 25.0) > 0.52 && cu2 < 0.45 && r.z > 0.22) continue;
        float up = clamp(cu2 * 0.95 + (tone - 0.5) * 2.6 - 0.02, 0.0, 1.0);
        vec3 a = mix(cd_x(0x1C2812), cd_x(0x3C4416), up), b = mix(cd_x(0x34441C), cd_x(0x6A6C20), up);
        vec3 c = mix(cd_x(0x4C5E28), cd_x(0xA49C38), up);
        cd_spray(s, q, 6.283 * r.x, %.2f * (0.7 + 0.5 * r.y), %.3f, 5, 2.2, id, SEED + 20.0,
                 0.07 + 0.14 * lo + 0.24 * cu2 + 0.07 * r.z, %.2f, a, b, c);
""" % args) for n, seed, args in ((96.0, 40, (0.80, 0.21, 0.05)), (72.0, 60, (0.66, 0.15, 0.06)))) + each(13.0, 80, """
        float R = 0.12 + 0.24 * r.x * r.x;
        float st = cd_stone(cd_rot(q, r.y * 6.283) / R * vec2(0.85, 1.12), id, 81.0);
        if (st > 0.0) {
            vec3 c = cd_3(r.z, cd_x(0x5E5A60), cd_x(0x8A8284), cd_x(0xA08E7C));
            c *= (0.70 + 0.45 * cd_f(uv, vec2(40.0), 88.0)) * (0.45 + 0.55 * smoothstep(0.1, 0.5, st));
            c = mix(c, cd_x(0x54601E), smoothstep(0.58, 0.68, cd_f(uv, vec2(22.0), 90.0)) * 0.6);
            cd_put(s, 0.20 + 0.30 * cd_f(at, vec2(3.0), 1.0) + (0.12 + 0.40 * R) * st, c, 0.66);
        }
""", density=0.42) + each(26.0, 100, """
        if (cd_f(at, vec2(6.0), 110.0) < 0.57) continue;
        cd_spray(s, q, 6.283 * r.x, 0.75 * (0.7 + 0.4 * r.y), 0.060, 4, 1.1, id, 101.0, 0.42 + 0.06 * r.z, 0.05,
                 cd_x(0x5A2412), cd_x(0x98482A), cd_x(0xBC6A3C));
""", density=0.7) + each(8.0, 120, """
        float turn = 6.283 * r.x;
        int n = 2 + int(r.y * 3.9);
        for (int i = 0; i < n; i++) {
            float k = float(i), a = cd_h(id + k, 122.0), b = cd_h(id + k, 123.0);
            cd_frond(s, cd_rot(q, turn + k * 0.85 + (a - 0.5) * 0.9), (0.30 + 0.45 * b) * (0.55 + 0.45 * r.z), (a - 0.5) * 1.3,
                     b, 0.42 + 0.03 * k, 0.24, cd_x(0x12301E), cd_x(0x5E8E44));
        }
""", density=0.66)

# 3. Beaten forest path: smoothed brown earth, small dents, half-buried pebbles, stray needles.
PATH = """
    vec2 w = uv + (vec2(cd_f(uv, vec2(4.0), 1.0), cd_f(uv, vec2(5.0), 3.0)) - 0.5) * vec2(0.05, 0.05);
    float low = cd_f(uv, vec2(2.0, 3.0), 11.0), str = cd_f(w, vec2(9.0, 26.0), 15.0);
    float dab = cd_f(w, vec2(26.0, 60.0), 19.0), grain = cd_f(uv, vec2(150.0), 23.0);
    float edge = smoothstep(0.46, 0.60, cd_f(uv, vec2(3.0), 40.0));       // littered, darker margins
    s.h = 0.28 + 0.14 * low + 0.08 * str + 0.09 * dab + 0.02 * grain;
    float dent = smoothstep(0.56, 0.70, cd_f(w, vec2(22.0, 56.0), 27.0));
    s.h -= 0.05 * dent;
    s.c = cd_3(clamp(0.5 + (str - 0.5) * 1.5 + (dab - 0.5) * 1.0 + (low - 0.5) * 0.8, 0.0, 1.0),
               cd_x(0x54301A), cd_x(0x7E4C28), cd_x(0xA06C3C));
    s.c = mix(s.c, cd_x(0x3C2216), 0.55 * dent + 0.40 * edge);
    s.c *= 0.88 + 0.24 * grain;
""" + "".join(each(n, seed, """
        float R = %.2f * (0.45 + 0.55 * r.x);
        float st = cd_stone(cd_rot(q, (r.y - 0.5) * 1.6) / R * vec2(0.8, 1.25), id, SEED + 11.0);
        if (st > 0.0) {
            vec3 c = r.z < %.2f ? mix(cd_x(0x6E4224), cd_x(0x9A6636), r.w) : mix(cd_x(0x6A5648), cd_x(0x947656), r.w);
            c *= (0.72 + 0.45 * cd_f(uv, vec2(50.0), 88.0)) * (0.5 + 0.5 * smoothstep(0.15, 0.55, st));
            cd_put(s, 0.30 + 0.18 * cd_f(at, vec2(2.0, 3.0), 11.0) + %.2f * st, c, 0.74);
        }
""" % args, density=dens) for n, seed, dens, args in (
    (52.0, 60, 0.50, (0.40, 0.75, 0.08)), (17.0, 80, 0.24, (0.30, 0.35, 0.17)))) + "".join(each(n, seed, """
        float lit = smoothstep(0.46, 0.60, cd_f(at, vec2(3.0), 40.0));
        if (r.z > %s + lit * 0.75) continue;
        cd_spray(s, q, (r.x - 0.5) * 3.0 + (r.y > 0.5 ? cd_PI : 0.0), 0.80 * (0.7 + 0.4 * r.w), 0.105, %d, 0.9, id, SEED + 20.0,
                 0.42 + 0.08 * r.y, 0.07, cd_x(0x4C2612), cd_x(0x7E4422), cd_x(0xB06A38));
""" % args) for n, seed, args in ((46.0, 100, ("0.26", 2)), (40.0, 120, ("0.07", 4))))

# 4. Shallow stream along U: violet pebbles under blue water, dry-topped ochre stones, foam, glints.
CREEK = """
    vec2 w = uv + (vec2(cd_f(uv, vec2(4.0), 1.0), cd_f(uv, vec2(3.0, 6.0), 3.0)) - 0.5) * vec2(0.05, 0.07);
    float deep = smoothstep(0.42, 0.62, cd_f(w, vec2(2.0, 3.0), 11.0));
    float swell = cd_f(w, vec2(5.0, 16.0), 15.0);
    float foamy = smoothstep(0.40, 0.54, cd_f(w, vec2(2.0, 6.0), 31.0));
    // the bed seen through the water
    cd_S b = cd_S(mix(cd_x(0x7E5E54), cd_x(0x5A5078), cd_f(uv, vec2(6.0), 18.0)), 0.0, 0.0);
""" + "".join(each(n, seed, """
        float R = %.2f * (0.6 + 0.4 * r.x);
        float st = cd_stone(cd_rot(uv * N - (uv * N - q) + (vec2(cd_n(uv, vec2(24.0), 5.0), cd_n(uv, vec2(24.0), 6.0)) - 0.5) * 0.12, r.y * 6.283) / R * vec2(0.85, 1.1), id, SEED + 11.0);
        if (st > 0.0) {
            vec3 c = cd_3(r.z, cd_x(0x544E78), cd_x(0x8A7888), cd_x(0xBC8658));
            c *= (0.80 + 0.35 * cd_f(uv, vec2(30.0), 88.0)) * (0.55 + 0.45 * smoothstep(0.15, 0.95, st));
            cd_put(b, %.2f + 0.3 * r.w + 0.3 * st, c, 0.0);
        }
""" % args, density=dens) for n, seed, dens, args in (
    (26.0, 40, 0.9, (0.62, 0.1)), (13.0, 60, 0.7, (0.52, 0.4)))) + """
    vec3 water = mix(cd_x(0x5E68A8), cd_x(0x2C3E80), clamp(deep * 0.8 + (swell - 0.5) * 1.1, 0.0, 1.0));
    s.c = mix(b.c, water, mix(0.14, 0.68, deep));
    // brush strokes of the current: lighter blue and violet, amber light, then white crests
    float dab = cd_f(w, vec2(12.0, 60.0), 19.0), dab2 = cd_f(w + 0.37, vec2(16.0, 80.0), 23.0);
    s.c = mix(s.c, cd_x(0x6F86C8), smoothstep(0.52, 0.66, dab) * 0.55);
    s.c = mix(s.c, cd_x(0x7A5E9C), smoothstep(0.54, 0.66, dab2) * 0.45);
    float foam = 0.0, glint = 0.0;
""" + "".join(each(n, seed, """
        float where = %s;
        if (r.z > where) continue;
        float hl = %.2f * (0.4 + 0.6 * r.x), k = clamp(q.x / hl, -1.0, 1.0);
        float y = q.y + 0.16 * (cd_n(uv, vec2(30.0), 53.0) - 0.5) + (r.y - 0.5) * 0.35 * q.x + 0.035 * sin(k * 4.0 + r.w * 6.3) + 0.10 * (cd_n(uv, vec2(70.0), 54.0) - 0.5);
        float wd = %.3f * (1.0 - k * k) * (1.9 * smoothstep(0.25, 0.75, cd_n(uv, vec2(36.0, 110.0), 57.0)));
        %s = max(%s, (1.0 - smoothstep(wd * 0.6, wd + 0.004, abs(y))) * step(abs(q.x), hl) * (0.55 + 0.45 * r.w));
""" % args) for n, seed, args in (
    (11.0, 160, ("smoothstep(0.50, 0.66, cd_f(at, vec2(2.0, 3.0), 49.0)) * 0.9", 1.45, 0.060, "glint", "glint")),
    (18.0, 180, ("smoothstep(0.48, 0.62, cd_f(at, vec2(2.0, 3.0), 49.0)) * 0.9", 1.40, 0.060, "glint", "glint")),
    (12.0, 200, ("0.10 + smoothstep(0.46, 0.62, cd_f(at, vec2(2.0, 5.0), 31.0))", 1.45, 0.050, "foam", "foam")),
    (22.0, 220, ("0.25 + smoothstep(0.46, 0.60, cd_f(at, vec2(2.0, 5.0), 31.0))", 1.30, 0.055, "foam", "foam")))) + """
    s.c = mix(s.c, mix(cd_x(0xB87840), cd_x(0xF0B860), dab), glint * 0.80);
    s.h = 0.30 + 0.12 * swell + 0.02 * foam;
    s.r = mix(0.10, 0.45, foam);
    float ring = 0.0;
    cd_S t = cd_S(vec3(0.0), 0.0, 0.0);
""" + "".join(each(n, seed, """
        if (cd_f(at, vec2(2.0, 3.0), 11.0) > %s) continue;
        float R = %.2f * (0.5 + 0.5 * r.x);
        vec2 p = cd_rot(q, (r.y - 0.5) * 1.8) / R * vec2(0.82, 1.15);
        float st = cd_stone(p, id, SEED + 11.0);
        float gap = 0.05 + 0.16 * cd_n(uv, vec2(40.0), 71.0);
        float o = cd_stone(p / (1.0 + gap), id, SEED + 11.0);
        if (o > 0.0 && st <= 0.0) ring = max(ring, smoothstep(0.42, 0.60, cd_f(uv, vec2(18.0), 73.0) + 0.12 * p.x));
        if (st > 0.0) {
            vec3 c = r.z < 0.6 ? mix(cd_x(0x94642E), cd_x(0xD8A458), r.w) : mix(cd_x(0x6C5A66), cd_x(0x9A7C6A), r.w);
            c = mix(c * vec3(0.55, 0.50, 0.68), c, smoothstep(0.35, 0.95, st + 0.4 * (cd_f(uv, vec2(24.0), 88.0) - 0.5)));
            c *= (0.75 + 0.45 * cd_f(uv, vec2(34.0), 90.0)) * (0.40 + 0.60 * smoothstep(0.05, 0.45, st));
            cd_put(t, 0.38 + %.2f * (0.7 + 0.3 * r.x) * st, c, mix(0.22, 0.6, st));
        }
""" % args, density=dens) for n, seed, dens, args in (
    (22.0, 140, 0.42, ("0.54", 0.40, 0.16)), (14.0, 100, 0.60, ("0.55", 0.40, 0.26)), (7.0, 120, 0.80, ("0.52", 0.40, 0.50)))) + """
    s.c = mix(s.c, cd_x(0xD8D4E4), max(foam * 0.9, ring * 0.7));
    cd_put(s, t.h, t.c, t.r);
"""

# 5. Cleft granite: big tilted faces, warm on the high ones and violet on the low, moss on the ledges.
ROCK_FN = """
// Tilted faces on warped cells: x = height of the face, y = distance from its border, z = random.
vec3 cd_face(vec2 uv, float n, float tilt, float seed) {
    uv += (vec2(cd_f(uv, vec2(5.0), seed), cd_f(uv, vec2(5.0), seed + 4.0)) - 0.5) * 0.10;
    vec2 p = uv * n, ip = floor(p), mr = vec2(0.0), mid = vec2(0.0);
    float best = 9.0, bd = 9.0;
    for (int jy = -1; jy <= 1; jy++) for (int jx = -1; jx <= 1; jx++) {
        vec2 c = ip + vec2(float(jx), float(jy)), id = mod(c, n);
        vec2 r = c + 0.1 + 0.8 * vec2(cd_h(id, seed + 10.0), cd_h(id, seed + 11.0)) - p;
        r = vec2(r.x + 0.35 * r.y, r.y * 0.85);
        float d = dot(r, r);
        if (d < best) { best = d; mr = r; mid = id; }
    }
    for (int jy = -2; jy <= 2; jy++) for (int jx = -2; jx <= 2; jx++) {
        vec2 c = ip + vec2(float(jx), float(jy)), id = mod(c, n);
        vec2 r = c + 0.1 + 0.8 * vec2(cd_h(id, seed + 10.0), cd_h(id, seed + 11.0)) - p;
        r = vec2(r.x + 0.35 * r.y, r.y * 0.85);
        vec2 e = r - mr;
        if (dot(e, e) > 1e-4) bd = min(bd, dot(0.5 * (mr + r), normalize(e)));
    }
    float a = 6.283 * cd_h(mid, seed + 12.0), z = cd_h(mid, seed + 13.0);
    return vec3(z + tilt * dot(mr, vec2(cos(a), sin(a))), bd, cd_h(mid, seed + 14.0));
}
float cd_mossy(vec2 uv, float joint) {
    return cd_f(uv, vec2(7.0), 70.0) + 0.16 * (cd_f(uv, vec2(26.0), 74.0) - 0.5) + 0.19 * joint;
}
"""
ROCK = """
    // blocks with a tilted top and chamfered sides: the crest between the two stays sharp
    vec3 A = cd_face(uv, 4.0, 0.42, 1.0), B = cd_face(uv, 9.0, 0.8, 40.0);
    float top = 0.42 + 0.34 * A.x + 0.07 * B.x, side = 0.06 + (1.7 + 1.6 * B.z) * A.y + 0.10 * (B.x - 0.5);
    float rh = min(top, side), lee = smoothstep(-0.015, 0.015, top - side);     // lee = on a side
    float joint = 1.0 - smoothstep(0.0, 0.20, A.y);
    float fine = cd_f(uv, vec2(90.0), 9.0), brush = cd_f(uv + vec2(0.0, cd_n(uv, vec2(6.0), 3.0) * 0.05), vec2(10.0, 34.0), 13.0);
    float blot = cd_f(uv, vec2(9.0), 17.0);
    float crack = (1.0 - smoothstep(0.002, 0.012 + 0.02 * fine, B.y)) * smoothstep(0.52, 0.60, cd_f(uv, vec2(7.0), 29.0));
    s.h = rh + 0.05 * (brush - 0.5) + 0.03 * (fine - 0.5) - 0.05 * crack;
    float warm = clamp(0.78 - 0.62 * lee + 0.35 * (A.z - 0.5) + 0.35 * (B.z - 0.5) + 0.9 * (blot - 0.5), 0.0, 1.0);
    s.c = cd_3(warm, cd_x(0x4A4260), cd_x(0x84746E), cd_x(0xBA9C74));
    s.c *= (0.72 + 0.56 * brush) * (0.86 + 0.28 * fine);
    float crest = 1.0 - smoothstep(0.0, 0.030 + 0.03 * blot, abs(top - side));
    s.c = mix(s.c, cd_x(0xD8C4A0), crest * 0.55);
    s.c = mix(s.c, cd_x(0x2A2030), max(0.75 * crack, 0.85 * (1.0 - smoothstep(0.01, 0.06, A.y))));
    s.r = 0.78 + 0.12 * fine;
    const float T = 0.65;
    float m = cd_mossy(uv, joint);
    if (m > T) cd_put(s, rh + 0.02 + 0.10 * smoothstep(T, T + 0.07, m), mix(cd_x(0x1C240F), cd_x(0x3C4418), fine), 0.92);
""" + "".join(each(n, seed, """
        if (m < T - 0.05) break;
        float m2 = cd_mossy(at, joint);
        if (m2 < T + 0.005) continue;
        float up = clamp((m2 - T) * 3.0 + (cd_f(at, vec2(8.0), 5.0) - 0.45) * 2.2, 0.0, 1.0);
        cd_spray(s, q, 6.283 * r.x, 0.75 * (0.7 + 0.5 * r.y), %.3f, 5, 2.0, id, SEED + 20.0,
                 rh + 0.03 + 0.10 * smoothstep(T, T + 0.07, m2) + 0.02 * r.z, 0.035,
                 mix(cd_x(0x1C2812), cd_x(0x3A4216), up), mix(cd_x(0x34441C), cd_x(0x666820), up), mix(cd_x(0x4C5C26), cd_x(0x989036), up));
""" % w) for n, seed, w in ((104.0, 100, 0.20), (80.0, 120, 0.15))) + each(20.0, 140, """
        if (cd_f(at, vec2(5.0), 150.0) < 0.60) continue;
        cd_spray(s, q, 2.0 * r.x + (r.w > 0.5 ? cd_PI : 0.0), 0.90 * (0.6 + 0.5 * r.y), 0.050, 3, 0.8, id, 141.0, rh + 0.05 + 0.03 * r.z, 0.04,
                 cd_x(0x5A2412), cd_x(0x98482A), cd_x(0xBC6A3C));
""", density=0.8)

# 6. Red clay bank held by cedar roots: crumbled ledges, sunk stones, branching roots down V.
BANK_FN = """
// One root down V. x0 = where it starts, from/len = the part of V it covers. Returns its rounded
// profile 0..1, the position across it -1..1, and how far it has come out of the soil 0..1.
vec3 cd_root(vec2 uv, float x0, float seed, float from, float len, float width, float drift, float side) {
    float t = fract(uv.y - from) / len;
    if (t >= 1.0) return vec3(0.0);
    float y = fract(uv.y);
    float x = x0 + drift * t * (0.5 + 0.5 * t) + (cd_n(vec2(0.5, y), vec2(3.0, 4.0), seed) - 0.5) * 0.20
              + (cd_n(vec2(0.5, y), vec2(3.0, 11.0), seed + 1.0) - 0.5) * 0.05
              + (cd_n(vec2(0.5, y), vec2(3.0, 29.0), seed + 1.5) - 0.5) * 0.012
              + side * (0.6 * sqrt(t) + 0.4 * t + 0.25 * t * (cd_n(vec2(0.5, y), vec2(3.0, 9.0), seed + abs(side) * 97.0) - 0.5));
    float d = fract(uv.x - x + 0.5) - 0.5;
    float w = width * (0.35 + 0.65 * smoothstep(0.0, 0.22, t)) * pow(1.0 - t, 0.6)
              * (0.70 + 0.60 * cd_n(vec2(0.5, y), vec2(3.0, 13.0), seed + 2.0));
    float k = abs(d) / max(w, 1e-4);
    return k >= 1.0 ? vec3(0.0) : vec3(sqrt(1.0 - k * k), d / w, smoothstep(0.0, side == 0.0 ? 0.25 : 0.03, t) * smoothstep(1.0, 0.9, t));
}
"""


def _roots():
    """Four main roots, each with branches that leave it lower down and wander off sideways."""
    out = "    float big = 0.0; vec3 q0, rt = vec3(0.0);\n"
    line = ("    q0 = cd_root(uv, %.4f, %.1f, %.3f, %.3f, %.4f, %.3f, %.3f);"
            " if (q0.x * %.4f > big) { big = q0.x * %.4f; rt = q0; }\n")
    mains = ((0.10, 0.02, 0.96, 0.036, 0.22), (0.38, 0.47, 0.96, 0.042, -0.20),
             (0.62, 0.80, 0.90, 0.028, 0.26), (0.86, 0.25, 0.96, 0.038, -0.16))
    for i, (x, y, length, w, drift) in enumerate(mains):
        s = 200 + 10 * i
        out += line % (x, s, y, length, w, drift, 0, w, w)
        for k, (at, l, side) in enumerate(((0.16, 0.50, 1), (0.34, 0.46, -1), (0.52, 0.38, 1), (0.66, 0.30, -1))):
            # the branch starts on the axis of its root (same seed, so the same bends)
            start, bw = x + drift * at * (0.5 + 0.5 * at), w * (0.50 - 0.07 * k)
            slope = drift * l / length
            out += line % (start, s, (y + at * length) % 1.0, l, bw, slope, side * (0.17 + 0.03 * ((i + k) % 3)), bw, bw)
    return out


BANK = """
    vec2 w = uv + (vec2(cd_f(uv, vec2(4.0), 1.0), cd_f(uv, vec2(5.0), 5.0)) - 0.5) * vec2(0.08, 0.10);
    w += (vec2(cd_f(uv, vec2(26.0), 7.0), cd_f(uv, vec2(26.0), 8.0)) - 0.5) * 0.030;
    vec3 A = cd_face(w * 1.0, 6.0, 0.8, 1.0);
    float ledge = fract(w.y * 4.0 + 0.8 * (cd_f(uv, vec2(3.0, 2.0), 61.0) - 0.5));
    float shelf = smoothstep(0.0, 0.10, ledge) * (0.35 + 0.65 * ledge);
    float fine = cd_f(uv, vec2(80.0), 9.0), blot = cd_f(uv, vec2(6.0), 17.0), dab = cd_f(w, vec2(30.0, 16.0), 21.0);
    float clod = cd_f(w, vec2(14.0, 9.0), 27.0);
    s.h = 0.04 + 0.24 * shelf + 0.13 * A.x * smoothstep(0.0, 0.16, A.y) + 0.22 * clod + 0.12 * dab + 0.04 * fine;
    s.c = cd_3(clamp(0.48 + 0.35 * (A.z - 0.5) + 1.3 * (blot - 0.5) + 1.3 * (dab - 0.5) + 0.9 * (clod - 0.5), 0.0, 1.0),
               cd_x(0x5A1E12), cd_x(0x90361C), cd_x(0xC46A3A));
    s.c *= (0.82 + 0.36 * fine) * (0.86 + 0.14 * smoothstep(0.0, 0.08, A.y));
    s.c = mix(s.c * vec3(0.50, 0.48, 0.72), s.c, smoothstep(0.0, 0.20, ledge + 0.12 * (dab - 0.5)));
    s.c = mix(s.c, cd_x(0xC87844), smoothstep(0.72, 0.95, ledge) * 0.35);
    s.r = 0.88 + 0.1 * fine;
""" + each(9.0, 80, """
        float R = 0.13 + 0.22 * r.x * r.x;
        float st = cd_stone(cd_rot(q, r.y * 6.283) / R * vec2(0.85, 1.15), id, 81.0);
        if (st > 0.0) {
            vec3 c = cd_3(r.z, cd_x(0x5A3A40), cd_x(0x7C5650), cd_x(0x9C6E52));
            c *= (0.72 + 0.45 * cd_f(uv, vec2(40.0), 88.0)) * (0.45 + 0.55 * smoothstep(0.1, 0.5, st));
            cd_put(s, 0.24 + (0.10 + 0.5 * R) * st + 0.16 * cd_f(at, vec2(14.0, 9.0), 27.0), c, 0.72);
        }
""", density=0.32) + _roots() + """
    if (rt.x > 0.0) {
        float a = asin(clamp(rt.y, -1.0, 1.0));
        float bark = cd_f(vec2(uv.x + a * 0.012, uv.y) + (vec2(cd_f(uv, vec2(7.0, 12.0), 93.0)) - 0.5) * vec2(0.06, 0.0), vec2(90.0, 11.0), 95.0);
        float ringy = cd_f(uv, vec2(16.0, 40.0), 97.0);
        vec3 c = cd_3(clamp(0.5 + 1.7 * (bark - 0.5) + 0.8 * (ringy - 0.5), 0.0, 1.0), cd_x(0x4A2414), cd_x(0x94502C), cd_x(0xD8985A));
        c *= 0.35 + 0.65 * smoothstep(0.10, 0.65, rt.x);
        cd_put(s, 0.12 + 0.26 * rt.z + 0.10 * rt.x + 8.0 * big + 0.10 * (bark - 0.5), c, 0.78);
    }
"""

L = ("cedar_deep",)
MATERIALS = {
    "cedar_needles": Material(surface("", NEEDLES, gain=(0.92, 0.90, 1.0), ink=0.32), 2.4, 0.07, "land_cedar", L,
                              "Tappeto di aghi color ruggine con pigne: il suolo principale del bosco"),
    "cedar_moss": Material(surface(MOSS_BED, MOSS, ink=0.60, gain=(0.94, 0.90, 0.95)), 2.8, 0.12, "land_cedar", L,
                           "Muschio folto con felci, sassi grigio-viola e qualche ago rosso"),
    "cedar_path": Material(surface("", PATH, ink=0.6), 3.2, 0.06, "land_cedar", L,
                           "Sentiero di terra bruna battuta, con ciottoli e aghi sparsi"),
    "cedar_creek": Material(surface("", CREEK, gain=(0.91, 0.96, 0.96)), 4.0, 0.14, "land_cedar", L,
                            "Torrente basso: ciottoli viola sotto l'acqua blu, sassi asciutti, schiuma (scorre lungo U)", cavity=0.35),
    "cedar_cleft_rock": Material(surface(ROCK_FN, ROCK, ink=0.72), 4.0, 0.30, "land_cedar", L,
                                 "Granito a grandi facce spaccate, caldo e viola, con muschio sulle sporgenze"),
    "cedar_root_bank": Material(surface(ROCK_FN + BANK_FN, BANK, gain=(0.83, 0.82, 0.85)), 3.2, 0.20, "land_cedar", L,
                                "Scarpata di argilla rossa trattenuta dalle radici dei cedri (radici lungo V)"),
}
