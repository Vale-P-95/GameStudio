"""Scrivenhold, the city of scribes: its four grounds and its carved inlaid band.

Reference: the approved board scrivenhold-1-rocce-terreni. Each surface is one custom shader node in
the Material Maker graph (see family_roof.surface). Slab layouts are partitions of a wrapped grid,
computed here with a fixed seed and written into the shader as a table, so no two slabs are alike.
Texture top is world up for the two wall bands (scriven_quay_wall, scriven_chevron_band).
"""
import random

from common import Material
from family_roof import surface


def partition(n, sizes, seed):
    """Tiles an n x n wrapped grid with rectangles; returns [(x, y, w, h)] in cells."""
    rng = random.Random(seed)
    taken, rects = set(), []
    for y in range(n):
        for x in range(n):
            if (x, y) in taken:
                continue
            for w, h in rng.sample(sizes, len(sizes)) + [(1, 1)]:
                cells = {((x + i) % n, (y + j) % n) for i in range(w) for j in range(h)}
                if len(cells) == w * h and not cells & taken:
                    taken |= cells
                    rects.append((x, y, w, h))
                    break
    return rects


def tone(body, r, g, b):
    """Final tint that matches the mean colour of the approved swatch."""
    return body + "    col *= vec3(%.3f, %.3f, %.3f);\n" % (r, g, b)


def table(rects):
    """GLSL: finds the slab under `q` (cells) -> centre-relative position, half size, index."""
    rows = ", ".join("vec4(%d.0, %d.0, %d.0, %d.0)" % r for r in rects)
    return """
    vec4 slabs[%d] = {%s};
    vec2 lp = vec2(0.0), hs = vec2(0.5); float id = 0.0;
    for (int i = 0; i < %d; i++) {
        vec2 half_s = slabs[i].zw * 0.5;
        vec2 t = q - slabs[i].xy - half_s;
        t -= floor(t / GRID + 0.5) * GRID;
        if (abs(t.x) <= half_s.x && abs(t.y) <= half_s.y) { lp = t; hs = half_s; id = float(i); }
    }
""" % (len(rects), rows, len(rects))


# Written first in every body as macros: shared drawing of worn, hand painted stone.
#   BOX: signed distance inside a rounded rectangle (positive inside)
#   LINE: thin contour of a noise, used for cracks and chipped layers
STONE = """
    #define BOX(p, b, r) ((r) - length(max(abs(p) - (b) + (r), vec2(0.0))) - min(max(abs(p).x - (b).x + (r), abs(p).y - (b).y + (r)), 0.0))
    #define LINE(v, w) (1.0 - smoothstep(0.0, w, abs((v) - 0.5)))
    float fine = rf_f(uv, vec2(64.0, 64.0), 90.0);
    float mid = rf_f(uv, vec2(18.0, 18.0), 91.0);
    float broad = rf_f(uv, vec2(5.0, 5.0), 92.0);
    float stroke = rf_f(uv + (mid - 0.5) * 0.02, vec2(9.0, 22.0), 93.0);
    float chip = (rf_f(uv, vec2(30.0, 30.0), 94.0) - 0.5);
"""

