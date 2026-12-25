"""Roofs, textiles and metal of the 3D library.

Overlapping courses cannot be built with the stock Material Maker pattern nodes, so each surface is
one custom shader node inside the graph (it opens and edits in the GUI like any node): it returns
colour, height and roughness. All noise is periodic (the tile repeats) and seeded by constants.
Texture top is world up: a course covers the one below it and its free lower edge stands highest.
"""
from common import Material

LIB = """
float rf_h(vec2 p, float s) { return fract(sin(dot(p + s * 7.31, vec2(127.1, 311.7))) * 43758.5453); }
float rf_n(vec2 uv, vec2 f, float s) {
    vec2 p = uv * f; vec2 i = floor(p); vec2 t = fract(p); t = t * t * (3.0 - 2.0 * t);
    float a = rf_h(mod(i, f), s), b = rf_h(mod(i + vec2(1.0, 0.0), f), s);
    float c = rf_h(mod(i + vec2(0.0, 1.0), f), s), d = rf_h(mod(i + vec2(1.0, 1.0), f), s);
    return mix(mix(a, b, t.x), mix(c, d, t.x), t.y);
}
float rf_f(vec2 uv, vec2 f, float s) {
    return (rf_n(uv, f, s) + 0.5 * rf_n(uv, f * 2.0, s + 1.0) + 0.25 * rf_n(uv, f * 4.0, s + 2.0)
            + 0.125 * rf_n(uv, f * 8.0, s + 3.0)) / 1.875;
}
// Irregular cells along x: returns (index, position inside 0..1, width in cells).
vec3 rf_cell(float x, float row, float n, float jitter, float s) {
    float i = floor(x);
    if (x < i + (rf_h(vec2(mod(i, n), row), s) - 0.5) * jitter) i -= 1.0;
    float a = i + (rf_h(vec2(mod(i, n), row), s) - 0.5) * jitter;
    float b = i + 1.0 + (rf_h(vec2(mod(i + 1.0, n), row), s) - 0.5) * jitter;
    if (x >= b) { i += 1.0; a = b; b = i + 1.0 + (rf_h(vec2(mod(i + 1.0, n), row), s) - 0.5) * jitter; }
    return vec3(mod(i, n), (x - a) / (b - a), b - a);
}
vec3 rf_pick(float r, vec3 a, vec3 b, vec3 c, vec3 d) {
    float t = r * 3.0;
    return t < 1.0 ? mix(a, b, t) : (t < 2.0 ? mix(b, c, t - 1.0) : mix(c, d, t - 2.0));
}
vec3 rf_hex(int v) { return vec3(float((v >> 16) & 255), float((v >> 8) & 255), float(v & 255)) / 255.0; }
"""


SIN_HASH = "return fract(sin(dot(p + s * 7.31, vec2(127.1, 311.7))) * 43758.5453);"
# The sine hash multiplies rounding errors: inside an unrolled loop the same input could give another
# value, seen as a straight line under a tile's lip. This one has no such amplification.
STABLE = LIB.replace(SIN_HASH, """
    vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973) + s * 0.1373);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
""")


def surface(body, normal_strength=1.0, depth_scale=0.6, lib=STABLE):
    """A recipe from GLSL: `body` is the inside of a function that fills col, h and rough."""
    def recipe(g):
        fn = "rf_" + g.name
        code = ("void %s_all(vec2 uv, out vec3 col, out float h, out float rough) {\n" % fn) + body + "\n}\n"
        code += "".join(
            "%s %s_%s(vec2 uv) { vec3 c; float h; float r; %s_all(uv, c, h, r); return %s; }\n"
            % (t, fn, k, fn, v)
            for t, k, v in (("vec3", "c", "clamp(c, 0.0, 1.0)"), ("float", "h", "clamp(h, 0.0, 1.0)"),
                            ("float", "r", "clamp(r, 0.0, 1.0)")))
        node = g.node("shader")
        g.nodes[-1]["shader_model"] = {
            "code": "", "instance": "", "inputs": [], "parameters": [], "name": g.name,
            "global": (lib + code).split("\n"),
            "outputs": [{"rgb": "%s_c($uv)" % fn, "type": "rgb"},
                        {"f": "%s_h($uv)" % fn, "type": "f"},
                        {"f": "%s_r($uv)" % fn, "type": "f"}],
        }
        albedo = g.link(node, g.node("blend", blend_type=0, amount=1.0), 0, 0)
        height = g.link(node, g.node("math", op=0, default_in1=0.0, default_in2=0.0, clamp=True), 1, 0)
        rough = g.link(node, g.node("math", op=0, default_in1=0.0, default_in2=0.0, clamp=True), 2, 0)
        g.material(albedo, height, roughness=rough, normal_strength=normal_strength, depth_scale=depth_scale)
    return recipe


