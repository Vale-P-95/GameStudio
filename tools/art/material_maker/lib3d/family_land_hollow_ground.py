"""Grounds of the Hollow Plains, made after the four swatches of the approved concept board
(hollow-plains-1-rocce-terreni): red cracked earth, windswept gold grass with sage, pale trodden
path, red and cream stone chips.

Each surface is one custom shader node inside the Material Maker graph, as in family_roof. The
scattered elements (blades, chips) are laid back to front, row after row, like brush strokes: the
order depends only on the cell, so the tile stays seamless. Texture top is world up.
"""
from common import Material
from family_roof import LIB

HELPERS = """
vec4 hg_r(vec2 p, float s) {
    vec4 q = fract(vec4(p.xyx + s * 3.17, s + 0.5) * vec4(0.1031, 0.1030, 0.0973, 0.1099));
    q += dot(q, q.wzxy + 33.33);
    return fract((q.xxyz + q.yzzw) * q.zywx);
}
// Moves the lookup by two periodic noises.
vec2 hg_warp(vec2 uv, float f, float amount, float s) {
    return uv + (vec2(rf_f(uv, vec2(f), s), rf_f(uv, vec2(f), s + 5.0)) - 0.5) * amount;
}
// Dried slabs. Some seeds are missing, so sizes differ; every border has its own crack width, from
// none to wide, so cracks also stop half way. Returns x crack 0..1, y distance to the rim (cells),
// z random of the slab, w height of its random tilt. thin: scale of the widths.
vec4 hg_slabs(vec2 uv, float n, float thin, float s) {
    vec2 p = uv * n, ip = floor(p), f = p - ip, mg = vec2(0.0), mr = vec2(0.0);
    float md = 99.0;
    for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
        vec2 g = vec2(float(i), float(j));
        vec4 a = hg_r(mod(ip + g, n), s);
        if (a.z < 0.30) continue;
        vec2 r = g + 0.5 + (a.xy - 0.5) - f;
        float d = dot(r, r);
        if (d < md) { md = d; mr = r; mg = g; }
    }
    vec4 me = hg_r(mod(ip + mg, n), s + 1.0);
    float crack = 0.0, rim = 9.0;
    for (int j = -3; j <= 3; j++) for (int i = -3; i <= 3; i++) {
        vec2 g = mg + vec2(float(i), float(j)), id = mod(ip + g, n);
        vec4 a = hg_r(id, s);
        if (a.z < 0.30 || (i == 0 && j == 0)) continue;
        vec2 r = g + 0.5 + (a.xy - 0.5) - f;
        float d = dot(0.5 * (mr + r), normalize(r - mr));
        if (d > 0.5) continue;
        float k = fract(me.x + hg_r(id, s + 1.0).x);         // same value seen from both sides
        float w = thin * (0.010 + 0.050 * k * k);
        crack = max(crack, (1.0 - smoothstep(w * 0.55, w * 1.25 + 0.006, d)) * smoothstep(0.03, 0.2, k));
        rim = min(rim, d + 0.10 * (1.0 - smoothstep(0.03, 0.2, k)));
    }
    return vec4(crack, rim, me.y, dot(-mr, me.zw - 0.5));
}
// Angular stones. pal: 0 red and cream chips, 1 chips of baked earth, 2 grey and cream pebbles.
// where: share of cells that hold a stone, raised or lowered by the noise of seed s.
void hg_stones(vec2 uv, float n, float size, float var, float s, float where, float clump, float soft,
               int pal, float base, float amp, inout vec3 col, inout float h) {
    vec2 p = uv * n, ip = floor(p), f = p - ip;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
        vec2 g = vec2(float(i), float(j)), id = mod(ip + g, n);
        vec4 a = hg_r(id, s), b = hg_r(id, s + 1.0);
        vec2 c = g + 0.5 + (a.xy - 0.5) * 0.8;
        vec2 q = f - c;
        float r = size * mix(1.0 - var, 1.0, a.z);
        if (dot(q, q) > r * r * 2.6) continue;
        float w = where + (rf_n((ip + c) / n, vec2(4.0), s + 2.0) - 0.5) * clump;
        if (a.w > w) continue;
        float t = pal == 0 ? (b.x - 0.5) * 2.0 : b.x * 6.2832;      // slabs lie across the slope
        q = vec2(cos(t) * q.x + sin(t) * q.y, cos(t) * q.y - sin(t) * q.x);
        q.y *= mix(1.10, 1.85, b.y);
        q += (vec2(rf_n(uv, vec2(n * 5.0), s + 3.0), rf_n(uv, vec2(n * 5.0), s + 4.0)) - 0.5) * r * 0.13;
        float sum = 0.0, top = 1.0 + dot(q, hg_r(id, s + 5.0).xy - 0.5) / r * 0.7, face = 0.5;
        for (int k = 0; k < 6; k++) {
            vec4 e = hg_r(id + vec2(float(k) * 13.0, 5.0), s + 6.0);
            float an = (float(k) + (e.x - 0.5) * 0.8) * 1.0472;
            float d = r * mix(0.60, 1.0, e.y) - dot(q, vec2(cos(an), sin(an)));
            sum += exp(-d / r * soft);
            float up = 0.32 + d / (r * mix(0.12, 0.75, e.z * e.z));
            if (up < top) { top = up; face = e.w; }
        }
        float d = -log(sum) / soft;                       // 0 on the rim, in radii
        float near = smoothstep(-0.42, 0.02, d);
        col *= mix(vec3(1.0), vec3(0.66, 0.56, 0.56), near * near * (pal == 2 ? 0.55 : 0.9));
        float al = smoothstep(0.0, 0.05, d);
        if (al <= 0.0) continue;
        vec3 k;
        if (pal == 0) {
            float red = step(b.z, 0.47);
            k = red > 0.5 ? rf_pick(b.w, rf_hex(0xAC6034), rf_hex(0xC47A42), rf_hex(0xB86C3A), rf_hex(0xDA9A5E))
                          : rf_pick(b.w, rf_hex(0xEEC488), rf_hex(0xFBDDA0), rf_hex(0xFFE6B2), rf_hex(0xF0BA84));
        } else if (pal == 1) {
            k = rf_pick(b.w, rf_hex(0xB4683A), rf_hex(0xCB8650), rf_hex(0xDDA468), rf_hex(0xE4B888));
        } else {
            k = rf_pick(b.w, rf_hex(0xB49A84), rf_hex(0xD8BC92), rf_hex(0xEBD0A0), rf_hex(0xC09468));
        }
        float vein = rf_f(uv + q / n * 0.6, vec2(n * 2.0, n * 5.0), s + 9.0);
        k *= 0.86 + 0.24 * face;                          // every plane its own stroke of value
        k *= 0.84 + 0.32 * vein;
        k = mix(k * vec3(0.55, 0.45, 0.46), k, smoothstep(0.0, 0.13, d));   // sepia outline
        col = mix(col, k, al);
        float dome = soft < 9.0 ? sqrt(clamp(d * 1.7, 0.0, 1.0)) : clamp(top, 0.0, 1.25);
        h = mix(h, base + amp * mix(1.0 - var, 1.0, a.z) * (dome + (vein - 0.5) * 0.10), al);
    }
}
// Wind over the plain: angle of the grass (0 right, negative up) at a point of the tile.
float hg_wind(vec2 uv) { return -0.92 + (rf_f(uv, vec2(3.0), 41.0) - 0.5) * 2.4; }
// Tufts of curved blades combed by the wind. sage: share of blue-grey sprigs, in patches.
void hg_tufts(vec2 uv, float n, float len, float wid, int blades, float s, float where, float clump,
              float sage, float op, float dim, float base, float amp, inout vec3 col, inout float h) {
    vec2 p = uv * n, ip = floor(p), f = p - ip;
    for (int j = -1; j <= 3; j++) for (int i = -3; i <= 2; i++) {
        vec2 g = vec2(float(i), float(j)), id = mod(ip + g, n);
        vec4 a = hg_r(id, s), b = hg_r(id, s + 1.0);
        vec2 c = g + 0.5 + (a.xy - 0.5) * 0.95;
        vec2 q0 = f - c;
        if (dot(q0, q0) > len * len * 1.15) continue;
        vec2 at = fract((ip + c) / n);
        if (a.w > where + (rf_f(at, vec2(4.0), s + 2.0) - 0.5) * clump) continue;
        bool grey = rf_f(at, vec2(4.0), 43.0) + (b.w - 0.5) * 0.30 > 1.0 - sage;
        float ang = hg_wind(at) + (b.x - 0.5) * 0.7 - (grey ? 0.35 : 0.0);
        float L = len * mix(0.62, 1.0, a.z) * (grey ? mix(0.45, 0.72, b.y) : 1.0);
        float fan = grey ? 1.7 : mix(0.7, 1.35, b.y);
        int many = grey ? blades + 18 : blades;
        for (int k = 0; k < many; k++) {
            vec4 e = hg_r(id + vec2(float(k) * 7.0, 3.0), s + 6.0);
            float u = (mod(float(k) * 7.0, float(many)) + e.x) / float(many) - 0.5;
            float an = ang + u * fan;
            vec2 dir = vec2(cos(an), sin(an));
            vec2 q = q0 - vec2(-sin(ang), cos(ang)) * u * len * 0.22 - vec2(e.w - 0.5, e.z - 0.5) * len * 0.12;
            float l = L * mix(0.5, 1.0, e.y);
            float t = dot(q, dir) / l;
            if (t < 0.0 || t > 1.0) continue;
            float bend = (grey ? 0.06 : 0.24) + (e.z - 0.4) * (grey ? 0.85 : 0.42);
            float y = dot(q, vec2(-dir.y, dir.x)) - bend * t * t * l;
            y /= sqrt(1.0 + 4.0 * bend * bend * t * t);
            float w = wid * mix(0.7, 1.2, e.w) * (grey ? 0.50 * pow(sin(3.1416 * pow(t, 0.62)), 0.9) + 0.08
                                                       : pow(1.0 - t, 0.62) * (0.55 + 0.45 * smoothstep(0.0, 0.3, t)));
            float d = abs(y);
            col *= 1.0 - 0.055 * (1.0 - smoothstep(w, w * 2.6 + wid * 0.6, d)) * smoothstep(0.0, 0.2, t) * (1.0 - t);
            float al = (1.0 - smoothstep(w * 0.75, w * 1.05 + 0.002, d)) * op;
            if (al <= 0.0) continue;
            vec3 c0 = grey ? rf_pick(e.x, rf_hex(0x86887C), rf_hex(0xA2A594), rf_hex(0x96968A), rf_hex(0xCCCAB0))
                           : rf_pick(e.x, rf_hex(0xC68A38), rf_hex(0xE2A54A), rf_hex(0xF2BC5C), rf_hex(0xFFD884));
            c0 *= dim * (0.92 + 0.16 * b.z);
            c0 *= mix(vec3(0.72, 0.64, 0.56), vec3(1.05), smoothstep(0.0, 0.45, t));
            c0 *= 1.0 + 0.10 * sign(y) * smoothstep(0.1, 0.4, d / max(w, 0.0001));
            c0 *= 1.0 - 0.12 * smoothstep(0.55, 0.95, d / max(w, 0.0001));
            col = mix(col, c0, al);
            float arch = sin(3.1416 * mix(0.12, 0.86, t));
            h = mix(h, base + amp * (arch * mix(0.6, 1.0, a.z) * (0.72 + 0.28 * e.y)
                                     + 0.05 * (1.0 - d / max(w, 0.0001))), al);
        }
    }
}
"""