# Street: narrow pavers in staggered columns between brass strips.
STREET = STONE + """
    const float COLS = 20.0;
    float warp_x = (rf_n(uv, vec2(5.0, 10.0), 1.0) - 0.5) * 0.10;
    float y = uv.y * 2.0 + 0.7 + (rf_n(uv, vec2(6.0, 2.0), 2.0) - 0.5) * 0.004;
    float band = mod(floor(y), 2.0);
    y = fract(y);                                         // one band is 1.8 m
    float m = y * 1.8;                                    // metres from the strip
    float cx = uv.x * COLS + warp_x;
    vec3 c = rf_cell(cx, 0.0, COLS, 0.34, 3.0);
    float dx = min(c.y, 1.0 - c.y) * c.z * 0.18;
    float dy, rid;
    float edge = 0.17;
    if (m > edge && m < 1.8 - edge + 0.04) {              // field of pavers
        float n = 5.0 + floor(rf_h(vec2(c.x, band), 4.0) * 3.0);
        float t = (m - edge) / (1.84 - 2.0 * edge) * n;
        float i = floor(t), best_a = 0.0, best_b = n;
        for (int k = -1; k <= 2; k++) {
            float e = i + float(k);
            float j = (e < 0.5 || e > n - 0.5) ? clamp(e, 0.0, n) : e + (rf_h(vec2(c.x + e * 31.0, band), 5.0) - 0.5) * 0.75;
            if (j <= t) best_a = max(best_a, j); else best_b = min(best_b, j);
        }
        dy = min(t - best_a, best_b - t) * (1.84 - 2.0 * edge) / n;
        rid = rf_h(vec2(c.x + 23.0 * band, floor(best_a * 8.0 + 0.5)), 6.0);
    } else {                                              // long kerb pavers on both sides of the strip
        float side = m < 0.9 ? 0.0 : 1.0;
        float mm = side < 0.5 ? m - 0.045 : 1.8 - m;
        vec3 l = rf_cell(uv.x * 8.0 + side * 0.43, band * 2.0 + side, 8.0, 0.7, 7.0);
        dx = min(l.y, 1.0 - l.y) * l.z * 0.45;
        dy = side < 0.5 ? min(mm, edge - m) : min(mm, m - (1.84 - edge));
        rid = rf_h(vec2(l.x, band * 2.0 + side), 8.0);
    }
    float corner = 0.026;
    vec2 cd = max(vec2(corner) - vec2(dx, dy), vec2(0.0));
    float d = corner - length(cd) + chip * 0.012 - 0.004;
    float joint = 1.0 - smoothstep(0.0, 0.006, d);
    float dome = smoothstep(0.0, 0.022, d);
    float worn = LINE(rf_f(uv, vec2(7.0, 7.0), 9.0), 0.014) * step(0.55, rf_h(vec2(rid * 91.0, 2.0), 10.0));
    h = 0.30 + 0.38 * dome + (rid - 0.5) * 0.20 + (mid - 0.5) * 0.14 + (fine - 0.5) * 0.05 - worn * 0.10;
    float r2 = rf_h(vec2(rid * 57.0, 1.0), 11.0);
    float warm = clamp(broad * 1.9 - 0.45 + (r2 - 0.5) * 0.9, 0.0, 1.0);
    col = mix(rf_hex(0x7C819A), rf_hex(0xB8917F), warm);
    col = mix(col, rf_hex(0x978E92), 0.35);
    col *= 0.82 + 0.44 * rid;
    col *= 0.86 + 0.30 * stroke;
    col = mix(col, rf_hex(0xD6C2AC), smoothstep(0.006, 0.014, d) * (1.0 - smoothstep(0.014, 0.030, d)) * 0.38);
    col = mix(col, rf_hex(0x5B4038), worn * 0.6);
    col = mix(col, rf_hex(0x553F3C), joint);
    h = mix(h, 0.14 + fine * 0.06, joint);
    rough = 0.72 + 0.20 * mid;
    float bd = 0.020 - abs(m - 0.022);                    // brass strip, half sunk
    if (bd > -0.012) {
        float brass = smoothstep(0.0, 0.004, bd);
        float polish = smoothstep(0.42, 0.66, rf_f(uv, vec2(9.0, 2.0), 12.0));
        float round_b = sqrt(clamp(bd / 0.020, 0.0, 1.0));
        vec3 metal = mix(rf_hex(0x8A5F2A), rf_hex(0xE3B45C), polish * 0.8 + 0.1) * (0.70 + 0.42 * round_b);
        metal *= 0.85 + 0.3 * rf_n(uv, vec2(14.0, 200.0), 13.0);
        col = mix(rf_hex(0x3E2A24), metal, brass);
        h = mix(0.12, 0.44 + 0.18 * round_b, brass);
        rough = mix(0.9, 0.42 - 0.12 * polish, brass);
    }
"""

MOSAIC_RECTS = partition(8, [(3, 2), (2, 2), (2, 2), (2, 1), (1, 2), (2, 3), (2, 2)], 11)