# Thatch: four thick courses of straw bundles with ragged, rounded lower ends.
THATCH = """
    const float ROWS = 4.0;
    float wob = (rf_f(uv, vec2(5.0, 7.0), 1.0) - 0.5) * 0.028;
    float y = uv.y * ROWS;
    float k = floor(y) - 1.0, end = 0.0;
    for (int i = 0; i < 3; i++) {
        float kk = mod(k, ROWS);
        float x = uv.x + wob;
        vec3 bc = rf_cell(x * 13.0, kk, 13.0, 0.7, 3.0);
        float sx = floor(mod(x * 120.0 + kk * 17.0, 120.0));
        end = k + 1.0 + (rf_h(vec2(bc.x, kk), 4.0) - 0.5) * 0.30 + sin(bc.y * 3.14159) * 0.10
              + (rf_h(vec2(sx, kk), 5.0) - 0.5) * 0.20;
        if (y < end) break;
        k += 1.0;
    }
    float kk = mod(k, ROWS);
    float q = clamp((y - (end - 1.15)) / 1.15, 0.0, 1.0);
    float x = uv.x + wob + (rf_h(vec2(kk, 0.0), 9.0) - 0.5) * q * 0.02;
    vec3 bc = rf_cell(x * 13.0, kk, 13.0, 0.7, 3.0);
    float bulge = sqrt(max(0.0, 1.0 - pow(abs(bc.y * 2.0 - 1.0), 2.6)));
    // two strand layers, the upper one broken into short stalks
    float s1 = x * 120.0 + kk * 17.0 + (rf_n(uv, vec2(24.0, 12.0), 6.0) - 0.5) * 2.2;
    float st1 = sin(fract(s1) * 3.14159);
    float r1 = rf_h(vec2(floor(mod(s1, 120.0)), kk), 7.0);
    float s2 = (uv.x + uv.y * 0.125) * 72.0 + (rf_n(uv, vec2(16.0, 10.0), 8.0) - 0.5) * 3.0;
    float id2 = floor(mod(s2, 72.0));
    float seg = fract(uv.y * 8.0 + rf_h(vec2(id2, 1.0), 2.0));
    float on = step(0.55, rf_h(vec2(id2, floor(mod(uv.y * 8.0 + rf_h(vec2(id2, 1.0), 2.0), 8.0))), 11.0))
               * sin(seg * 3.14159);
    float st2 = sin(fract(s2) * 3.14159) * on;
    float lip = smoothstep(0.86, 1.0, q);
    h = 0.20 + 0.55 * pow(q, 0.9) + 0.17 * bulge * (0.4 + 0.6 * q) - 0.16 * lip * lip
        + 0.075 * st1 * (0.5 + r1) + 0.09 * st2;
    float br = rf_h(vec2(bc.x, kk), 12.0);
    col = rf_pick(br, rf_hex(0x8A6B3A), rf_hex(0xB08D48), rf_hex(0x9C8350), rf_hex(0xC4A35A));
    col *= 0.72 + 0.55 * r1;
    col = mix(col, rf_hex(0xE2C57C), st2 * 0.8);
    col *= 0.70 + 0.30 * st1;
    col = mix(col, rf_hex(0x6E6448), smoothstep(0.52, 0.75, rf_f(uv, vec2(4.0, 4.0), 13.0)) * 0.7);
    col = mix(col * vec3(0.40, 0.33, 0.34), col, smoothstep(0.02, 0.48, q));
    col = mix(col, col * vec3(1.32, 1.27, 1.10), smoothstep(0.55, 0.90, q) * (1.0 - lip * 0.5));
    rough = 0.86 + 0.12 * r1;
"""

