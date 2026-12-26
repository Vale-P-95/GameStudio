"""Faces of dressed and weathered stone for the building atlases of Scrivenhold and the Narrows.

A face has no joints: every block is real geometry and shows a random window of it, so there is no
landmark, only many medium marks. Each one is a custom shader node in the Material Maker graph (see
family_roof.surface). The tile is 2048 px and 1.86 m wide: PX is one texel of the atlas.

Broken edges are contours of a field made of flat triangles (sf_facet), which break in straight
splinters like stone. Dividing the field by its slope gives the distance from the edge in texels,
so bevels, lips and worn rims keep one width everywhere.
"""
from common import Material
from family_roof import STABLE, surface

LIB = STABLE + """
#define PX (1.0 / 2048.0)
// Noise of flat triangular facets on a sheared lattice (f: cells, k: whole cells of shear).
float sf_corner(vec2 i, vec2 f, float k, float s) {
    float wrap = floor(i.y / f.y);
    return rf_h(vec2(mod(i.x - wrap * k, f.x), i.y - wrap * f.y), s);
}
float sf_facet(vec2 uv, vec2 f, float k, float s) {
    vec2 p = vec2(uv.x * f.x + uv.y * k, uv.y * f.y);
    vec2 i = floor(p), t = fract(p);
    float a = sf_corner(i, f, k, s), d = sf_corner(i + vec2(1.0), f, k, s);
    if (t.x > t.y) {
        float b = sf_corner(i + vec2(1.0, 0.0), f, k, s);
        return a + (b - a) * t.x + (d - b) * t.y;
    }
    float c = sf_corner(i + vec2(0.0, 1.0), f, k, s);
    return a + (c - a) * t.y + (d - c) * t.x;
}
vec2 sf_warp(vec2 uv, float f, float px, float s) {
    return uv + (vec2(rf_f(uv, vec2(f), s), rf_f(uv, vec2(f), s + 9.0)) - 0.5) * px * 2.0 * PX;
}
// Nearest of the spots scattered on an n x n grid: (offset in radii, seed, radius in texels).
// Radii go from r.x to r.y texels; `share` of the cells hold one.
vec4 sf_spot(vec2 uv, float n, vec2 r, float share, float s) {
    vec2 p = uv * n, i = floor(p);
    vec4 best = vec4(9.0, 0.0, 0.0, 1.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(float(x), float(y)), w = mod(c, n);
        if (rf_h(w, s) > share) continue;
        float size = mix(r.x, r.y, pow(rf_h(w, s + 1.0), 1.7));
        vec2 at = c + 0.15 + 0.7 * vec2(rf_h(w, s + 2.0), rf_h(w, s + 3.0));
        vec2 o = (p - at) / n / PX / size;
        if (dot(o, o) < dot(best.xy, best.xy)) best = vec4(o, rf_h(w, s + 4.0), size);
    }
    return best;
}
vec2 sf_turn(vec2 v, float a) { return vec2(v.x * cos(a) - v.y * sin(a), v.x * sin(a) + v.y
    * cos(a)); }
// Straight fine scratches: n short lines a side, each with its own direction near `lean`.
float sf_scratch(vec2 uv, float n, float lean, float share, float s) {
    vec2 p = uv * n, i = floor(p);
    float best = 0.0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(float(x), float(y)), w = mod(c, n);
        if (rf_h(w, s) > share) continue;
        vec2 o = p - c - vec2(rf_h(w, s + 1.0), rf_h(w, s + 2.0));
        o = sf_turn(o, lean + (rf_h(w, s + 3.0) - 0.5) * 1.5);
        o.y += o.x * o.x * (rf_h(w, s + 4.0) - 0.5) * 0.4;
        float wide = (1.0 + 2.2 * rf_h(w, s + 5.0)) * PX * n;
        float run = 0.35 + 0.6 * rf_h(w, s + 6.0);
        best = max(best, (1.0 - smoothstep(0.3 * wide, wide, abs(o.y)))
            * (1.0 - smoothstep(0.3 * run, run, abs(o.x))));
    }
    return best;
}
// Its middle contour is the path of the cracks: long bends with short straight breaks.
float sf_split(vec2 uv) {
    vec2 w = sf_warp(uv, 40.0, 5.0, 50.0);
    return 0.5 + rf_n(w, vec2(4.0, 5.0), 51.0) * 0.72 + sf_facet(w, vec2(14.0, 17.0), -4.0,
        52.0) * 0.28;
}
// Terraces of a field: (level, texels above its lower edge, texels below the next one).
#define SF_EDGE(field, uv, steps, level, over, under) { \\
    float v0 = field(uv) * steps; \\
    vec2 ex = vec2(5.0 * PX, 0.0), ey = ex.yx; \\
    vec2 slope = vec2(field(uv + ex) - field(uv - ex), field(uv + ey) - field(uv - ey)) * steps; \\
    float g = max(length(slope) * 0.1, 0.0014); \\
    level = floor(v0); over = (v0 - level) / g; under = (level + 1.0 - v0) / g; }
"""