# Patchwork square: big blue, red and grey slabs, some replaced by small setts.
MOSAIC = STONE + """
    const float GRID = 8.0;                               // one cell is 0.5 m
    vec2 q = uv * GRID + (vec2(rf_n(uv, vec2(5.0, 5.0), 1.0), rf_n(uv, vec2(5.0, 5.0), 2.0)) - 0.5) * 0.16;
""" + table(MOSAIC_RECTS) + """
    float kind = rf_h(vec2(id, 1.0), SEED_K);
    float hue = fract(id * 0.618 + 0.13);                 // spreads the colours evenly
    float ang = (rf_h(vec2(id, 2.0), 3.0) - 0.5) * 0.07;
    vec2 p = vec2(cos(ang) * lp.x + sin(ang) * lp.y, -sin(ang) * lp.x + cos(ang) * lp.y);
    vec2 b = hs - 0.008;
    float sub = 0.0;
    bool small_setts = kind > 0.84 || (hs.x + hs.y < 1.1 && kind > 0.4);
    if (small_setts) {                                    // grid of little irregular setts
        vec2 n = floor(hs * 2.0 * 2.3 + 0.5);
        vec2 g = (p / hs * 0.5 + 0.5) * n;
        g.x += (rf_h(vec2(floor(g.y), id), 4.0) - 0.5) * 0.5 * step(0.5, g.x) * step(g.x, n.x - 0.5);
        vec2 gi = clamp(floor(g), vec2(0.0), n - 1.0);
        sub = gi.x + gi.y * 7.0 + 1.0;
        vec2 cs = hs / n;
        p = (g - gi - 0.5) * 2.0 * cs;
        float ja = (rf_h(vec2(sub, id), 5.0) - 0.5) * 0.16;
        p = vec2(p.x + ja * p.y, p.y - ja * p.x);
        b = cs * (0.96 + 0.08 * rf_h(vec2(sub, id), 6.0));
    } else if (kind < 0.30) {                             // slab broken in two or three
        float cut = (rf_h(vec2(id, 3.0), 7.0) - 0.5) * 0.5 * b.x;
        float along = p.x + (rf_n(uv, vec2(12.0, 12.0), 8.0) - 0.5) * 0.10;
        if (along < cut) { sub = 1.0; p.x = along - (cut - b.x) * 0.5; b.x = (cut + b.x) * 0.5; }
        else { sub = 2.0; p.x = along - (cut + b.x) * 0.5; b.x = (b.x - cut) * 0.5;
               float c2 = -0.2 * b.y;
               if (kind < 0.15) { if (p.y < c2) { sub = 3.0; p.y -= (c2 - b.y) * 0.5; b.y = (c2 + b.y) * 0.5; }
                                  else { p.y -= (c2 + b.y) * 0.5; b.y = (b.y - c2) * 0.5; } } }
        b -= 0.004;
    }
    float d = (BOX(p, b, (small_setts ? 0.05 : 0.05))) * 0.5 - 0.005 + chip * (small_setts ? 0.014 : 0.026);      // metres
    float rid = rf_h(vec2(id, sub), 9.0);
    float bev = small_setts ? 0.022 : 0.028;
    float dome = smoothstep(0.0, bev, d);
    float joint = 1.0 - smoothstep(0.0, 0.010, d);
    float layer_n = rf_f(uv + rid, vec2(4.0, 4.0), 10.0) + (mid - 0.5) * 0.12;
    float layer = small_setts ? 0.0 : smoothstep(0.500, 0.515, layer_n);
    float lip = small_setts ? 0.0 : LINE(layer_n - 0.008, 0.012) * smoothstep(0.25, 0.5, rf_n(uv, vec2(9.0, 9.0), 11.0));
    vec2 tilt = vec2(rf_h(vec2(id, sub), 12.0), rf_h(vec2(id, sub), 13.0)) - 0.5;
    h = 0.36 + 0.30 * dome + (rid - 0.5) * 0.22 + dot(tilt, p) * 0.12 + layer * 0.07 + (mid - 0.5) * 0.08 + (fine - 0.5) * 0.03;
    vec3 grey = mix(rf_hex(0x857E7E), rf_hex(0xA5937F), clamp(rid * 1.3 - 0.1 + (broad - 0.5), 0.0, 1.0));
    vec3 blue = mix(rf_hex(0x4A5C80), rf_hex(0x70829E), clamp(rid + (broad - 0.5) * 1.2, 0.0, 1.0));
    if (rf_h(vec2(id, 5.0), 14.0) > 0.86) blue = rf_hex(0x3A5490);
    vec3 red = mix(rf_hex(0x7E3C36), rf_hex(0x9A524A), rid);
    if (small_setts) { float s = rf_h(vec2(sub, id), 15.0); col = s < 0.42 ? mix(grey, blue, 0.65) : mix(grey, rf_hex(0xB79A80), s * 0.6); 
                       if (hue > 0.86) col = red * (0.85 + 0.4 * s); }
    else col = hue < 0.36 ? blue : (hue > 0.84 ? red : grey);
    col *= 0.72 + 0.34 * stroke + 0.26 * broad;
    col *= 0.94 + 0.10 * layer;
    col = mix(col, col * 0.5 + rf_hex(0xD8CDBE) * 0.5, smoothstep(0.010, 0.018, d) * (1.0 - smoothstep(0.018, 0.034, d)) * 0.55 * smoothstep(0.3, 0.6, mid));
    col = mix(col, col * vec3(0.55, 0.47, 0.50), lip * 0.8);
    h -= lip * 0.06;
    float dirt = smoothstep(0.50, 0.66, rf_f(uv, vec2(6.0, 6.0), 16.0));
    vec3 jc = mix(rf_hex(0x4A3532), rf_hex(0x8E6238), dirt * 0.8) * (0.8 + 0.4 * fine);
    col = mix(col, jc, joint);
    h = mix(h, 0.16 + 0.10 * fine + dirt * 0.06, joint);
    rough = 0.62 + 0.22 * mid + joint * 0.15 - (hue < 0.36 && !small_setts ? 0.12 : 0.0);
""".replace("SEED_K", "21.0")