# Cedar shingles: long flat split boards with a thick sawn end, cracks running up from the end.
SHINGLES = """
    const float ROWS = 5.0, COLS = 6.0;
    float y = uv.y * ROWS;
    float k = floor(y) - 1.0, end = 0.0;
    vec3 c = vec3(0.0);
    float x = uv.x + (rf_n(uv, vec2(5.0, 10.0), 1.0) - 0.5) * 0.008;
    for (int i = 0; i < 3; i++) {
        float kk = mod(k, ROWS);
        c = rf_cell(x * COLS + rf_h(vec2(kk, 3.0), 2.0) * COLS, kk, COLS, 0.72, 3.0);
        float slant = (rf_h(vec2(c.x, kk), 14.0) - 0.5) * 0.12;
        end = k + 1.0 + (rf_h(vec2(c.x, kk), 4.0) - 0.5) * 0.34 + slant * (c.y - 0.5)
              + (rf_n(uv, vec2(40.0, 5.0), 5.0) - 0.5) * 0.035;
        if (y < end) break;
        k += 1.0;
    }
    float kk = mod(k, ROWS);
    vec2 id = vec2(c.x, kk);
    float s = rf_h(id, 7.0) * 40.0;
    float q = clamp((y - (end - 1.25)) / 1.25, 0.0, 1.0);
    float side = min(c.y, 1.0 - c.y) * c.z;                  // in columns
    float gap = 1.0 - smoothstep(0.012, 0.034, side);
    float below = end - y;                                   // in rows
    float face = smoothstep(0.050, 0.066, below);            // 0 on the thick sawn end
    // wood grain: drawn fibres, not grooves
    float gx = uv.x + (rf_n(uv, vec2(7.0, 5.0), 6.0) - 0.5) * 0.030;
    float fibre = rf_n(vec2(gx, uv.y), vec2(150.0, 5.0), 8.0) * 0.6 + rf_n(vec2(gx, uv.y), vec2(64.0, 3.0), 9.0) * 0.4;
    float broad = rf_f(vec2(gx, uv.y), vec2(18.0, 3.0), 10.0);
    // cracks open at the end and close further up, each board has its own
    float crack = 0.0;
    for (int i = 0; i < 4; i++) {
        float fi = float(i) + 20.0;
        float at = (float(i) + 0.15 + 0.7 * rf_h(id, fi)) / 4.0;
        float len = 0.12 + 0.75 * pow(rf_h(id, fi + 10.0), 2.0);
        float w = 0.020 * (1.0 - clamp(below / len, 0.0, 1.0));
        float dx = abs((c.y - at) * c.z + (rf_n(uv, vec2(6.0, 28.0), fi) - 0.5) * 0.07);
        crack = max(crack, (1.0 - smoothstep(w * 0.4, w + 0.002, dx)) * step(0.0005, w));
    }
    float cup = (c.y * 2.0 - 1.0) * (c.y * 2.0 - 1.0) * (rf_h(id, 12.0) - 0.4) * 0.12 * q;
    float tilt = (c.y - 0.5) * (rf_h(id, 18.0) - 0.5) * 0.14;
    h = 0.20 + 0.52 * q + rf_h(id, 13.0) * 0.15 + cup + tilt;
    h -= 0.07 * (1.0 - smoothstep(0.02, 0.10, side));
    h -= 0.13 * (1.0 - face) * smoothstep(0.08, 0.0, below);
    h += (fibre - 0.5) * 0.030 + (broad - 0.5) * 0.05 - crack * 0.15;
    h = mix(h, 0.08, gap);
    col = rf_pick(rf_h(id, 15.0), rf_hex(0x684330), rf_hex(0x93603F), rf_hex(0x7C4E37), rf_hex(0xA6734B));
    col = mix(col, rf_hex(0x857867), step(0.80, rf_h(id, 16.0)) * (0.35 + 0.35 * broad));
    col *= 0.70 + 0.34 * fibre + 0.30 * broad;
    col = mix(col, rf_hex(0xB98A60), smoothstep(0.62, 0.80, fibre) * 0.35);
    float moss = smoothstep(0.58, 0.64, rf_f(uv, vec2(6.0, 6.0), 18.0) + (rf_f(uv, vec2(48.0, 48.0), 19.0) - 0.5) * 0.24 + 0.05 * gap) * (1.0 - smoothstep(0.35, 0.72, q));
    col = mix(col, rf_hex(0x6B6E33) * (0.45 + 1.1 * rf_f(uv, vec2(48.0, 48.0), 19.0)), moss);
    h += moss * 0.05 * rf_n(uv, vec2(70.0, 70.0), 19.0);
    col = mix(col * vec3(0.43, 0.36, 0.37), col, smoothstep(0.06, 0.42, q));
    // worn light arris above the darker end grain
    col = mix(col, rf_hex(0xC99B70), face * (1.0 - smoothstep(0.070, 0.115, below)) * 0.55);
    col = mix(col * 0.62, col, face);
    col = mix(col, rf_hex(0x2A1C17), max(gap, crack * 0.85));
    rough = 0.76 + 0.18 * fibre + moss * 0.1;
"""

# Slate: split slabs of uneven width and length, rounded corners, brushed blue-grey with rusty streaks.
SLATE = """
    const float ROWS = 8.0, COLS = 7.0;
    float y = uv.y * ROWS;
    float k = floor(y) - 1.0, end = 0.0;
    vec3 c = vec3(0.0);
    float x = uv.x + (rf_n(uv, vec2(6.0, 14.0), 1.0) - 0.5) * 0.008;
    for (int i = 0; i < 3; i++) {
        float kk = mod(k, ROWS);
        c = rf_cell(x * COLS + rf_h(vec2(kk, 3.0), 2.0) * COLS, kk, COLS, 0.55, 3.0);
        float u = abs(c.y * 2.0 - 1.0);
        vec2 e = vec2(c.x, kk);
        end = k + 1.02 + (rf_h(e, 4.0) - 0.5) * 0.30 + (rf_h(e, 14.0) - 0.5) * 0.16 * (c.y - 0.5)
              - 0.22 * pow(u, 7.0) + (rf_f(uv, vec2(18.0, 18.0), 5.0) - 0.5) * 0.11;
        if (y < end) break;
        k += 1.0;
    }
    float kk = mod(k, ROWS);
    vec2 id = vec2(c.x, kk);
    float q = clamp((y - (end - 1.3)) / 1.3, 0.0, 1.0);
    float side = min(c.y, 1.0 - c.y) * c.z;
    float gap = 1.0 - smoothstep(0.010, 0.030, side);
    float below = end - y;
    float tilt = (c.y - 0.5) * (rf_h(id, 6.0) - 0.5) * 0.20;
    // cleft surface: long low steps along the slab
    float cleft = rf_f(uv, vec2(16.0, 2.0), 7.0 + floor(rf_h(id, 8.0) * 5.0));
    float ledge = smoothstep(0.50, 0.53, cleft) + smoothstep(0.62, 0.65, cleft);
    float gx = uv.x + (rf_n(uv, vec2(6.0, 6.0), 17.0) - 0.5) * 0.03;
    float brush = rf_n(vec2(gx, uv.y), vec2(80.0, 7.0), 18.0) * 0.55 + rf_n(vec2(gx, uv.y), vec2(34.0, 5.0), 19.0) * 0.45;
    h = 0.20 + 0.50 * q + rf_h(id, 9.0) * 0.17 + tilt + (ledge - 0.6) * 0.022 + (brush - 0.5) * 0.035;
    h -= 0.11 * (1.0 - smoothstep(0.0, 0.075, below));
    h -= 0.06 * (1.0 - smoothstep(0.01, 0.09, side));
    h = mix(h, 0.10, gap);
    col = rf_pick(rf_h(id, 10.0), rf_hex(0x34445A), rf_hex(0x566B82), rf_hex(0x445669), rf_hex(0x6B7E90));
    if (rf_h(id, 11.0) > 0.88) col = rf_hex(0x5C5A5C);
    col *= 0.72 + 0.52 * brush + 0.04 * ledge;
    float rust = smoothstep(0.56, 0.74, rf_n(vec2(gx, uv.y), vec2(26.0, 4.0), 20.0) * 0.6 + 0.4 * rf_f(uv, vec2(5.0, 5.0), 21.0));
    col = mix(col, rf_hex(0x70604F), rust * 0.45);
    col = mix(col, rf_hex(0x8FA3B0), smoothstep(0.68, 0.86, brush) * 0.45);
    float moss = smoothstep(0.62, 0.67, rf_f(uv, vec2(7.0, 7.0), 13.0) + (rf_f(uv, vec2(48.0, 48.0), 14.0) - 0.5) * 0.24 + 0.06 * gap) * (1.0 - smoothstep(0.45, 0.85, q));
    col = mix(col, rf_hex(0x6D7240) * (0.45 + 1.1 * rf_f(uv, vec2(48.0, 48.0), 14.0)), moss * 0.9);
    col = mix(col * vec3(0.46, 0.42, 0.46), col, smoothstep(0.04, 0.38, q));
    col = mix(col, rf_hex(0xB4BEC0), (1.0 - smoothstep(0.02, 0.085, below)) * 0.50);
    col = mix(col, rf_hex(0x22222A), gap);
    rough = 0.55 + 0.28 * (1.0 - brush) + moss * 0.2;
"""