def surface(body, gain, normal_strength=1.0, depth_scale=0.6):
    """A recipe from GLSL: `body` fills col, h and rough; gain trims the mean colour to the board."""
    def recipe(g):
        fn = "hg_" + g.name
        code = "void %s_all(vec2 uv, out vec3 col, out float h, out float rough) {\n%s\n    col *= vec3(%.3f, %.3f, %.3f);\n}\n" % (
            (fn, body) + tuple(gain))
        code += "".join(
            "%s %s_%s(vec2 uv) { vec3 c; float h; float r; %s_all(uv, c, h, r); return %s; }\n" % (t, fn, k, fn, v)
            for t, k, v in (("vec3", "c", "clamp(c, 0.0, 1.0)"), ("float", "h", "clamp(h, 0.0, 1.0)"),
                            ("float", "r", "clamp(r, 0.0, 1.0)")))
        node = g.node("shader")
        g.nodes[-1]["shader_model"] = {
            "code": "", "instance": "", "inputs": [], "parameters": [], "name": g.name,
            "global": (LIB + HELPERS + code).split("\n"),
            "outputs": [{"rgb": "%s_c($uv)" % fn, "type": "rgb"}, {"f": "%s_h($uv)" % fn, "type": "f"},
                        {"f": "%s_r($uv)" % fn, "type": "f"}],
        }
        albedo = g.link(node, g.node("blend", blend_type=0, amount=1.0), 0, 0)
        height = g.link(node, g.node("math", op=0, default_in1=0.0, default_in2=0.0, clamp=True), 1, 0)
        rough = g.link(node, g.node("math", op=0, default_in1=0.0, default_in2=0.0, clamp=True), 2, 0)
        g.material(albedo, height, roughness=rough, normal_strength=normal_strength, depth_scale=depth_scale)
    return recipe