# Shared by the four bodies: crack (its floor), crack_lip (its worn shoulder), tooth (coarse grit),
# wear (breaks the pale and dark lines along the edges, so none is drawn like an outline).
MARKS = """
    float ck_a, ck_over, ck_under;
    SF_EDGE(sf_split, (uv + CRACK_AT), 1.0, ck_a, ck_over, ck_under)
    float ck = min(ck_over, ck_under), ck_w = rf_f(uv, vec2(9.0), 55.0);
    float ck_open = smoothstep(0.55, 0.66, rf_f(uv, vec2(5.0), 54.0));
    ck_open *= smoothstep(0.0022, 0.0045, 1.0 / (ck_over + ck_under));  // none on flat field
    float crack = (1.0 - smoothstep(0.3, 1.2 + 4.0 * ck_w * ck_w, ck)) * ck_open;
    float crack_lip = (1.0 - smoothstep(0.0, 20.0 * ck_w, ck)) * ck_open;
    float tooth = abs(rf_f(uv, vec2(44.0), 56.0) - 0.5) * 2.4
        + (rf_n(uv, vec2(150.0), 57.0) - 0.5) * 0.35;
    float wear = smoothstep(0.34, 0.66, rf_f(uv, vec2(17.0), 58.0));
"""

# --- the city: tooled limestone ------------------------------------------------------------------
LIMESTONE_LIB = LIB + """
float sf_flake(vec2 uv) {
    vec2 w = sf_warp(uv, 24.0, 9.0, 40.0);
    return sf_facet(w, vec2(6.0, 7.0), 3.0, 41.0) * 0.50
        + sf_facet(w, vec2(21.0, 19.0), 5.0, 42.0) * 0.27
        + rf_f(uv, vec2(5.0), 43.0) * 0.36 + 0.035;
}
"""
LIMESTONE = MARKS.replace("CRACK_AT", "0.0") + """
    float broad = rf_f(uv, vec2(4.0), 3.0), mid = rf_f(uv, vec2(15.0), 4.0);
    float grain = rf_f(uv, vec2(110.0), 5.0);
    // the mason's chisel: rows of slanting strokes, each its own depth, length and lean
    // in two overlapping passes, so no row ends on a line
    float groove = 0.0;
    float hand = (rf_f(uv, vec2(3.0), 6.0) - 0.5) * 3.0;
    for (int pass = 0; pass < 2; pass++) {
        float s = float(pass) * 20.0, rows = pass == 0 ? 15.0 : 11.0;
        float yb = uv.y * rows + (rf_f(uv, vec2(5.0, 3.0), 7.0 + s) - 0.5) * 1.3;
        float band = mod(floor(yb), rows), v = fract(yb);
        float lean = 2.2 + (rf_h(vec2(band, 1.0), 8.0 + s) - 0.5) * 1.6;
        float xs = uv.x * 84.0 + (v - 0.5) * lean + hand + (rf_n(uv, vec2(30.0), 9.0) - 0.5) * 0.35
            + rf_h(vec2(band, 3.0), 10.0 + s) * 84.0;
        vec2 who = vec2(mod(floor(xs), 84.0), band);
        float t = fract(xs), cut_at = 0.22 + 0.25 * rf_h(who, 11.0 + s), wide = 0.55 + 0.45
            * rf_h(who, 12.0 + s);
        float cut_v = t < cut_at ? t / cut_at : max(1.0 - (t - cut_at) / (wide - cut_at), 0.0);
        float top = 0.01 + 0.5 * rf_h(who, 13.0 + s), end = 0.99 - 0.35 * rf_h(who, 14.0 + s);
        cut_v *= smoothstep(top - 0.01, top + 0.05, v) * (1.0 - smoothstep(end - 0.22, end
            + 0.01, v));
        groove = max(groove, cut_v * (0.25 + 0.85 * rf_h(who, 15.0 + s)));
    }
    float kept = smoothstep(0.34, 0.58, rf_f(uv, vec2(5.0), 16.0) + (mid - 0.5) * 0.3);
    groove *= kept;
    // spots where a skin of stone has jumped off, one or two layers deep
    float level, over, under;
    SF_EDGE(sf_flake, uv, 7.0, level, over, under)
    float gone = clamp(level - 4.0, 0.0, 2.0);
    float rim = level >= 4.0 && level < 6.0 ? under : 999.0;
    float foot = level >= 5.0 && level < 7.0 ? over : 999.0;
    float bevel = 1.0 - smoothstep(0.0, 6.0 + 26.0 * wear, rim * (0.4 + 1.2 * mid));
    if (level >= 5.0) bevel = 1.0;                         // the shoulder goes on into the scar
    float scar = level >= 5.0 ? smoothstep(0.0, 12.0 + 40.0 * wear, over + (level - 5.0)
        * 99.0) : 0.0;
    groove *= 1.0 - scar;
    float hewn = sf_facet(sf_warp(uv, 30.0, 6.0, 44.0), vec2(34.0, 31.0), 9.0, 45.0);
    // fossils: ribbed shells, coiled shells and rings of sea lilies
    vec4 f = sf_spot(uv, 9.0, vec2(17.0, 50.0), 0.34, 20.0);
    float fr = length(f.xy), rock = 0.0, in_f = 0.0;
    vec2 fo = sf_turn(f.xy, f.z * 40.0);
    if (fr < 1.0) {
        float a = atan(fo.y, fo.x), kind = fract(f.z * 17.0);
        if (kind < 0.45) {
            vec2 q = fo + vec2(0.0, 0.75);
            float fan = atan(q.x, q.y), rr = length(q) / 1.65;
            in_f = (1.0 - smoothstep(0.62, 0.70, abs(fan))) * (1.0 - smoothstep(0.84, 0.92, rr))
                * smoothstep(0.02, 0.1, rr);
            rock = in_f * (0.45 + 0.35 * sin(rr * 3.0) + 0.28 * abs(sin(fan * 13.0)) - 0.14
                * step(0.8, fract(rr * 4.0)));
        } else if (kind < 0.75) {
            float coil = fract(log(max(fr, 0.03)) / 0.52 - a / 6.28318);
            in_f = 1.0 - smoothstep(0.86, 0.95, fr);
            rock = in_f * (0.25 + 0.75 * sin(coil * 3.14159) - 0.16
                * smoothstep(0.2, 0.8, sin(a * 21.0)));
        } else {
            in_f = 1.0 - smoothstep(0.50, 0.56, fr);
            rock = in_f * (0.8 - 0.55 * smoothstep(0.10, 0.02, abs(fr - 0.26)) - 0.9
                * smoothstep(0.12, 0.06, fr));
        }
        float shown = smoothstep(0.35, 0.6, rf_f(uv, vec2(20.0), 21.0) + 0.12);
        in_f *= shown; rock *= shown;
    }
    // pits: many small in nests, a few large and ragged
    vec2 pw = sf_warp(uv, 60.0, 11.0, 25.0);
    float nest = smoothstep(0.45, 0.62, rf_f(uv, vec2(7.0), 26.0));
    vec4 p1 = sf_spot(pw, 62.0, vec2(3.0, 11.0), 0.05 + 0.50 * nest, 27.0);
    vec4 p2 = sf_spot(sf_warp(uv, 44.0, 14.0, 32.0), 15.0, vec2(12.0, 38.0), 0.34, 31.0);
    p2.x *= 0.62;
    float pit = max(1.0 - smoothstep(0.35, 1.0, length(p1.xy)), 0.0) * 0.6;
    float pit2 = 1.0 - smoothstep(0.30, 1.0, length(p2.xy));

    h = 0.74 + (broad - 0.5) * 0.50 + (mid - 0.5) * 0.13;
    h -= groove * 0.17;
    h -= scar * (0.13 + 0.17 * smoothstep(0.0, 110.0, over)) + max(gone - 1.0, 0.0) * 0.10
        + bevel * 0.10 - scar * (hewn - 0.5) * 0.24 - scar * (tooth - 0.5) * 0.10;
    h = mix(h, h + rock * 0.13 - 0.02, in_f);
    h -= pit * 0.12 + pit2 * 0.22 + crack * 0.12 + crack_lip * 0.08;
    h += (grain - 0.5) * 0.13 - tooth * 0.075 * (1.0 - 0.5 * kept);

    float tone = rf_f(uv + 0.3, vec2(3.0), 60.0) * 0.7 + rf_f(uv, vec2(11.0), 61.0) * 0.3;
    col = rf_pick(clamp((tone - 0.25) * 2.0, 0.0, 1.0), rf_hex(0xA3978A), rf_hex(0xC2B294),
        rf_hex(0xB3A794), rf_hex(0xD6C6A2));
    col = mix(col, rf_hex(0xC59F66), smoothstep(0.55, 0.72,
        rf_f(sf_warp(uv, 8.0, 40.0, 62.0), vec2(5.0, 7.0), 63.0)) * 0.55);
    col = mix(col, rf_hex(0x8F8E98), smoothstep(0.55, 0.74, rf_f(uv, vec2(6.0, 4.0), 64.0)) * 0.50);
    col *= 0.90 + 0.22 * mid;
    col *= 1.0 - groove * 0.24;
    col *= 1.06 - tooth * 0.26;
    col = mix(col, col * 1.13, kept * (1.0 - smoothstep(0.0, 0.20, groove)) * 0.6 * (1.0 - scar));
    col = mix(col, mix(rf_hex(0xBDA57E), rf_hex(0xE4D2AC), clamp(hewn * 1.4 - 0.2, 0.0, 1.0)),
        scar * 0.45);
    col *= 1.0 - scar * (1.0 - smoothstep(10.0, 60.0, foot)) * 0.20 * wear;
    col = mix(col, rf_hex(0xEBDFC4), (1.0 - smoothstep(4.0, 22.0, rim))
        * smoothstep(1.0, 6.0, rim) * 0.60 * wear);
    col = mix(col, rf_hex(0xE4DAC6) * (0.72 + 0.34 * rock), in_f * 0.45);
    col = mix(col, rf_hex(0x6E5B4C), clamp(pit * 0.40 + pit2 * 0.40 + crack * 0.35, 0.0, 0.8));
    float lich = smoothstep(0.60, 0.66, rf_f(sf_warp(uv, 40.0, 14.0, 66.0), vec2(9.0),
        67.0) - 0.035);
    col = mix(col, mix(rf_hex(0xA8A48C), rf_hex(0xD2CDB8), grain), lich * 0.40);
    h += lich * (0.015 + (grain - 0.5) * 0.05);
    col *= 0.93 + 0.14 * grain;
    rough = 0.80 + 0.14 * grain;
"""