# Curved tiles: convex covers over sunk channels, each course ending in a thick round lip.
BARREL = """
    const float ROWS = 5.0, COLS = 5.0;
    float wx = uv.x * COLS + (rf_n(uv, vec2(6.0, 8.0), 1.0) - 0.5) * 0.035;
    float col_i = mod(floor(wx), COLS);
    float u = fract(wx);
    bool cover = u < COVER;
    float a = cover ? u / COVER * 2.0 - 1.0 : (u - COVER) / (1.0 - COVER) * 2.0 - 1.0;
    float arc = sqrt(max(0.0, 1.0 - a * a));
    float y = uv.y * ROWS + (cover ? 0.0 : 0.5);
    float lane = col_i * 2.0 + (cover ? 0.0 : 1.0);
    y += (rf_h(vec2(lane, 9.0), 12.0) - 0.5) * 0.30;            // no two lanes end level
    float k = floor(y) - 1.0, end = 0.0;
    for (int i = 0; i < 3; i++) {
        float kk = mod(k, ROWS);
        end = k + 1.0 + (rf_h(vec2(lane, kk), 2.0) - 0.5) * 0.16 + (cover ? arc * 0.07 : -arc * 0.05)
              + (rf_n(uv, vec2(48.0, 48.0), 3.0) - 0.5) * 0.025;
        if (y < end) break;
        k += 1.0;
    }
    float kk = mod(k, ROWS);
    vec2 id = vec2(lane, kk);
    float q = clamp((y - (end - 1.25)) / 1.25, 0.0, 1.0);
    float lip = 1.0 - smoothstep(0.0, 0.09, end - y);
    float pit = smoothstep(0.68, 0.84, rf_f(uv, vec2(36.0, 36.0), 4.0));
    float brush = rf_n(uv, vec2(72.0, 5.0), 13.0) * 0.5 + rf_n(uv, vec2(30.0, 7.0), 14.0) * 0.5;
    if (cover) h = 0.36 + 0.36 * arc + 0.24 * q;
    else h = PAN + 0.18 * (1.0 - arc) + 0.22 * q;
    h += (rf_h(id, 5.0) - 0.5) * 0.08 - pit * 0.03 - lip * lip * 0.09;
    float tone = rf_h(id, 6.0);
    col = rf_pick(tone, TONE_A, TONE_B, TONE_C, TONE_D);
    col *= 0.88 + 0.24 * rf_h(id, 15.0);
    col *= 0.70 + 0.28 * rf_f(uv, vec2(9.0, 14.0), 7.0) + 0.34 * brush;
    col = mix(col, EDGE, smoothstep(0.62, 0.82, brush) * 0.30);   // dry brush along the tile
    col *= 1.0 - pit * 0.16;
    float soot = smoothstep(0.5, 0.75, rf_f(uv, vec2(5.0, 5.0), 8.0));
    col = mix(col, DIRT, soot * (cover ? 0.3 : 0.6));
    float moss = smoothstep(0.58, 0.70, rf_f(uv, vec2(7.0, 7.0), 9.0)) * (cover ? 1.0 - smoothstep(0.1, 0.5, q) : 0.8);
    moss *= MOSS;
    col = mix(col, rf_hex(0x6C7332) * (0.7 + 0.7 * rf_n(uv, vec2(90.0, 90.0), 10.0)), moss);
    if (!cover) col *= PAN_TINT;
    col = mix(col * vec3(0.42, 0.34, 0.39), col, smoothstep(0.02, 0.34, q));
    col *= 1.0 + 0.18 * smoothstep(0.65, 0.95, q);
    col = mix(col, EDGE, lip * 0.55 * (cover ? 1.0 : 0.4));
    rough = ROUGH + 0.16 * rf_n(uv, vec2(20.0, 20.0), 11.0) + moss * 0.4 + soot * 0.12 + lip * 0.15;
"""