# 1. Red-ochre earth: slabs split again into smaller ones, cracks from wide to hairline, crumbled spots.
RED_EARTH = """
    vec2 w = hg_warp(hg_warp(uv, 6.0, 0.06, 1.0), 20.0, 0.026, 2.0);
    float thin = mix(0.40, 1.25, smoothstep(0.25, 0.75, rf_n(uv, vec2(6.0), 9.0)));
    vec4 A = hg_slabs(w, 13.0, thin, 3.0);
    vec4 B = hg_slabs(hg_warp(uv, 9.0, 0.05, 4.0), 17.0, 0.55, 5.0);     // finer net, only here and there
    float net = smoothstep(0.46, 0.60, rf_f(uv, vec2(5.0), 8.0)) * 0.8;
    float crumble = smoothstep(0.50, 0.64, rf_f(uv, vec2(4.0), 13.0));
    float crack = max(A.x, B.x * net * 0.75) * (1.0 - 0.8 * crumble);
    float fine = rf_f(uv, vec2(34.0), 16.0), grit = rf_n(uv, vec2(230.0), 17.0);
    float stroke = rf_f(hg_warp(uv, 8.0, 0.05, 14.0) + vec2(A.z), vec2(7.0, 13.0), 15.0);
    float dome = smoothstep(0.0, 0.10, A.y);
    h = 0.48 + 0.16 * dome + 0.14 * A.z + A.w * 0.20 + 0.34 * (stroke - 0.5) + (fine - 0.5) * 0.08 + (grit - 0.5) * 0.03;
    h = mix(h, 0.50 + (fine - 0.5) * 0.28 + (grit - 0.5) * 0.06, crumble * 0.75);
    float tone = clamp(0.55 + 0.45 * (A.z - 0.5) + 1.3 * (rf_f(uv, vec2(3.0), 18.0) - 0.5) + 0.9 * (stroke - 0.5) + A.w * 0.35, 0.0, 1.0);
    col = rf_pick(tone, rf_hex(0xC4763F), rf_hex(0xD38C4C), rf_hex(0xE3A65E), rf_hex(0xF2C274));
    col *= 0.86 + 0.28 * fine;
    col *= 0.94 + 0.12 * grit;
    col = mix(col, rf_hex(0xBE7442) * (0.74 + 0.4 * fine + 0.12 * grit), crumble * 0.6);
    float lip = smoothstep(0.02, 0.05, A.y) * (1.0 - smoothstep(0.05, 0.13, A.y)) * (1.0 - crumble);
    col = mix(col, rf_hex(0xF0C080), lip * 0.55 * rf_n(uv, vec2(14.0), 20.0));
    h = mix(h, 0.04 + 0.12 * fine, crack);
    col = mix(col, rf_hex(0x64301E), crack * 0.95);
    hg_stones(uv, 44.0, 0.42, 0.6, 21.0, 0.05 + crumble * 0.75, 0.25, 7.0, 1, h, 0.09, col, h);
    hg_stones(uv, 17.0, 0.34, 0.6, 31.0, 0.01 + crumble * 0.36, 0.2, 7.0, 1, h, 0.20, col, h);
    rough = 0.84 + 0.12 * fine;
"""