# Quay wall: broad coping, ashlar, ledge, hanging algae and the wet foot under the waterline.
QUAY = STONE + """
    float m = uv.y * 2.4 + (rf_n(uv, vec2(5.0, 1.0), 1.0) - 0.5) * 0.02;       // metres from the top
    float top, bot, n, base, proud;
    float row;
    if (m < 0.44)      { row = 0.0; top = 0.0;  bot = 0.44; n = 2.0; proud = 0.70; }
    else if (m < 0.66) { row = 1.0; top = 0.44; bot = 0.66; n = 2.0; proud = 0.56; }
    else if (m < 1.10) { row = 2.0; top = 0.66; bot = 1.10; n = 3.0; proud = 0.34; }
    else if (m < 1.26) { row = 3.0; top = 1.10; bot = 1.26; n = 2.0; proud = 0.52; }
    else if (m < 1.66) { row = 4.0; top = 1.26; bot = 1.66; n = 3.0; proud = 0.32; }
    else if (m < 2.02) { row = 5.0; top = 1.66; bot = 2.02; n = 4.0; proud = 0.30; }
    else               { row = 6.0; top = 2.02; bot = 2.40; n = 3.0; proud = 0.28; }
    float jr = row == 1.0 ? 0.0 : row;                    // the coping's front shares its joints
    vec3 c = rf_cell(uv.x * n + jr * 0.37 + (rf_n(uv, vec2(1.0, 24.0), 2.0) - 0.5) * 0.02, jr, n, 0.7, 3.0);
    float dx = min(c.y, 1.0 - c.y) * c.z * 2.4 / n;
    float dy = min(m - top, bot - m);
    float r = 0.05;
    float d = r - length(max(vec2(r) - vec2(dx, dy), vec2(0.0))) - 0.008 + chip * 0.026;
    float rid = rf_h(vec2(c.x, jr), 4.0);
    float joint = 1.0 - smoothstep(0.0, 0.010, d);
    float dome = smoothstep(0.0, 0.045, d);
    float crack = LINE(rf_f(uv, vec2(4.0, 3.0), 5.0), 0.007) * smoothstep(0.66, 0.76, rf_n(uv, vec2(4.0, 5.0), 6.0));
    float tool = rf_f(uv, vec2(12.0, 60.0), 7.0);
    h = proud - 0.16 + 0.17 * dome + (rid - 0.5) * 0.09 + (mid - 0.5) * 0.09 + (tool - 0.5) * 0.06 - crack * 0.10;
    col = mix(rf_hex(0x887570), rf_hex(0xAE917C), clamp(rid * 0.9 + (broad - 0.5) * 1.1 + 0.1, 0.0, 1.0));
    if (row == 0.0) col = mix(col, rf_hex(0xC5A58A), 0.65);
    if (row == 1.0) col = mix(col, rf_hex(0x7B6C68), 0.55);
    if (row == 3.0) col = mix(col, rf_hex(0xB49680), 0.4);
    col *= 0.86 + 0.30 * stroke;
    col = mix(col, rf_hex(0xE4CDB2), smoothstep(0.008, 0.016, d) * (1.0 - smoothstep(0.016, 0.036, d)) * 0.5 * (row > 3.5 ? 0.3 : 1.0));
    col = mix(col, rf_hex(0x4E3834), max(joint, crack * 0.8));
    h = mix(h, proud - 0.24, joint);
    float under = (row == 2.0 || row == 4.0) ? 1.0 - smoothstep(0.0, 0.14, m - top) : 0.0;
    col = mix(col, col * vec3(0.62, 0.55, 0.78), under * 0.8);
    // damp streaks, then the soaked foot, bluish and dark
    float wet = smoothstep(1.48, 1.72, m + (rf_f(uv, vec2(7.0, 2.0), 8.0) - 0.5) * 0.35);
    float fade = smoothstep(2.40, 2.25, m);               // so the bottom meets the next coping cleanly
    col = mix(col, col * vec3(0.44, 0.52, 0.60) + vec3(0.015, 0.035, 0.05), wet);
    rough = 0.80 + 0.14 * mid - wet * 0.45;
    // algae: tufted beard with ragged top and long drips, thicker on ledge and waterline
    float rag = rf_f(uv, vec2(11.0, 6.0), 9.0), hair = rf_f(uv, vec2(56.0, 34.0), 10.0);
    float a1 = (1.0 - smoothstep(0.0, 0.17, abs(m - 1.60 - (rag - 0.5) * 0.36))) * 1.1;
    float a2 = (1.0 - smoothstep(0.0, 0.10, abs(m - 1.10 - (rag - 0.5) * 0.10))) * smoothstep(0.40, 0.62, rf_f(uv, vec2(6.0, 1.0), 11.0));
    float drip = smoothstep(0.62, 0.74, rf_n(uv, vec2(17.0, 1.0), 12.0)) * smoothstep(1.6, 1.75, m) * (1.0 - smoothstep(1.85, 2.20, m));
    float climb = smoothstep(0.66, 0.80, rf_n(uv, vec2(13.0, 1.0), 13.0)) * smoothstep(0.72, 1.05, m) * (1.0 - smoothstep(1.05, 1.15, m));
    float alg = max(max(a1, a2), max(drip * 0.8, climb * 0.75)) + (hair - 0.5) * 0.7 + (mid - 0.5) * 0.5;
    float am = smoothstep(0.40, 0.66, alg);
    vec3 green = mix(rf_hex(0x33491F), rf_hex(0x7A8F38), clamp(hair * 1.5 - 0.25 + (mid - 0.5) * 0.6, 0.0, 1.0));
    green *= mix(1.0, 0.62, smoothstep(1.62, 1.95, m));
    col = mix(col, green, am);
    h += am * (0.07 + 0.22 * (hair - 0.3)) * 0.9;
    rough = mix(rough, 0.55, am);
"""