# --- the city: cleaved slate ---------------------------------------------------------------------
SLATE_LIB = LIB + """
float sf_leaf(vec2 uv) {
    vec2 w = sf_warp(uv, 20.0, 7.0, 40.0);
    return sf_facet(w, vec2(4.0, 7.0), 2.0, 41.0) * 0.55
        + sf_facet(w, vec2(9.0, 17.0), -4.0, 42.0) * 0.27
        + sf_facet(w, vec2(26.0, 43.0), 9.0, 43.0) * 0.07 + rf_f(uv, vec2(3.0, 4.0), 44.0) * 0.30;
}
"""
SLATE = MARKS.replace("CRACK_AT", "0.47") + """
    float broad = rf_f(uv, vec2(3.0, 4.0), 3.0), mid = rf_f(uv, vec2(13.0, 17.0), 4.0);
    float grain = rf_f(uv, vec2(100.0, 120.0), 5.0);
    float level, over, under, l2, o2, u2;
    SF_EDGE(sf_leaf, uv, 8.0, level, over, under)
    // the broken rim of a leaf shows the thinner leaves it is made of
    float w1 = 2.0 + 60.0 * pow(rf_n(uv, vec2(9.0, 11.0), 6.0), 2.5);
    float w2 = w1 + 90.0 * pow(rf_n(uv, vec2(7.0, 9.0), 7.0), 2.5);
    float rim = 0.45 * smoothstep(0.0, 4.0, over) + 0.30 * smoothstep(w1, w1 + 4.0, over)
        + 0.25 * smoothstep(w2, w2 + 4.0, over);
    float tint = rf_h(vec2(mod(level, 9.0), 1.0), 8.0);
    // rift lines run with the grain of the slate, never quite straight, fading in and out
    vec2 g1 = uv + vec2(0.0, (rf_f(uv, vec2(5.0), 9.0) - 0.5) * 0.09);
    float rift = rf_f(g1 + vec2(0.0, uv.x), vec2(9.0, 120.0), 10.0);
    float rift2 = rf_n(g1 + vec2(0.0, uv.x), vec2(5.0, 52.0), 11.0);
    float rifted = smoothstep(0.40, 0.62, rf_f(uv, vec2(5.0, 6.0), 12.0));
    float scratch = sf_scratch(uv, 13.0, 0.6, 0.35, 14.0);
    vec4 p = sf_spot(sf_warp(uv, 60.0, 5.0, 25.0), 30.0, vec2(4.0, 15.0), 0.22, 27.0);
    p.y *= 1.7;
    float pit = 1.0 - smoothstep(0.35, 1.0, length(p.xy));
    // a quartz thread fills some of the old cracks
    float quartz = (1.0 - smoothstep(3.0, 6.0, ck + 6.0 * (mid - 0.5)))
        * smoothstep(0.42, 0.34, rf_f(uv, vec2(5.0), 54.0));

    h = (level - 1.0 + rim) * 0.133 + (broad - 0.5) * 0.22 + 0.06;
    h += (mid - 0.5) * 0.07 + (rift2 - 0.5) * 0.055 * rifted + (rift - 0.5) * 0.06;
    h -= scratch * 0.035 + pit * 0.11 + crack * 0.08 + crack_lip * 0.05 + tooth * 0.05;
    h += quartz * 0.035 + (grain - 0.5) * 0.06;

    col = rf_pick(tint, rf_hex(0x76818F), rf_hex(0x8D98A3), rf_hex(0x82878F), rf_hex(0x98A2A6));
    col = mix(col, rf_hex(0x857F96), smoothstep(0.50, 0.70, rf_f(uv, vec2(4.0, 5.0), 60.0)) * 0.45);
    col = mix(col, rf_hex(0x7C9290), smoothstep(0.52, 0.70, rf_f(uv, vec2(5.0, 4.0), 61.0)) * 0.45);
    col *= 0.86 + 0.28 * mid;
    col *= 0.90 + 0.20 * rift;
    // iron water stands on the leaves and dries at their foot
    float rust = smoothstep(0.56, 0.70, rf_f(sf_warp(uv, 9.0, 30.0, 62.0), vec2(6.0, 8.0), 63.0));
    col = mix(col, rf_hex(0xA88A66), rust * (0.28 + 0.45 * (1.0 - smoothstep(0.0, 40.0, under))));
    float shade = (1.0 - smoothstep(0.0, 18.0, under)) * 0.55 + (1.0 - rim) * 0.30;
    col *= 1.0 - shade * 0.62 * (0.45 + 0.55 * wear);
    col *= 1.05 - tooth * 0.20;
    float worn = smoothstep(w2 * 0.3, w2 + 5.0, over) * (1.0 - smoothstep(w2 + 5.0, w2 + 30.0,
        over));
    col = mix(col, rf_hex(0xC3CACC), worn * wear * (0.35 + 0.50 * mid));
    col = mix(col, rf_hex(0xC2C8CB), scratch * 0.45);
    col = mix(col, rf_hex(0x4F5564), max(pit * 0.40, crack * 0.4));
    col = mix(col, rf_hex(0xD9D8D0), quartz * 0.75);
    float lich = smoothstep(0.62, 0.67, rf_f(sf_warp(uv, 40.0, 12.0, 66.0), vec2(8.0), 67.0));
    col = mix(col, mix(rf_hex(0xA2A8A0), rf_hex(0xC9CCC0), grain), lich * 0.45);
    col *= 0.94 + 0.12 * grain;
    rough = 0.62 + 0.20 * grain + 0.1 * lich;
"""