# 2. Windswept grass: earth with crumbs, a dark undergrowth, then full locks with sage in patches.
GOLD_GRASS = """
    float fine = rf_f(uv, vec2(26.0), 1.0), low = rf_f(uv, vec2(4.0), 2.0);
    float comb = rf_f(hg_warp(vec2(uv.x + uv.y, uv.y * 2.0 + uv.x), 6.0, 0.08, 3.0), vec2(8.0, 34.0), 4.0);
    float bare = smoothstep(0.52, 0.60, rf_f(uv, vec2(4.0), 63.0));
    col = rf_pick(clamp(low * 1.2 - 0.6 + comb * 1.2, 0.0, 1.0), rf_hex(0xA87034), rf_hex(0xC08A40), rf_hex(0xCE9A4A), rf_hex(0xE0B060));
    col = mix(col, rf_hex(0xA0623A) * (0.7 + 0.6 * fine), bare * 0.6);
    h = 0.05 + 0.10 * low + 0.08 * fine + 0.05 * comb;
    hg_stones(uv, 26.0, 0.40, 0.6, 21.0, 0.10 + bare * 0.4, 0.3, 8.0, 1, 0.08, 0.14, col, h);
    hg_tufts(uv, 20.0, 2.0, 0.070, 11, 51.0, 1.22, 1.3, 0.40, 1.0, 0.88, 0.14, 0.26, col, h);
    hg_tufts(uv, 15.0, 2.35, 0.066, 15, 61.0, 0.95, 1.3, 0.40, 1.0, 1.0, 0.28, 0.62, col, h);
    rough = 0.80 + 0.14 * fine;
"""