RUIN_RECTS = partition(8, [(3, 3), (3, 2), (2, 3), (2, 2), (3, 3), (2, 2)], 29)

# Neglected paving: broad sunken slabs, sand in the gaps, broad-leaved weeds, pebbles, brick shards.
RUIN = STONE + """
    const float GRID = 8.0;                               // one cell is 0.5 m
    vec2 wob = vec2(rf_f(uv, vec2(3.0, 3.0), 1.0), rf_f(uv, vec2(3.0, 3.0), 2.0)) - 0.5;
    vec2 q = uv * GRID + wob * 1.5 + vec2(sin(uv.y * 6.28318), sin(uv.x * 6.28318)) * 0.30;
""" + table(RUIN_RECTS) + """
    float ang = (rf_h(vec2(id, 2.0), 3.0) - 0.5) * 0.16;
    vec2 p = vec2(cos(ang) * lp.x + sin(ang) * lp.y, -sin(ang) * lp.x + cos(ang) * lp.y);
    float open_n = rf_f(uv, vec2(3.0, 3.0), 4.0);
    float gap = 0.030 + 0.24 * smoothstep(0.55, 0.74, open_n);
    float d = (BOX(p, hs, 0.32)) * 0.5 - gap + chip * 0.045 + (mid - 0.5) * 0.05;
    // one slab in three is split by a long crack: each half sinks on its own
    float cr_n = rf_h(vec2(id, 3.0), 5.0);
    float ca = cr_n * 6.28318;
    float cl = dot(p, vec2(cos(ca), sin(ca))) + (rf_f(uv, vec2(7.0, 7.0), 6.0) - 0.5) * 0.55;
    float half_id = 0.0;
    if (cr_n > 0.35 && hs.x * hs.y > 0.9) { d = min(d, abs(cl) * 0.5 - 0.006); half_id = step(0.0, cl); }
    float rid = rf_h(vec2(id, half_id), 7.0);
    float joint = 1.0 - smoothstep(0.0, 0.014, d);
    float dome = smoothstep(0.0, 0.055, d);
    float layer_n = rf_f(uv + rid * 0.5, vec2(3.0, 3.0), 8.0) + (mid - 0.5) * 0.10;
    float layer = smoothstep(0.500, 0.515, layer_n);
    float lip = LINE(layer_n - 0.006, 0.009) * smoothstep(0.30, 0.55, rf_n(uv, vec2(7.0, 7.0), 9.0));
    vec2 tilt = vec2(rf_h(vec2(id, half_id), 10.0), rf_h(vec2(id, half_id), 11.0)) - 0.5;
    float hstone = 0.40 + 0.20 * dome + (rid - 0.5) * 0.14 + dot(tilt, p) * 0.10 + layer * 0.06 + (mid - 0.5) * 0.09 + (fine - 0.5) * 0.03 - lip * 0.05;
    vec3 stone = mix(rf_hex(0x8D8583), rf_hex(0xAA9A86), clamp(rid * 0.9 + (broad - 0.5) * 1.3 + 0.05, 0.0, 1.0));
    if (mod(id, 9.0) == 4.0) stone = mix(rf_hex(0x686D84), rf_hex(0x85878F), broad);
    stone *= 0.88 + 0.28 * stroke;
    stone *= 0.97 + 0.08 * layer;
    stone = mix(stone, rf_hex(0xD9CAB4), smoothstep(0.012, 0.022, d) * (1.0 - smoothstep(0.022, 0.050, d)) * 0.38 * smoothstep(0.3, 0.6, mid));
    stone = mix(stone, stone * vec3(0.55, 0.47, 0.47), lip * 0.75);
    float pit = smoothstep(0.90, 0.95, rf_n(uv, vec2(44.0, 44.0), 12.0));
    stone *= 1.0 - pit * 0.30; hstone -= pit * 0.05;
    // earth: warm sand, dark where it touches the slab
    vec3 earth = mix(rf_hex(0x8C6440), rf_hex(0xB88C5C), clamp(rf_f(uv, vec2(10.0, 10.0), 13.0) * 1.6 - 0.3, 0.0, 1.0)) * (0.84 + 0.32 * fine);
    earth = mix(rf_hex(0x4A3430), earth, smoothstep(0.004, 0.05, -d) * 0.9 + 0.1 * step(d, 0.0));
    float hearth = 0.22 + 0.12 * mid + 0.07 * fine + 0.05 * smoothstep(0.0, 0.10, -d);
    col = mix(stone, earth, joint);
    h = mix(hstone, hearth, joint);
    float dust = smoothstep(0.52, 0.70, open_n + (mid - 0.5) * 0.4) * (1.0 - smoothstep(0.02, 0.20, d));
    col = mix(col, rf_hex(0xB08A5E) * (0.85 + 0.3 * fine), dust * 0.55 * (1.0 - joint));
    rough = 0.78 + 0.18 * mid;
    // pebbles and brick shards: three sizes, mostly where the ground is open
    for (int s = 0; s < 3; s++) {
        float f = s == 0 ? 9.0 : (s == 1 ? 15.0 : 26.0);
        vec2 g = uv * f;
        for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
            vec2 ci = floor(g) + vec2(float(i), float(j)), w = mod(ci, f);
            float fs = float(s) * 10.0;
            vec2 ctr = ci + 0.2 + 0.6 * vec2(rf_h(w, 20.0 + fs), rf_h(w, 21.0 + fs));
            float o = rf_f(ctr / f, vec2(3.0, 3.0), 4.0);
            if (rf_h(w, 22.0 + fs) > 0.025 + 0.40 * smoothstep(0.50, 0.66, o) * (s == 0 ? 0.6 : 1.0)) continue;
            float a = rf_h(w, 23.0 + fs) * 6.28318;
            vec2 v = g - ctr; v = vec2(cos(a) * v.x + sin(a) * v.y, -sin(a) * v.x + cos(a) * v.y);
            bool brick = s == 0 && rf_h(w, 24.0) > 0.76;
            float size = (0.20 + 0.16 * rf_h(w, 25.0 + fs));
            float e, facet;
            if (brick) { e = 1.0 - max(abs(v.x + v.y * 0.15) / (size * 1.25), abs(v.y) / (size * 0.72)); facet = min(1.0, e * 5.0); }
            else { e = 1.0; for (int k = 0; k < 6; k++) { float t = float(k) * 1.0472 + rf_h(w, 30.0 + float(k)) * 0.7;
                   e = min(e, 1.0 - dot(v, vec2(cos(t), sin(t))) / (size * (0.75 + 0.4 * rf_h(w, 40.0 + float(k))))); }
                   facet = min(1.0, e * 2.6); }
            e += chip * 0.18;
            if (e <= 0.0) continue;
            float tall = (s == 0 ? 0.24 : (s == 1 ? 0.17 : 0.10));
            float nh = min(h, 0.62) + tall * facet;
            float tone = rf_h(w, 26.0 + fs);
            vec3 pc = brick ? mix(rf_hex(0x8A3128), rf_hex(0xB04A3C), tone) : mix(rf_hex(0x7A7888), rf_hex(0xA8957F), tone);
            pc *= 0.80 + 0.28 * facet + 0.12 * (v.y < 0.0 ? 1.0 : -0.6) * (1.0 - facet);
            if (brick) pc *= 1.0 - 0.45 * (1.0 - smoothstep(0.0, 0.05, abs(v.x - size * 0.2)));
            col = mix(rf_hex(0x3E2C2B), pc * (0.86 + 0.28 * mid), smoothstep(0.0, 0.14, e));
            h = max(h, nh);
        }
    }
    // weeds: short bent broad leaves, grouped along the joints and the open earth
    const float F = 18.0;
    vec2 g = uv * F + (vec2(mid, broad) - 0.5) * 0.25;
    float ltop = 0.0;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
        vec2 ci = floor(g) + vec2(float(i), float(j)), w = mod(ci, F);
        float patch_n = rf_f((ci + 0.5) / F, vec2(4.0, 4.0), 50.0);
        if (patch_n < 0.575) continue;
        float grow = smoothstep(0.575, 0.68, patch_n);
        for (int k = 0; k < 13; k++) {
            float fk = float(k);
            vec2 root = ci + vec2(rf_h(w, 60.0 + fk), rf_h(w, 70.0 + fk));
            float a = rf_h(w, 59.0) * 6.28318 + (rf_h(w, 80.0 + fk) - 0.5) * 4.2;
            float len = (0.42 + 0.52 * rf_h(w, 90.0 + fk)) * (0.6 + 0.4 * grow);
            vec2 v = g - root;
            float t = dot(v, vec2(cos(a), sin(a))) / len;
            if (t < 0.0 || t > 1.0) continue;
            float bend = (rf_h(w, 100.0 + fk) - 0.5) * 0.5;
            float s = dot(v, vec2(-sin(a), cos(a))) - bend * t * t * len;
            float wide = (0.066 + 0.036 * rf_h(w, 110.0 + fk)) * sin(3.14159 * pow(t, 0.65)) + 0.006;
            float e = 1.0 - abs(s) / wide;
            if (e <= 0.0) continue;
            float z = 0.46 + 0.30 * sin(t * 2.2) * (0.6 + 0.6 * rf_h(w, 120.0 + fk)) + 0.06 * sqrt(e);
            z -= 0.55 * smoothstep(0.03, 0.17, d);        // leaves do not grow in the middle of a slab
            if (z < h || z < ltop) continue;
            ltop = z; h = z;
            vec3 leaf = mix(rf_hex(0x4A6426), rf_hex(0x93A648), clamp(0.15 + 0.55 * t + 0.4 * (rf_h(w, 130.0 + fk) - 0.4), 0.0, 1.0));
            leaf *= (s > 0.0 ? 1.06 : 0.86);
            col = mix(leaf * 0.45, leaf, smoothstep(0.0, 0.28, e));
            rough = 0.62;
        }
    }
"""