def barrel(tones, dirt, edge, moss, rough, cover, pan, pan_tint):
    """cover: share of the width under the convex tile; pan, pan_tint: height and colour of the channel."""
    body = BARREL.replace("COVER", "%.2f" % cover).replace("PAN_TINT", "vec3(%.2f, %.2f, %.2f)" % pan_tint)
    body = body.replace("PAN +", "%.2f +" % pan)
    for key, value in zip(("TONE_A", "TONE_B", "TONE_C", "TONE_D"), tones):
        body = body.replace(key, "rf_hex(0x%s)" % value)
    body = body.replace("DIRT", "rf_hex(0x%s)" % dirt).replace("EDGE", "rf_hex(0x%s)" % edge)
    return body.replace("moss *= MOSS;", "moss *= %.2f;" % moss).replace(
        "ROUGH +", "%.2f +" % rough)


# Wicker: thin tapering withies that wander, cross and pass in front of or behind upright stakes.
WICKER = """
    const float STAKES = 4.0, ROWS = 52.0;
    float xs = uv.x * STAKES + (rf_n(uv, vec2(4.0, 4.0), 1.0) - 0.5) * 0.10;
    float yy = uv.y * ROWS;
    float sid = mod(floor(xs), STAKES);
    float sd = (fract(xs) - 0.5) / (0.085 + 0.03 * rf_h(vec2(sid, 2.0), 3.0));
    float stake = abs(sd) < 1.0 ? 0.24 + 0.26 * sqrt(1.0 - sd * sd) : 0.0;
    float best = 0.06, vv = 0.0, wz = 0.0, tip = 0.0, butt = 0.0, jd = 0.0;
    for (int i = -4; i <= 4; i++) {
        float j = floor(yy) + float(i);
        float jj = mod(j, ROWS);
        // every rod is one tile long: thick cut butt, thin tip hidden under the next butt
        float t = fract(uv.x + rf_h(vec2(jj, 1.0), 4.0));
        float thick = mix(1.02, 0.66, t) * smoothstep(-0.02, 0.012, t) * (0.85 + 0.30 * rf_h(vec2(jj, 2.0), 5.0));
        float bend = (rf_n(vec2(uv.x, 0.0), vec2(4.0, 1.0), 10.0 + jj) - 0.5) * 3.8
                     + (rf_n(vec2(uv.x, 0.0), vec2(11.0, 1.0), 50.0 + jj) - 0.5) * 0.45
                     + (t - 0.5) * 1.1 * step(0.5, rf_h(vec2(jj, 3.0), 6.0));
        float v = (yy - j - 0.5 - bend) / thick;
        if (abs(v) >= 1.0) continue;
        float z = sin(3.14159 * (xs + jj));          // +1 in front of a stake, -1 behind the next
        float top = 0.40 + 0.21 * z + 0.07 * (rf_h(vec2(jj, 4.0), 7.0) - 0.5) + 0.24 * sqrt(1.0 - v * v);
        if (top > best) { best = top; vv = v; wz = z; tip = t; butt = 1.0 - smoothstep(0.004, 0.009, t); jd = jj; }
    }
    if (stake > best) {
        float bark = rf_n(uv, vec2(130.0, 9.0), 6.0) * 0.6 + rf_n(uv, vec2(60.0, 20.0), 7.0) * 0.4;
        h = stake + 0.05 * (bark - 0.5);
        col = rf_pick(rf_h(vec2(sid, 1.0), 7.0), rf_hex(0x5A4632), rf_hex(0x745C42), rf_hex(0x655240), rf_hex(0x806A4E));
        col *= (0.62 + 0.62 * bark) * (0.60 + 0.40 * sqrt(max(0.0, 1.0 - sd * sd)));
        rough = 0.82 + 0.12 * bark;
    } else if (best > 0.061) {
        float round_v = sqrt(1.0 - vv * vv);
        float bark = rf_n(vec2(uv.x, vv * 0.4 + 0.5), vec2(14.0, 5.0), 20.0 + jd) * 0.65
                     + rf_n(vec2(uv.x, vv * 0.4 + 0.5), vec2(60.0, 7.0), 60.0 + jd) * 0.35;
        float knot = smoothstep(0.90, 0.97, rf_n(vec2(uv.x, 0.0), vec2(40.0, 1.0), 90.0 + jd));
        h = best + 0.03 * (bark - 0.5) + knot * 0.03;
        col = rf_pick(rf_h(vec2(jd, 5.0), 9.0), rf_hex(0x80603F), rf_hex(0xB89060), rf_hex(0x9C7850), rf_hex(0xD0AC78));
        col *= 0.66 + 0.62 * bark;
        col *= 0.52 + 0.48 * smoothstep(0.0, 0.75, round_v);       // drawn outline
        col *= 0.66 + 0.40 * smoothstep(-1.0, 0.5, wz);
        col = mix(col, rf_hex(0xD8BC90), smoothstep(0.80, 1.0, round_v) * smoothstep(0.55, 0.8, bark) * 0.40);
        col = mix(col, rf_hex(0xD2B48A), butt * 0.35);
        col = mix(col, rf_hex(0x463222), knot * 0.5);
        rough = 0.66 + 0.22 * bark;
    } else {
        h = 0.05;
        col = rf_hex(0x35281E);
        rough = 0.95;
    }
    col = mix(col, rf_hex(0x7A7660) * (0.45 + 0.8 * dot(col, vec3(0.45))), smoothstep(0.52, 0.72, rf_f(uv, vec2(3.0, 3.0), 10.0)) * 0.45);
"""