# 3. Pale path: beaten sand drifted along the wind, shallow scuffs, fallen straw, few pebbles.
PALE_PATH = """
    vec2 s = hg_warp(uv, 7.0, 0.05, 1.0);
    vec2 lay = vec2(s.x + s.y, s.y * 2.0 + s.x);                     // brush strokes run up to the right
    float drift = rf_f(s, vec2(4.0), 2.0) * 0.65 + rf_f(lay, vec2(6.0, 9.0), 12.0) * 0.35;
    float stroke = rf_f(lay, vec2(13.0, 24.0), 3.0);
    float dab = rf_n(lay, vec2(13.0, 34.0), 13.0);
    float scuff = rf_f(hg_warp(lay, 9.0, 0.06, 4.0), vec2(15.0, 18.0), 5.0);
    float fine = rf_f(uv, vec2(30.0), 6.0), grit = rf_n(uv, vec2(240.0), 7.0);
    float hollow = smoothstep(0.51, 0.59, scuff) * smoothstep(0.40, 0.56, drift);
    h = 0.32 + 0.26 * (1.0 - drift) + 0.10 * (stroke - 0.5) + 0.05 * dab - 0.09 * hollow + (fine - 0.5) * 0.12 + (grit - 0.5) * 0.03;
    float tone = clamp(1.45 - drift * 1.75 + (stroke - 0.5) * 1.3 + (dab - 0.5) * 0.35 + (fine - 0.5) * 0.5, 0.0, 1.0);
    col = rf_pick(tone, rf_hex(0xCB9650), rf_hex(0xE3B66A), rf_hex(0xF3CF85), rf_hex(0xFFE6A2));
    col *= 0.93 + 0.14 * grit;
    col = mix(col, rf_hex(0xAE7C48), hollow * 0.38);
    float edge = smoothstep(0.47, 0.68, rf_f(uv, vec2(8.0), 8.0));
    col = mix(col, rf_hex(0xD69B50) * (0.8 + 0.4 * fine), edge * 0.30);
    hg_stones(uv, 60.0, 0.36, 0.6, 11.0, 0.05 + hollow * 0.35 + edge * 0.12, 0.2, 7.0, 1, h, 0.05, col, h);
    hg_stones(uv, 19.0, 0.40, 0.6, 21.0, 0.14 + edge * 0.20, 0.7, 6.0, 2, h, 0.24, col, h);
    hg_tufts(uv, 24.0, 1.5, 0.075, 6, 71.0, 0.30 + edge * 0.45, 0.9, 0.0, 0.65, 1.04, h, 0.12, col, h);
    hg_tufts(uv, 16.0, 1.5, 0.072, 10, 81.0, 0.02 + edge * 0.60, 0.5, 0.0, 0.85, 1.05, h, 0.26, col, h);
    rough = 0.86 + 0.10 * fine;
"""