# Carved band of the fountains: stepped mouldings, chevrons, diamonds and blue inlay with brass.
CHEVRON = STONE + """
    float m = uv.y * 2.0 + (rf_n(uv, vec2(4.0, 1.0), 1.0) - 0.5) * 0.008;      // metres from the top
    float x = uv.x * 2.0;
    col = mix(rf_hex(0x8B7F7C), rf_hex(0xB39A86), clamp(broad * 1.8 - 0.4, 0.0, 1.0));
    float base = 0.4, dy = 1.0, tint = 0.0, row = 0.0;
    // profile: rounded lip, cove, carved field, three steps, foot
    if (m < 0.26)      { row = 0.0; float t = m / 0.26; base = 0.62 + 0.26 * sqrt(max(0.0, 1.0 - pow(abs(t * 2.0 - 1.0), 2.5))); dy = min(m, 0.26 - m); }
    else if (m < 0.36) { row = 1.0; float t = (m - 0.26) / 0.10; base = 0.24 + 0.16 * t * t; dy = min(m - 0.26, 0.36 - m); tint = 0.8 * (1.0 - t); }
    else if (m < 1.14) { row = 2.0; base = 0.52; dy = min(m - 0.36, 1.14 - m); }
    else if (m < 1.24) { row = 3.0; base = 0.24; dy = min(m - 1.14, 1.24 - m); tint = 0.7; }
    else if (m < 1.46) { row = 4.0; float t = (m - 1.24) / 0.22; base = 0.50 + 0.18 * sqrt(max(0.0, 1.0 - pow(abs(t * 2.0 - 1.0), 2.5))); dy = min(m - 1.24, 1.46 - m); }
    else if (m < 1.70) { row = 5.0; base = 0.46; dy = min(m - 1.46, 1.70 - m); tint = 0.28 * (1.0 - smoothstep(0.0, 0.10, m - 1.46)); }
    else               { row = 6.0; float t = (m - 1.70) / 0.30; base = 0.58 + 0.12 * sqrt(max(0.0, 1.0 - pow(abs(t * 2.0 - 1.0), 3.0))); dy = min(m - 1.70, 2.0 - m); }
    float jr = row == 1.0 ? 0.0 : (row == 3.0 ? 2.0 : row);
    float jx, rid;
    if (row == 2.0 || row == 3.0) { jx = 0.5 - abs(fract(uv.x + 0.02) - 0.5); jx *= 2.0; rid = 0.55; }
    else { vec3 c = rf_cell(uv.x * 2.0 + jr * 0.31, jr, 2.0, 0.5, 3.0); jx = min(c.y, 1.0 - c.y) * c.z; rid = rf_h(vec2(c.x, jr), 4.0); }
    float r = 0.03;
    float d = r - length(max(vec2(r) - vec2(jx, dy), vec2(0.0))) - 0.004 + chip * 0.018;
    float dome = smoothstep(0.0, 0.028, d), joint = 1.0 - smoothstep(0.0, 0.007, d);
    h = base - 0.12 + 0.12 * dome + (rid - 0.5) * 0.06 + (mid - 0.5) * 0.07 + (fine - 0.5) * 0.03;
    col *= 0.90 + 0.22 * rid;
    rough = 0.76 + 0.16 * mid;
    float groove = 0.0, shine = 0.0, blue = 0.0, gold = 0.0;
    if (row == 2.0) {
        float wx = x + (rf_n(uv, vec2(12.0, 12.0), 5.0) - 0.5) * 0.008;
        float wy = m - 0.75 + (rf_n(uv, vec2(12.0, 12.0), 6.0) - 0.5) * 0.008;
        float cell = floor(wx);                           // two motifs of 1 m: carved and inlaid
        vec2 v = vec2(fract(wx) - 0.5, wy);
        float dm = abs(v.x) + abs(v.y);                   // diamond distance
        float w = 0.017;
        bool inlaid = mod(cell, 2.0) > 0.5;
        #define RING(at) (1.0 - smoothstep(w * 0.55, w * 1.25, abs((dm - (at)) * 0.7071)))
        groove = max(RING(0.33), inlaid ? 0.0 : max(RING(0.23), RING(0.11)));
        if (dm > 0.36) groove = max(groove, max(RING(0.42), max(RING(0.51), RING(0.60))) * step(abs(v.y), 0.285));
        if (dm < 0.11 && !inlaid) h -= 0.12;
        if (dm > 0.36) h += 0.05 * step(0.42, dm) * step(dm, 0.51) * step(abs(v.y), 0.285);
        groove = max(groove, 1.0 - smoothstep(0.008, 0.016, abs(abs(wy) - 0.315)));
        if (inlaid) {
            blue = 1.0 - smoothstep(0.262, 0.272, dm);
            gold = (1.0 - smoothstep(0.010, 0.017, abs(dm - 0.278) * 0.7071));
            float star = pow(abs(v.x), 0.62) + pow(abs(v.y), 0.62);   // four pointed star
            gold = max(gold, 1.0 - smoothstep(0.300, 0.325, star));
        }
    }
    col *= 0.86 + 0.30 * stroke;
    col = mix(col, col * vec3(0.52, 0.47, 0.76), tint);
    if (row > 3.5) col = mix(col, col * vec3(0.78, 0.76, 0.98), 0.5 * smoothstep(1.3, 1.95, m) * (1.0 - smoothstep(1.96, 2.0, m)));
    col = mix(col, rf_hex(0xE0CDB6), smoothstep(0.005, 0.012, d) * (1.0 - smoothstep(0.012, 0.028, d)) * 0.42 * smoothstep(0.3, 0.6, mid));
    float crack = LINE(rf_f(uv, vec2(4.0, 4.0), 7.0), 0.006) * smoothstep(0.52, 0.62, rf_n(uv, vec2(5.0, 5.0), 8.0));
    h -= groove * 0.20 + crack * 0.10;
    col = mix(col, rf_hex(0x57423F), max(max(joint, crack * 0.7), groove * 0.80));
    h = mix(h, base - 0.20, joint);
    vec3 enamel = mix(rf_hex(0x2B4482), rf_hex(0x4A6AA6), clamp(stroke * 1.6 - 0.3, 0.0, 1.0));
    col = mix(col, enamel, blue); h = mix(h, 0.40 + (mid - 0.5) * 0.04, blue); rough = mix(rough, 0.34, blue);
    vec3 brass = mix(rf_hex(0x9A6A2C), rf_hex(0xE8BC66), clamp(mid * 2.0 - 0.45, 0.0, 1.0));
    col = mix(col, brass, gold); h = mix(h, 0.60, gold); rough = mix(rough, 0.36, gold);
"""