# --- the Narrows: boulder stone of the shore -----------------------------------------------------
SEA_LIB = LIB + """
float sf_hack(vec2 uv) {
    vec2 w = sf_warp(uv, 22.0, 9.0, 40.0);
    return sf_facet(w, vec2(6.0, 8.0), 3.0, 41.0) * 0.60
        + sf_facet(w, vec2(17.0, 19.0), -5.0, 42.0) * 0.24
        + rf_f(uv, vec2(3.0), 43.0) * 0.34;
}
"""
SEA_STONE = MARKS.replace("CRACK_AT", "0.0") + """
    float broad = rf_f(uv, vec2(3.0, 4.0), 3.0), mid = rf_f(uv, vec2(14.0, 17.0), 4.0);
    float grain = rf_f(uv, vec2(105.0), 5.0);
    // beds of the old sea floor: thick and thin, rolling, the soft ones washed back
    float roll = (rf_f(uv, vec2(3.0, 3.0), 6.0) - 0.5) * 3.6 + (mid - 0.5) * 0.35;
    vec3 bed = rf_cell(uv.y * 17.0 + roll, 0.0, 17.0, 0.85, 7.0);
    float hard = rf_h(vec2(bed.x, 1.0), 8.0), tint = rf_h(vec2(bed.x, 2.0), 8.0);
    float thick = bed.z * 120.0;                           // texels, about
    float near_top = bed.y * thick, near_low = (1.0 - bed.y) * thick;
    float bitten = (rf_f(uv, vec2(34.0, 28.0), 9.0) - 0.5) * 26.0;
    float body = smoothstep(0.0, 13.0, near_top + bitten * 0.5)
        * smoothstep(0.0, 20.0, near_low + bitten);
    float bedded = smoothstep(0.36, 0.56, rf_f(uv, vec2(4.0, 5.0), 10.0));
    float lam = rf_n(vec2(uv.x, uv.y + roll / 17.0), vec2(6.0, 136.0), 11.0);
    // broken corners: two levels of straight splinters
    float level, over, under;
    SF_EDGE(sf_hack, uv, 5.0, level, over, under)
    float step_lip = smoothstep(0.0, 6.0 + 18.0 * wear, over);
    // honeycomb of the salt, in nests
    float nest = smoothstep(0.51, 0.63, rf_f(uv, vec2(5.0, 6.0), 12.0));
    vec2 pw = sf_warp(uv, 50.0, 17.0, 25.0);
    vec4 p1 = sf_spot(pw, 34.0, vec2(9.0, 30.0), 0.03 + 0.80 * nest, 27.0);
    vec4 p2 = sf_spot(pw, 70.0, vec2(3.0, 9.0), 0.20, 31.0);
    float comb = 1.0 - smoothstep(0.25, 1.0, length(p1.xy)),
        pit = 1.0 - smoothstep(0.3, 1.0, length(p2.xy));
    // barnacles: little ribbed cones with a dark mouth, crowded in colonies
    vec4 b = sf_spot(uv, 44.0, vec2(13.0, 29.0), 0.95, 35.0);
    vec2 home = uv - b.xy * b.w * PX;                      // whole cones: asked at the centre
    float colony = step(0.60, rf_f(home + 0.37, vec2(5.0, 6.0), 13.0) + (b.z - 0.5) * 0.05);
    float br = length(b.xy) * (1.0 + 0.05 * sin(atan(b.y, b.x) * 5.0 + b.z * 20.0))
        + (mid - 0.5) * 0.4;
    float in_b = (1.0 - smoothstep(0.92, 1.0, br)) * colony;
    float mouth = 1.0 - smoothstep(0.20, 0.30, br);
    float ribs = 0.5 + 0.5 * cos(atan(b.y, b.x) * (8.0 + floor(b.z * 4.0)) + b.z * 9.0);
    float cone = in_b * ((1.0 - smoothstep(0.30, 1.0, br)) * 0.85 + 0.15 + 0.12 * ribs
        * smoothstep(0.3, 0.6, br)) * (1.0 - mouth);

    h = 0.30 + (broad - 0.5) * 0.36 + (level - 1.0 + step_lip) * 0.115;
    h += bedded * ((hard - 0.5) * 0.17 + (body - 1.0) * 0.15 + (lam - 0.5) * 0.05);
    h += (mid - 0.5) * 0.11;
    h -= comb * 0.20 + pit * 0.06 + crack * 0.11 + crack_lip * 0.08;
    h += (grain - 0.5) * 0.13 - tooth * 0.085;
    h = mix(h, h + 0.03 + cone * 0.16 - mouth * 0.05, in_b);

    col = rf_pick(tint * bedded + (1.0 - bedded) * 0.4, rf_hex(0x8C7F6C), rf_hex(0xA8967A),
        rf_hex(0x97897A), rf_hex(0xB9A583));
    col = mix(col, rf_hex(0x837F88), smoothstep(0.52, 0.70, rf_f(uv, vec2(4.0, 3.0), 60.0)) * 0.55);
    col = mix(col, rf_hex(0xB58C5A), smoothstep(0.56, 0.72,
        rf_f(sf_warp(uv, 9.0, 30.0, 62.0), vec2(5.0, 7.0), 63.0)) * 0.50);
    col *= 0.84 + 0.32 * mid;
    col *= 0.93 + 0.14 * lam;
    col *= 1.0 - bedded * (1.0 - body) * 0.34;
    col *= 1.0 - (1.0 - smoothstep(0.0, 16.0, under)) * 0.26 * wear;
    col *= 1.07 - tooth * 0.30;
    col = mix(col, rf_hex(0xD3C3A0), smoothstep(3.0, 12.0, over)
        * (1.0 - smoothstep(12.0, 34.0, over)) * 0.55 * wear);
    col = mix(col, rf_hex(0x5F5148), clamp(comb * 0.40 + pit * 0.30 + crack * 0.55, 0.0, 0.75));
    float green = smoothstep(0.52, 0.64, rf_f(uv, vec2(6.0), 65.0)) * smoothstep(0.62, 0.35, h);
    col = mix(col, mix(rf_hex(0x6B6B3C), rf_hex(0x8E8B50), grain), green * 0.65);
    // crusts of lichen: rounds with a raised rim, some grey, some orange
    vec4 l = sf_spot(sf_warp(uv, 30.0, 14.0, 66.0), 10.0, vec2(24.0, 80.0), 0.42, 67.0);
    float lr = length(l.xy) + (rf_f(uv, vec2(38.0), 68.0) - 0.5) * 1.3;
    float lich = (1.0 - smoothstep(0.86, 0.95, lr)) * (0.55 + 0.45 * smoothstep(0.35, 0.8, lr))
        * (1.0 - in_b);
    vec3 crust = l.z > 0.42 ? mix(rf_hex(0xA9AB92), rf_hex(0xCFCFB6),
        grain) : mix(rf_hex(0xAA8648), rf_hex(0xCDA860), grain);
    col = mix(col, crust, lich * 0.62 * (0.6 + 0.4 * grain));
    h += lich * (0.015 + 0.02 * smoothstep(0.6, 0.85, lr) + (grain - 0.5) * 0.05);
    col = mix(col, mix(rf_hex(0x9C907C), rf_hex(0xCBBFA6), clamp(cone * 1.1, 0.0, 1.0))
        * (0.86 + 0.18 * ribs), in_b * 0.92);
    col = mix(col, rf_hex(0x54483F), mouth * in_b * 0.60);
    col *= 0.93 + 0.14 * grain;
    rough = 0.82 + 0.12 * grain;
"""