# Canvas: heavy weave, sagging folds, sewn seams and patches of other cloth.
CANVAS = """
    float fold_w = (rf_f(uv, vec2(3.0, 3.0), 1.0) - 0.5) * 0.9;
    float fold = sin((uv.x * 3.0 + uv.y * 1.0 + fold_w) * 6.28318) * 0.5 + 0.5;
    float fold2 = sin((uv.x * 2.0 - uv.y * 4.0 + fold_w * 2.0) * 6.28318) * 0.5 + 0.5;
    float wrinkle = 1.0 - abs(rf_f(uv, vec2(7.0, 5.0), 2.0) * 2.0 - 1.0);
    h = 0.14 + 0.30 * fold * fold * rf_f(uv, vec2(2.0, 2.0), 3.0) * 1.6 + 0.12 * fold2 * fold + 0.14 * pow(wrinkle, 3.0);
    col = rf_pick(rf_f(uv, vec2(3.0, 4.0), 4.0) * 1.6 - 0.3, rf_hex(0x8C7A5C), rf_hex(0xA89471), rf_hex(0xB5A17C), rf_hex(0xC2B08C));
    float weave_x = uv.x, weave_y = uv.y, stitch = 0.0, hole = 0.0, edge_dark = 0.0;
    // two long flat-felled seams
    for (int s = 0; s < 2; s++) {
        float d = s == 0 ? uv.x - 0.21 - (rf_n(uv, vec2(1.0, 6.0), 5.0) - 0.5) * 0.025
                         : uv.y - 0.63 - (rf_n(uv, vec2(6.0, 1.0), 6.0) - 0.5) * 0.025;
        d -= floor(d + 0.5);
        float along = s == 0 ? uv.y : uv.x;
        float band = 1.0 - smoothstep(0.014, 0.022, abs(d));
        h += band * (0.13 - abs(d) * 2.0);
        edge_dark = max(edge_dark, (1.0 - smoothstep(0.0, 0.006, abs(abs(d) - 0.022))) * 0.6);
        float dash = step(abs(fract(along * 56.0 + d * 30.0) - 0.5), 0.3);
        stitch = max(stitch, dash * (1.0 - smoothstep(0.0024, 0.0040, abs(abs(d) - 0.011))));
    }
    // patches: centre, half size, angle (wrapping)
    for (int i = 0; i < 3; i++) {
        float fi = float(i);
        vec2 centre = vec2(0.45, 0.20);
        if (i == 1) centre = vec2(0.77, 0.45);
        if (i == 2) centre = vec2(0.02, 0.86);
        if (i == 3) centre = vec2(0.52, 0.84);
        vec2 p = uv - centre; p -= floor(p + 0.5);
        float ang = (rf_h(vec2(fi, 1.0), 7.0) - 0.5) * 0.7;
        p = vec2(cos(ang) * p.x + sin(ang) * p.y, -sin(ang) * p.x + cos(ang) * p.y);
        vec2 half_s = vec2(0.075, 0.065) + vec2(rf_h(vec2(fi, 2.0), 8.0), rf_h(vec2(fi, 3.0), 9.0)) * 0.06;
        p += (vec2(rf_n(uv, vec2(14.0, 14.0), 10.0), rf_n(uv, vec2(14.0, 14.0), 11.0)) - 0.5) * 0.012;
        vec2 d = abs(p) - half_s;
        float sd = max(d.x, d.y);
        edge_dark = max(edge_dark, (1.0 - smoothstep(0.0, 0.012, sd)) * step(0.0, sd) * 0.8);
        if (sd < 0.0) {
            vec3 cloth = i == 0 ? rf_hex(0x8A4E38) : (i == 1 ? rf_hex(0x5F6B70) : (i == 2 ? rf_hex(0x77764C) : rf_hex(0x7D6246)));
            col = cloth * (0.82 + 0.36 * rf_f(uv, vec2(12.0, 12.0), 12.0 + fi));
            h += 0.10 * smoothstep(0.0, 0.012, -sd) + 0.04;
            weave_x = p.x + centre.x; weave_y = p.y + centre.y;
            edge_dark *= 0.0;
            float along = d.x > d.y ? p.y : p.x;
            float ring = 1.0 - smoothstep(0.0026, 0.0044, abs(sd + 0.014));
            stitch = max(stitch * 0.0, ring * step(abs(fract(along * 52.0) - 0.5), 0.3));
            hole = max(hole, (1.0 - smoothstep(0.0, 0.006, abs(sd + 0.002))) * 0.5);
        }
    }
    float tx = sin(weave_x * 6.28318 * 128.0), ty = sin(weave_y * 6.28318 * 128.0);
    float thread = tx * ty;
    float slub = rf_n(vec2(weave_x, weave_y), vec2(8.0, 128.0), 13.0) + rf_n(vec2(weave_x, weave_y), vec2(128.0, 8.0), 14.0) - 1.0;
    h += 0.035 * thread + 0.03 * slub + stitch * 0.08;
    col *= 0.93 + 0.13 * thread + 0.22 * slub;
    float stain = smoothstep(0.52, 0.72, rf_f(uv, vec2(4.0, 4.0), 15.0));
    col = mix(col, col * vec3(0.66, 0.57, 0.46), stain);
    col *= (0.80 + 0.30 * smoothstep(0.1, 0.55, h)) * 0.86;
    col = mix(col, rf_hex(0x3A2A1E), max(edge_dark, hole));
    col = mix(col, rf_hex(0xDCCBA0), stitch);
    rough = 0.90 + 0.08 * slub - stain * 0.08;
"""