CITY = ("scrivenhold",)
MATERIALS = {
    "scriven_street": Material(surface(tone(STREET, 1.02, 1.11, 1.07)), 3.6, 0.05, "land_scriven", CITY,
        "Selciato a colonne sfalsate con liste d'ottone incassate: strade principali della città.", 0.45),
    "scriven_mosaic": Material(surface(tone(MOSAIC, 1.0, 1.05, 1.03)), 4.0, 0.06, "land_scriven", CITY,
        "Piazza a lastre blu, rosse e grigie con riquadri di cubetti: piazze e cortili.", 0.45),
    "scriven_quay_wall": Material(surface(tone(QUAY, 0.92, 0.98, 0.98)), 2.4, 0.12, "land_scriven", CITY,
        "Muro di banchina: cimasa, conci, cordolo, alghe e piede bagnato; l'alto del tassello è il bordo del molo.", 0.45),
    "scriven_ruin": Material(surface(tone(RUIN, 1.05, 1.09, 1.08)), 4.0, 0.10, "land_scriven", CITY + ("hollow_plains",),
        "Lastricato in rovina: lastroni spaccati, terra sabbiosa, erbacce, ciottoli e cocci di mattone.", 0.45),
    "scriven_chevron_band": Material(surface(tone(CHEVRON, 0.84, 0.88, 0.84)), 2.0, 0.09, "land_scriven", CITY,
        "Fascia scolpita a rombi e galloni con intarsio blu e ottone: vasche, basamenti, parapetti.", 0.45),
}