# --- the Narrows: washed blue slab ---------------------------------------------------------------
SLAB_LIB = LIB + """
float sf_plane(vec2 uv) {
    vec2 w = sf_warp(uv, 18.0, 10.0, 40.0);
    return sf_facet(w, vec2(4.0, 5.0), 1.0, 41.0) * 0.55
        + sf_facet(w, vec2(14.0, 12.0), -4.0, 42.0) * 0.30
        + rf_f(uv, vec2(3.0), 43.0) * 0.30;
}
float sf_coat(vec2 uv) {
    vec2 w = sf_warp(uv, 26.0, 16.0, 70.0);
    return rf_f(w, vec2(6.0, 7.0), 71.0) * 0.8 + sf_facet(w, vec2(29.0, 31.0), 7.0, 72.0) * 0.2;
}
"""
SEA_SLAB = MARKS.replace("CRACK_AT", "0.27") + """
    float broad = rf_f(uv, vec2(3.0), 3.0), mid = rf_f(uv, vec2(14.0), 4.0),
        grain = rf_f(uv, vec2(105.0), 5.0);
    float level, over, under;
    SF_EDGE(sf_plane, uv, 6.0, level, over, under)
    float w1 = 2.0 + 80.0 * pow(rf_n(uv, vec2(8.0), 6.0), 2.5);
    float rim = 0.60 * smoothstep(0.0, 5.0, over) + 0.40 * smoothstep(w1, w1 + 6.0, over);
    // coats of blue wash: a skin with a lip, gone in places, brushed in crossing sweeps
    float worn_at = 1.0 - smoothstep(20.0, 60.0, over);
    float coat_v = sf_coat(uv) - worn_at * 0.10;
    vec2 cg = vec2(sf_coat(uv + vec2(2.0 * PX, 0.0)), sf_coat(uv
        + vec2(0.0, 2.0 * PX))) - coat_v - worn_at * 0.10;
    float cd = (coat_v - 0.40) / max(length(cg) * 0.5, 0.0004);  // texels inside the coat
    float coat = smoothstep(-1.5, 1.5, cd);
    vec2 turn = sf_warp(uv, 4.0, 150.0, 15.0);
    float brush_a = rf_f(turn + vec2(0.0, turn.x), vec2(5.0, 76.0), 16.0);
    float brush_b = rf_f(turn - vec2(0.0, turn.x * 2.0), vec2(6.0, 64.0), 17.0);
    float brush = mix(brush_a, brush_b, smoothstep(0.42, 0.58, rf_f(uv, vec2(4.0), 18.0)));
    float scratch = max(sf_scratch(uv, 9.0, 0.5, 0.45, 14.0),
        sf_scratch(uv, 17.0, -0.7, 0.25, 24.0));
    vec2 pw = sf_warp(uv, 60.0, 6.0, 25.0);
    vec4 p = sf_spot(pw, 40.0, vec2(4.0, 14.0), 0.10 + 0.4
        * smoothstep(0.5, 0.62, rf_f(uv, vec2(6.0), 26.0)), 27.0);
    float pit = 1.0 - smoothstep(0.3, 1.0, length(p.xy));
    vec4 k = sf_spot(sf_warp(uv, 40.0, 10.0, 28.0), 11.0, vec2(14.0, 44.0), 0.30, 29.0);
    float knock = 1.0 - smoothstep(0.5, 1.0, length(k.xy) + (mid - 0.5) * 0.7);

    h = (level - 1.0 + rim) * 0.17 + (broad - 0.5) * 0.22 + 0.10;
    h += (mid - 0.5) * 0.09;
    h += coat * (0.055 + (brush - 0.5) * 0.09) + (1.0 - coat)
        * (sf_facet(pw, vec2(37.0, 33.0), 8.0, 19.0) - 0.5) * 0.08;
    h -= pit * 0.10 + knock * 0.12 + scratch * 0.05 + crack * 0.10 + crack_lip * 0.07;
    h += (grain - 0.5) * 0.075 - tooth * (0.09 - 0.045 * coat);

    vec3 bare = rf_pick(rf_f(uv, vec2(7.0, 6.0), 60.0), rf_hex(0x6F7680), rf_hex(0x8A8C8E),
        rf_hex(0x9A958C), rf_hex(0x7E8894));
    vec3 wash = rf_pick(clamp(rf_f(uv, vec2(4.0, 5.0), 61.0) * 1.8 - 0.4, 0.0, 1.0),
        rf_hex(0x8FA3BC), rf_hex(0xA9B8CB), rf_hex(0xA2A9C2), rf_hex(0xBCC8D2));
    wash *= (0.80 + 0.40 * brush) * (0.90 + 0.18 * rf_h(vec2(level, 3.0), 62.0));
    col = mix(bare * (0.84 + 0.3 * mid), wash, coat * (0.80 + 0.2 * mid));
    col = mix(col, rf_hex(0xD5DDE4), coat * (1.0 - smoothstep(2.0, 13.0, cd)) * 0.50 * wear);
    col *= 1.0 - (1.0 - coat) * (1.0 - smoothstep(0.0, 12.0, -cd)) * 0.28;
    col *= 1.0 - (1.0 - smoothstep(0.0, 18.0, under)) * 0.40 * (0.3 + 0.7 * wear) - (1.0 - rim)
        * 0.22;
    col *= 1.05 - tooth * 0.22;
    float worn = smoothstep(w1 * 0.3, w1 + 6.0, over) * (1.0 - smoothstep(w1 + 6.0, w1 + 30.0,
        over));
    col = mix(col, rf_hex(0xCDD0CE), worn * wear * (0.30 + 0.5 * mid));
    float rust = smoothstep(0.58, 0.72, rf_f(sf_warp(uv, 9.0, 40.0, 62.0), vec2(5.0, 6.0), 63.0));
    col = mix(col, rf_hex(0xA48C74), rust * 0.42);
    float salt = smoothstep(0.55, 0.68, rf_f(sf_warp(uv, 20.0, 20.0, 64.0), vec2(7.0), 65.0))
        * smoothstep(0.35, 0.65, grain);
    col = mix(col, rf_hex(0xDDDFDE), salt * 0.50);
    col = mix(col, rf_hex(0xCBD2D8), scratch * 0.50);
    col = mix(col, rf_hex(0x545C6C), clamp(pit * 0.35 + knock * 0.25 + crack * 0.4, 0.0, 0.75));
    col *= 0.94 + 0.12 * grain;
    rough = 0.70 + 0.18 * grain;
"""

SCRIVEN, NARROWS = ("scrivenhold",), ("narrows",)
MATERIALS = {
    "face_city_limestone": Material(
        surface(LIMESTONE, lib=LIMESTONE_LIB), 1.86, 0.024, "face", SCRIVEN,
        "Faccia di concio in calcare lavorato: scalpellate, fossili e scaglie saltate.", 0.25),
    "face_city_slate": Material(
        surface(SLATE, lib=SLATE_LIB), 1.86, 0.024, "face", SCRIVEN,
        "Ardesia grigio-azzurra a spacco: fogli sottili a gradini, quarzo e ruggine.", 0.25),
    "face_sea_stone": Material(
        surface(SEA_STONE, lib=SEA_LIB), 1.86, 0.024, "face", NARROWS,
        "Pietra di scogliera a strati: alveoli del sale, balani e licheni.", 0.25),
    "face_sea_slab": Material(
        surface(SEA_SLAB, lib=SLAB_LIB), 1.86, 0.024, "face", NARROWS,
        "Lastra grigio-azzurra a calce: sfaldo a gradini, colore che si stacca, sale.", 0.25),
}