# Hammered plate: overlapping sheets, rows of domed rivets, soft planishing marks, streaked weathering.
PLATE = """
    const float ROWS = 3.0, COLS = 2.0;
    float y = uv.y * ROWS;
    float k = floor(y) - 1.0, end = 0.0;
    vec3 c = vec3(0.0);
    for (int i = 0; i < 3; i++) {
        float kk = mod(k, ROWS);
        c = rf_cell(uv.x * COLS + kk / ROWS + 0.13, kk, COLS, 0.24, 3.0);
        end = k + 1.0 + (rf_h(vec2(c.x, kk), 4.0) - 0.5) * 0.09 + (rf_n(uv, vec2(16.0, 16.0), 5.0) - 0.5) * 0.018;
        if (y < end) break;
        k += 1.0;
    }
    float kk = mod(k, ROWS);
    vec2 id = vec2(c.x, kk);
    float q = clamp((y - (end - 1.1)) / 1.1, 0.0, 1.0);
    float side = c.y * c.z / COLS;                      // tile units from the left (overlapping) edge
    float right = (1.0 - c.y) * c.z / COLS;
    float below = (end - y) / ROWS;                     // tile units above the lower edge
    float above = 1.0 / ROWS - below;
    // planishing marks: overlapping round blows that melt into each other (no cell borders)
    vec2 p = uv * 24.0;
    float sum = 0.0;
    for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
        vec2 g = floor(p) + vec2(float(i), float(j));
        vec2 o = vec2(0.14) + 0.72 * vec2(rf_h(mod(g, 24.0), 8.0), rf_h(mod(g, 24.0), 9.0));
        float d2 = dot(p - g - o, p - g - o);
        sum += exp(-13.0 * d2 - 1.6 * rf_h(mod(g, 24.0), 10.0));
    }
    float dent = clamp((-log(sum) / 13.0) * 2.0, 0.0, 1.0);      // 0 in the bowl, 1 on the soft rim
    dent = mix(0.35, dent, 0.35 + 0.65 * smoothstep(0.30, 0.60, rf_f(uv, vec2(4.0, 4.0), 23.0)));
    float brush = rf_n(uv, vec2(110.0, 6.0), 20.0) * 0.6 + rf_n(uv, vec2(40.0, 5.0), 21.0) * 0.4;
    h = 0.30 + 0.30 * pow(q, 1.2) + rf_h(id, 11.0) * 0.10 + (dent - 0.35) * 0.13;
    // wide raised strap on the left edge of each sheet
    float strap = 1.0 - smoothstep(0.040, 0.047, side);
    h += strap * 0.14;
    // lap joints
    float seam = max((1.0 - smoothstep(0.0, 0.007, right)), 1.0 - smoothstep(0.0, 0.006, above));
    seam = max(seam, (1.0 - smoothstep(0.0, 0.006, abs(side - 0.050))));
    h -= seam * 0.20;
    h -= 0.07 * (1.0 - smoothstep(0.0, 0.012, below));
    // rivets: along the lower edge and down the strap
    float along = uv.x * 12.0;
    float d1 = length(vec2((fract(along) - 0.5) / 12.0, below - 0.034));
    float d2 = length(vec2(side - 0.022, (fract(uv.y * 15.0) - 0.5) / 15.0));
    float d = (side > 0.052 && right > 0.014) ? d1 : 9.0;
    if (side < 0.045 && below > 0.012) d = d2;
    const float R = 0.0125;
    float dome = d < R ? sqrt(1.0 - (d / R) * (d / R)) : 0.0;
    float collar = (1.0 - smoothstep(0.0, 0.006, abs(d - R - 0.003)));
    h += dome * 0.24 - collar * 0.05;
    float blot = rf_f(uv, vec2(5.0, 5.0), 12.0);
    col = rf_pick(rf_h(id, 13.0), BASE_A, BASE_B, BASE_C, BASE_D);
    col *= 0.78 + 0.44 * rf_f(uv, vec2(9.0, 9.0), 14.0);
    col *= 0.76 + 0.24 * dent + 0.30 * brush;
    float worn = max(smoothstep(0.52, 0.80, dent) * 0.55 * brush * 1.6, 1.0 - smoothstep(0.004, 0.018, below));
    worn = max(worn, smoothstep(0.25, 0.85, dome));
    col = mix(col, WORN, worn * 0.6);
    col = mix(col, WORN, step(0.001, dome) * 0.35);
    float near_joint = max(1.0 - smoothstep(0.0, 0.07, above), max(collar, seam));
    float crust = smoothstep(CRUST_LOW, CRUST_LOW + 0.12, blot * 0.72 + 0.28 * rf_n(uv, vec2(22.0, 3.0), 22.0) + near_joint * 0.17 + (rf_n(uv, vec2(60.0, 60.0), 15.0) - 0.5) * 0.18)
                  * (1.0 - 0.7 * smoothstep(0.1, 0.5, dome));
    vec3 crust_c = mix(CRUST_A, CRUST_B, rf_f(uv, vec2(24.0, 24.0), 16.0) * 1.5 - 0.25);
    col = mix(col, crust_c, crust * 0.92);
    h += crust * (rf_n(uv, vec2(120.0, 120.0), 17.0) - 0.4) * 0.035;
    float scratch = smoothstep(0.88, 0.96, rf_n(vec2(uv.x + uv.y, uv.y), vec2(12.0, 260.0), 18.0));
    col = mix(col, WORN, scratch * 0.3 * (1.0 - crust));
    col = mix(col, col * 0.45, seam);
    col = mix(col, col * 0.6, collar);
    rough = mix(ROUGH_M - worn * 0.14 + (blot - 0.5) * 0.18, 0.92, crust);
"""