# 4. Chips: split red and cream stones of three sizes on sand, with cool blue washes in the hollows.
STONE_CHIPS = """
    vec2 s = hg_warp(uv, 6.0, 0.08, 1.0);
    float low = rf_f(uv, vec2(4.0), 2.0), fine = rf_f(uv, vec2(30.0), 3.0), grit = rf_n(uv, vec2(200.0), 4.0);
    float stroke = rf_f(vec2(s.x, s.y + s.x), vec2(9.0, 15.0), 5.0);
    col = rf_pick(clamp(low * 1.4 - 0.2 + (stroke - 0.5) * 0.7, 0.0, 1.0), rf_hex(0xBC834A), rf_hex(0xD9A25F), rf_hex(0xE0B070), rf_hex(0xEEC88C));
    col *= 0.84 + 0.32 * fine;
    col *= 0.86 + 0.28 * grit;
    float cool = smoothstep(0.560, 0.61, rf_f(s, vec2(9.0), 6.0) + (stroke - 0.5) * 0.70);
    h = 0.16 + 0.20 * low + 0.08 * (fine - 0.5) + 0.03 * (grit - 0.5) * (1.0 - cool);
    vec3 blue = rf_pick(stroke, rf_hex(0x6E7788), rf_hex(0x828A94), rf_hex(0x9A9A98), rf_hex(0xC4B094));
    col = mix(col, blue * (0.86 + 0.28 * fine), cool * 0.85);
    h -= cool * 0.09;
    hg_stones(uv, 62.0, 0.46, 0.6, 11.0, 0.50 - cool * 0.25, 0.9, 14.0, 0, h, 0.06, col, h);
    hg_stones(uv, 30.0, 0.56, 0.6, 21.0, 0.62, 0.9, 16.0, 0, h - 0.02, 0.20, col, h);
    hg_stones(uv, 15.0, 0.60, 0.5, 31.0, 0.68, 0.7, 18.0, 0, 0.20, 0.42, col, h);
    hg_stones(uv, 8.0, 0.60, 0.35, 41.0, 0.44, 0.5, 20.0, 0, 0.22, 0.60, col, h);
    rough = 0.74 + 0.2 * fine;
"""

LANDS = ("hollow_plains",)
MATERIALS = {
    "hollow_red_earth": Material(
        surface(RED_EARTH, (0.99, 1.02, 0.94), 0.30), 3.0, 0.07, "land_hollow_ground", LANDS,
        "Terra rosso-ocra spaccata in zolle di misure diverse, con punti sbriciolati: conche secche e calanchi.", cavity=0.40),
    "hollow_gold_grass": Material(
        surface(GOLD_GRASS, (1.17, 1.14, 1.01), 0.07), 3.0, 0.05, "land_hollow_ground", LANDS,
        "Erba dorata pettinata dal vento in ciocche curve, con ciuffi di salvia grigio-azzurra: prateria aperta.", cavity=0.35),
    "hollow_pale_path": Material(
        surface(PALE_PATH, (1.025, 1.045, 1.0), 0.16), 3.0, 0.04, "land_hollow_ground", LANDS,
        "Sabbia chiara battuta con paglia caduta e pochi ciottoli: sentieri e spiazzi dei villaggi.", cavity=0.40),
    "hollow_stone_chips": Material(
        surface(STONE_CHIPS, (1.11, 1.13, 1.02), 0.20), 3.0, 0.07, "land_hollow_ground", LANDS,
        "Schegge di pietra rossa e crema su sabbia, con ombre azzurrate: piedi delle rupi e greti asciutti.", cavity=0.40),
}