def plate(base, worn, crust, rough, crust_low=0.56):
    """crust_low: noise level where rust or verdigris starts (lower = more of it)."""
    body = PLATE.replace("CRUST_LOW", "%.2f" % crust_low)
    for key, value in zip(("BASE_A", "BASE_B", "BASE_C", "BASE_D"), base):
        body = body.replace(key, "rf_hex(0x%s)" % value)
    body = body.replace("CRUST_A", "rf_hex(0x%s)" % crust[0]).replace("CRUST_B", "rf_hex(0x%s)" % crust[1])
    return body.replace("WORN", "rf_hex(0x%s)" % worn).replace("ROUGH_M", "%.2f" % rough)


ALL = ("stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold")

MATERIALS = {
    "thatch_layered": Material(surface(THATCH, 1.1, lib=LIB), 2.0, 0.16, "roof", ("stillmere", "hollow_plains"),
                               "Paglia spessa a strati, per tetti di capanne e fienili"),
    "cedar_shingles": Material(surface(SHINGLES, 1.0), 1.6, 0.08, "roof", ("cedar_deep", "stillmere", "narrows"),
                               "Scandole di cedro sovrapposte con punte sollevate, alcune argentate e muschiose"),
    "slate_scales": Material(surface(SLATE, 1.0), 1.6, 0.07, "roof", ("scrivenhold", "narrows", "eight_vales"),
                             "Lastre di ardesia irregolari grigio-azzurre, con venature ruggine e muschio, per tetti di città"),
    "terracotta_tiles": Material(
        surface(barrel(("8F5236", "BC7A48", "A5623E", "C29252"), "64493C", "D2A47C", 0.65, 0.72, 0.72, 0.06, (0.70, 0.65, 0.66)), 1.0),
        1.6, 0.11, "roof", ("hollow_plains", "narrows"), "Coppi di terracotta con muschio nei canali"),
    "glazed_tiles_dark": Material(
        surface(barrel(("3D4F62", "5C7690", "4C6076", "728A9C"), "383E48", "9DB2C0", 0.18, 0.30, 0.46, 0.06, (0.76, 0.77, 0.80)), 1.0),
        1.6, 0.11, "roof", ("eight_vales",), "Tegole curve invetriate grigio ardesia, per padiglioni e portali"),
    "wicker_weave": Material(surface(WICKER, 1.0), 1.2, 0.07, "roof", ALL,
                             "Vimini intrecciato su paletti, per recinti, graticci e ceste"),
    "canvas_patched": Material(surface(CANVAS, 0.9, lib=LIB), 2.4, 0.05, "roof", ALL,
                               "Tela grezza con cuciture e toppe, per tende, vele e teloni"),
    "iron_riveted": Material(
        surface(plate(("4B4A49", "65625E", "56534F", "716C66"), "A39C92", ("5C3E31", "87593F"), 0.52), 1.0),
        1.6, 0.05, "roof", ALL, "Lamiere di ferro martellate e rivettate con ruggine"),
    "bronze_riveted": Material(
        surface(plate(("624E34", "846A41", "705938", "8F7648"), "BEA26C", ("3F6E60", "77A08A"), 0.44, 0.49), 1.0),
        1.6, 0.05, "roof", ("scrivenhold", "eight_vales", "narrows"),
        "Lastre di bronzo martellato e rivettato con verderame"),
}
