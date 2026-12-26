"""Wall faces of the cold and coastal lands: salt-eaten limewash, mountain lime, sewn hides.

Continuous surfaces for the building atlases (atlas_volume.py). As in family_roof, each one is a
custom shader node inside the graph. Coats of plaster are Voronoi flakes: a coat is present or
missing cell by cell, and the distance to the nearest missing cell gives lips, bevels and dirt
their true width. All noise is periodic, except inside a hide, which has coordinates of its own.
Lengths are fractions of the tile: 0.001 is about 2 mm on the wall (2 px). Down is +y.
"""
from common import Material
from family_roof import STABLE, surface

LIB = STABLE + """
// Gradient noise, period f, 0..1 around 0.5: no blocks aligned to the grid as in value noise.
vec2 pc_g(vec2 i, float s) {
    float a = rf_h(i, s) * 6.28318;
    return vec2(cos(a), sin(a));
}
float pc_n(vec2 uv, vec2 f, float s) {
    vec2 p = uv * f; vec2 i = floor(p); vec2 t = p - i;
    vec2 w = t * t * t * (t * (t * 6.0 - 15.0) + 10.0);
    float a = dot(pc_g(mod(i, f), s), t);
    float b = dot(pc_g(mod(i + vec2(1.0, 0.0), f), s), t - vec2(1.0, 0.0));
    float c = dot(pc_g(mod(i + vec2(0.0, 1.0), f), s), t - vec2(0.0, 1.0));
    float d = dot(pc_g(mod(i + vec2(1.0, 1.0), f), s), t - vec2(1.0, 1.0));
    return clamp(0.5 + 0.72 * mix(mix(a, b, w.x), mix(c, d, w.x), w.y), 0.0, 1.0);
}
float pc_f(vec2 uv, vec2 f, float s) {
    return (pc_n(uv, f, s) + 0.5 * pc_n(uv, f * 2.0, s + 1.0) + 0.25 * pc_n(uv, f * 4.0, s + 2.0)
            + 0.125 * pc_n(uv, f * 8.0, s + 3.0)) / 1.875;
}
vec2 pc_warp(vec2 uv, float f, float s, float amount) {
    return uv + (vec2(pc_f(uv, vec2(f), s), pc_f(uv, vec2(f), s + 5.0)) - 0.5) * amount;
}
// Bell of width w around zero (pow of a negative number is undefined).
float pc_bell(float x, float w) { return exp(-(x * x) / (w * w)); }
// A coat broken in n x n flakes; a flake is missing where the slow noise `s` passes `limit`.
// x: signed distance to the border of the coat (positive on it), y: distance to the nearest crack
// between flakes, z: a random number of the flake, w: how close the flake is to falling off.
float pc_loose(vec2 cell, float n, vec2 slow, float s) {
    vec2 at = (cell + vec2(rf_h(mod(cell, n), s), rf_h(mod(cell, n), s + 1.0))) / n;
    return pc_f(at, slow, s + 2.0) + (rf_h(mod(cell, n), s + 9.0) - 0.5) * 0.10;
}
vec4 pc_flakes(vec2 uv, float n, vec2 slow, float s, float limit) {
    vec2 p = uv * n; vec2 i = floor(p);
    vec2 best = vec2(0.0), near = vec2(0.0);
    float d2 = 9.0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 r = c + vec2(rf_h(mod(c, n), s), rf_h(mod(c, n), s + 1.0)) - p;
        if (dot(r, r) < d2) { d2 = dot(r, r); best = c; near = r; }
    }
    float mine = pc_loose(best, n, slow, s);
    float crack = 1.0, border = 1.0;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
        vec2 c = best + vec2(float(x), float(y));
        if (x == 0 && y == 0) continue;
        vec2 r = c + vec2(rf_h(mod(c, n), s), rf_h(mod(c, n), s + 1.0)) - p;
        float d = dot(0.5 * (near + r), normalize(r - near));
        crack = min(crack, d);
        if ((pc_loose(c, n, slow, s) > limit) != (mine > limit)) border = min(border, d);
    }
    return vec4((mine > limit ? -border : border) / n, crack / n, rf_h(mod(best, n), s + 4.0),
        mine);
}
// Overlapping strokes of a trowel or a wide brush, n.x x n.y of them, about `size` long and wide.
// x: height (each pass has its own level and tilt and pushes a ridge aside), y: bristle marks,
// z: a random number of the stroke on top, w: the ridge alone. `soft`: how far the sides fade.
vec4 pc_strokes(vec2 uv, vec2 n, vec2 size, float turn, float soft, float s) {
    vec2 p = uv * n; vec2 i = floor(p);
    vec4 sum = vec4(0.0); float all = 0.0;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
        vec2 c = i + vec2(float(x), float(y)); vec2 k = mod(c, n);
        vec2 r = (p - c - vec2(rf_h(k, s), rf_h(k, s + 1.0))) / n;
        float a = (rf_h(k, s + 2.0) - 0.5) * turn + (rf_h(k, s + 3.0) > 0.72 ? 1.1 : 0.0);
        r = vec2(cos(a) * r.x + sin(a) * r.y, cos(a) * r.y - sin(a) * r.x);
        r.y += r.x * r.x * (rf_h(k, s + 4.0) - 0.5) * 3.0;           // the arm swings: an arc
        vec2 q = r / (size * (0.7 + 0.6 * rf_h(k, s + 5.0)));
        float wav = (rf_n(vec2(q.x * 0.5 + 9.0, q.y * 0.1 + 9.0), vec2(6.0), s + 6.0) - 0.5) * 0.4;
        float across = abs(q.y + wav * 0.5);
        float on = smoothstep(1.0, 1.0 - soft, across) * smoothstep(1.0, 0.45, abs(q.x) + wav);
        if (on <= 0.0) continue;
        float ridge = pc_bell(q.y * sign(rf_h(k, s + 7.0) - 0.5) + wav * 0.5 - 0.74, 0.13);
        float hair = rf_n(vec2(q.x * 0.22 + 5.0, q.y * 0.5 + 5.0) + rf_h(k, s + 8.0) * 7.0,
                          vec2(12.0, 26.0), s + 9.0);
        float w = on * exp(rf_h(k, s + 10.0) * 9.0);
        float lift = (rf_h(k, s + 11.0) - 0.5) * 0.7 + q.y * (rf_h(k, s + 12.0) - 0.5) * 0.7;
        sum += w * vec4(lift + ridge * 0.42, hair, rf_h(k, s + 13.0), ridge);
        all += w;
    }
    return all > 0.0 ? sum / all : vec4(0.0, 0.5, 0.5, 0.0);
}
"""

# Limewash over render over stone and brick, by the sea. Three coats, the outer ones curling up.
SALT = """
    float slow = pc_f(uv, vec2(3.0, 3.0), 1.0);
    float mid = pc_f(uv, vec2(9.0, 8.0), 2.0);
    float grain = pc_f(uv, vec2(90.0), 3.0);
    vec2 rag = pc_warp(pc_warp(uv, 9.0, 4.0, 0.045), 40.0, 6.0, 0.020);
    vec4 tr = pc_strokes(uv, vec2(7.0, 9.0), vec2(0.17, 0.066), 1.5, 0.40, 20.0);
    // the coats from the outside in: skin of limewash, old lime, sandy render
    vec4 skin = pc_flakes(rag, 19.0, vec2(4.0, 4.0), 30.0, 0.575);
    vec4 lime = pc_flakes(rag, 14.0, vec2(4.0, 4.0), 30.0, 0.660);
    vec4 rend = pc_flakes(rag, 17.0, vec2(4.0, 4.0), 30.0, 0.700);
    float onS = smoothstep(-0.0010, 0.0014, skin.x) , onL = smoothstep(-0.0014, 0.0018, lime.x);
    float onR = smoothstep(-0.0030, 0.0035, rend.x);
    onS *= onL;
    // what is under it: rubble with a few bricks
    vec2 wall = pc_warp(uv, 14.0, 8.0, 0.016);
    float row = floor(wall.y * 16.0);
    vec3 br = rf_cell(wall.x * 9.0 + mod(row, 2.0) * 0.5, mod(row, 16.0), 9.0, 0.7, 40.0);
    float fy = fract(wall.y * 16.0);
    float joint = min(min(br.y, 1.0 - br.y) * br.z / 9.0, min(fy, 1.0 - fy) / 16.0);
    float stone = smoothstep(0.002, 0.014, joint);
    float kind = rf_h(vec2(br.x, mod(row, 16.0)), 41.0);
    float hW = 0.12 + 0.20 * stone * (0.7 + 0.4 * kind) + (mid - 0.5) * 0.10 + (grain - 0.5) * 0.10;
    float hR = 0.36 + (mid - 0.5) * 0.16 + (grain - 0.5) * 0.13
               + 0.05 * exp(-max(rend.x, 0.0) / 0.008);
    float body = 0.60 + (slow - 0.5) * 0.36 + (mid - 0.5) * 0.32 + tr.x * 0.16;
    // near its border a coat has let go of the wall: it bends outwards, more in some places
    float curl = smoothstep(0.40, 0.62, pc_f(uv, vec2(11.0), 9.0));
    float lipL = exp(-max(lime.x, 0.0) / 0.013) * (0.35 + 0.65 * curl);
    float lipS = exp(-max(skin.x, 0.0) / 0.009) * (0.30 + 0.70 * curl);
    float hL = body + 0.22 * lipL + (grain - 0.5) * 0.045;
    float hS = body + 0.065 + 0.22 * lipL + 0.11 * lipS + (tr.y - 0.5) * 0.034 + (grain - 0.5)
        * 0.030;
    // blisters: skin still whole, swollen by the salt
    float blis = smoothstep(0.63, 0.74, pc_f(uv, vec2(15.0), 11.0));
    hS += blis * 0.075;
    // cracks around the flakes that are about to fall
    float tired = smoothstep(0.52, 0.60, lime.w) * smoothstep(0.43, 0.56, pc_n(uv, vec2(13.0),
        12.0));
    float crack = (1.0 - smoothstep(0.0005, 0.0022, lime.y)) * tired;
    float gape = exp(-lime.y / 0.007) * tired;
    float pit = smoothstep(0.69, 0.76, pc_f(uv, vec2(46.0), 13.0));
    float hC = mix(hL, hS, onS) + gape * 0.05 - crack * 0.26 - pit * 0.07;
    h = mix(mix(hW, hR, onR), hC, onL);

    vec3 cW = kind > 0.55 ? rf_pick(fract(kind * 7.0), rf_hex(0x9A5A40), rf_hex(0xB0704C),
                                    rf_hex(0xA4664A), rf_hex(0x8C5440))
                          : rf_pick(fract(kind * 9.0), rf_hex(0x857B6C), rf_hex(0x9A8E7A),
                                    rf_hex(0x77756E), rf_hex(0xA79A82));
    cW = mix(rf_hex(0x9C8769), cW, stone) * (0.82 + 0.56 * grain);
    vec3 cR = mix(rf_hex(0xA48660), rf_hex(0xC6A87C), mid) * (0.74 + 0.52 * grain);
    vec3 cL = mix(rf_hex(0xC9B696), rf_hex(0xDCCDB0), smoothstep(0.3, 0.7, mid)) * (0.94 + 0.12
        * grain);
    vec3 cS = mix(rf_hex(0xDDD3C2), rf_hex(0xF1EBDD), smoothstep(0.25, 0.75, slow * 0.5 + tr.z
        * 0.5));
    cS *= 0.94 + 0.07 * tr.y + 0.10 * (mid - 0.5);
    cS = mix(cS, rf_hex(0xC5C3BC), smoothstep(0.50, 0.70, pc_f(uv, vec2(5.0, 4.0), 14.0)) * 0.5);
    // layered edges: pale worn arris, shade under the lip
    vec3 worn = rf_hex(0xFBF5E8);
    cS = mix(cS, worn, exp(-max(skin.x, 0.0) / 0.0035) * 0.75);
    cL = mix(cL, worn, exp(-max(lime.x, 0.0) / 0.0040) * 0.55);
    cL *= 1.0 - 0.26 * exp(-max(-skin.x, 0.0) / 0.0060);
    cR = mix(cR, rf_hex(0xDCC39A), exp(-max(rend.x, 0.0) / 0.004) * 0.6);
    cR *= 1.0 - 0.42 * exp(-max(-lime.x, 0.0) / 0.0085);
    cW *= 1.0 - 0.28 * exp(-max(-rend.x, 0.0) / 0.010);
    col = mix(mix(cW, cR, onR), mix(cL, cS, onS), onL);
    col = mix(col, rf_hex(0x7A6148), crack * 0.75);
    col *= 1.0 - pit * 0.18;
    // salt: white crust that creeps out of the flaked places and dries in tide lines
    float tide = pc_f(uv, vec2(5.0, 6.0), 15.0) + (grain - 0.5) * 0.10 + (mid - 0.5) * 0.12;
    float line = exp(-abs(tide - 0.60) / 0.010) * smoothstep(0.45, 0.60, mid);
    float crust = smoothstep(0.60, 0.72, tide) * smoothstep(0.46, 0.62, pc_f(uv, vec2(60.0), 16.0));
    float salt = clamp(max(line * 0.8, crust), 0.0, 1.0);
    col = mix(col, rf_hex(0xFAF8F2), salt * 0.85);
    h += salt * (0.018 + 0.05 * pc_f(uv, vec2(120.0), 17.0));
    // rust that runs from old nails: a dark spot and a thin tail that widens and fades
    float rust = 0.0;
    for (int i = 0; i < 9; i++) {
        float fi = float(i);
        vec2 at = vec2((fi + rf_h(vec2(fi, 1.0), 50.0)) / 9.0, rf_h(vec2(fi, 2.0), 50.0));
        vec2 r = uv - at;
        r.x += (pc_f(uv, vec2(7.0, 9.0), 18.0) - 0.5) * 0.03;
        r.x -= floor(r.x + 0.5); r.y -= floor(r.y + 0.03);
        float len = 0.10 + 0.24 * rf_h(vec2(fi, 3.0), 50.0);
        float t = r.y / len;
        float wide = (0.0022 + 0.012 * clamp(t, 0.0, 1.0)) * (0.7 + 0.6 * mid);
        float tail = pc_bell(r.x, wide) * smoothstep(-0.02, 0.05, t) * (1.0 - smoothstep(0.0, 1.0,
            t));
        rust = max(rust, tail * (0.45 + 0.75 * pc_n(uv, vec2(110.0, 10.0), 19.0)));
        float nail = 1.0 - smoothstep(0.0025, 0.0050, length(r));
        rust = max(rust, nail); h -= nail * 0.10;
    }
    col = mix(col, col * rf_hex(0xDA9058), clamp(rust, 0.0, 1.0) * 0.85);
    rough = 0.86 + 0.10 * grain;
"""

# Lime put on by hand over earth: passes of the trowel, then a wide brush; nearly whole.
IVORY = """
    float slow = pc_f(uv, vec2(3.0, 2.0), 1.0);
    float mid = pc_f(uv, vec2(8.0, 9.0), 2.0);
    float grain = pc_f(uv, vec2(100.0), 3.0);
    vec2 soft = pc_warp(uv, 7.0, 4.0, 0.030);
    vec4 big = pc_strokes(soft, vec2(5.0, 8.0), vec2(0.24, 0.095), 0.9, 0.50, 20.0);
    vec4 fine = pc_strokes(soft, vec2(9.0, 15.0), vec2(0.14, 0.042), 0.8, 0.55, 60.0);
    vec2 rag = pc_warp(pc_warp(uv, 8.0, 5.0, 0.055), 50.0, 7.0, 0.012);
    vec4 chip = pc_flakes(rag, 29.0, vec2(6.0, 6.0), 31.0, 0.700);
    vec4 net = pc_flakes(rag, 5.0, vec2(3.0), 43.0, 9.0);
    float on = smoothstep(-0.0014, 0.0024, chip.x);
    float h0 = 0.62 + (slow - 0.5) * 0.50 + (mid - 0.5) * 0.30 + big.x * 0.23 + fine.x * 0.090;
    h0 += (big.y - 0.5) * 0.022 + (fine.y - 0.5) * 0.012 + (grain - 0.5) * 0.035;
    float where = smoothstep(0.50, 0.60, pc_f(uv, vec2(4.0, 5.0), 8.0));
    float hair = (1.0 - smoothstep(0.0003, 0.0015, net.y)) * where;
    float bevel = exp(-net.y / 0.0045) * where;
    vec4 net2 = pc_flakes(rag, 13.0, vec2(3.0), 47.0, 9.0);
    float where2 = where * smoothstep(0.53, 0.60, pc_f(uv, vec2(7.0), 9.0));
    hair = max(hair, (1.0 - smoothstep(0.0002, 0.0012, net2.y)) * where2 * 0.8);
    float pit = smoothstep(0.71, 0.77, pc_f(uv, vec2(40.0), 10.0));
    h0 += 0.05 * exp(-max(chip.x, 0.0) / 0.008) - bevel * 0.035 - hair * 0.16 - pit * 0.07;
    // the earth coat, with its chopped straw
    float straw = 0.0;
    for (int i = 0; i < 3; i++) {
        float fi = float(i);
        vec2 q = i == 0 ? uv : (i == 1 ? vec2(uv.x + 2.0 * uv.y, uv.y - 2.0 * uv.x) * 0.5
                                       : vec2(uv.x - 2.0 * uv.y, uv.y + 2.0 * uv.x) * 0.5);
        straw = max(straw, smoothstep(0.68, 0.76, pc_n(q, vec2(44.0, 260.0), 11.0 + fi)));
    }
    float hE = h0 - 0.32 + (mid - 0.5) * 0.10 + (grain - 0.5) * 0.12 + straw * 0.05;
    h = mix(hE, h0, on);

    col = mix(rf_hex(0xD6C9AC), rf_hex(0xF3EBD6), smoothstep(0.22, 0.78, 0.45 * slow + 0.35
        * big.z + 0.20 * fine.z));
    col *= 0.95 + big.x * 0.12 + fine.x * 0.08;
    col = mix(col, rf_hex(0xFFF9EA), clamp(big.w * 0.45 + fine.w * 0.25, 0.0, 1.0));
    col *= 0.95 + 0.06 * big.y + 0.05 * fine.y;
    col = mix(col, rf_hex(0xD9BE8E), smoothstep(0.54, 0.72, pc_f(uv, vec2(4.0, 3.0), 12.0)) * 0.50);
    col = mix(col, rf_hex(0xBDBBA6), smoothstep(0.54, 0.70, pc_f(uv, vec2(5.0, 3.0), 13.0)) * 0.45);
    // faint runs of rain
    float run = pc_f(uv + vec2((mid - 0.5) * 0.02, 0.0), vec2(34.0, 2.0), 14.0);
    col *= 1.0 - 0.09 * smoothstep(0.46, 0.80, run) * smoothstep(0.42, 0.62, pc_n(uv, vec2(4.0,
        3.0), 15.0));
    col = mix(col, rf_hex(0xFFF8E6), exp(-max(chip.x, 0.0) / 0.0035) * 0.55);
    col *= 1.0 - bevel * 0.10 - pit * 0.20;
    col = mix(col, rf_hex(0x86705A), hair * 0.70);
    vec3 earth = mix(rf_hex(0xA67C50), rf_hex(0xC9A270), mid) * (0.72 + 0.56 * grain);
    earth = mix(earth, rf_hex(0xDDBD80), straw * 0.65);
    earth *= 1.0 - 0.36 * exp(-max(-chip.x, 0.0) / 0.0070);
    col = mix(earth, col, on);
    rough = 0.80 + 0.12 * grain;
"""

# Scraped hides sewn edge to edge: every hide has its own tone, folds and stretch marks.
HIDE = """
    const float ROWS = 3.0, STEP_U = 34.0, STEP_V = 36.0;
    // seams between the rows wander; the hides of a row are cut at uneven places
    float wob = (pc_f(uv, vec2(3.0, 1.0), 1.0) - 0.5) * 0.24 + (pc_n(uv, vec2(11.0, 1.0),
        2.0) - 0.5) * 0.014;
    vec3 rc = rf_cell((uv.y + wob) * ROWS, 0.0, ROWS, 0.40, 3.0);
    float row = rc.x;
    float COLS = row == 1.0 ? 2.0 : 3.0;
    float bend = (pc_f(uv, vec2(1.0, 3.0), 4.0 + row) - 0.5) * 0.26;
    vec3 cc = rf_cell((uv.x + bend) * COLS + rf_h(vec2(row, 1.0), 5.0) * COLS, row, COLS, 0.50,
        6.0);
    vec2 id = vec2(cc.x, row);
    vec2 size = vec2(cc.z / COLS, rc.z / ROWS);
    // place inside this hide, from its middle
    vec2 q = (vec2(cc.y, rc.y) - 0.5) * size;
    float dy = min(rc.y, 1.0 - rc.y) * size.y, dx = min(cc.y, 1.0 - cc.y) * size.x;
    // corners rounded where two seams meet
    float d = dx < dy ? dx : dy;
    float r0 = 0.012;
    vec2 cor = r0 - vec2(dx, dy);
    if (cor.x > 0.0 && cor.y > 0.0) d = max(min(d, r0 - length(cor)), 0.0);

    // skin: own coordinates turned at random, so nothing runs on into the next hide
    float turn = (rf_h(id, 7.0) - 0.5) * 2.4;
    vec2 k = vec2(cos(turn) * q.x + sin(turn) * q.y, cos(turn) * q.y - sin(turn) * q.x)
             + 3.0 + rf_h(id, 8.0) * 4.0;
    float big = pc_f(k, vec2(5.0), 10.0);
    float mid = pc_f(k, vec2(16.0), 11.0);
    float grain = pc_f(k, vec2(120.0), 12.0);
    // long folds of a stretched skin: crests that swell and die out
    vec2 kf = k + (vec2(pc_f(k, vec2(5.0), 13.0), pc_f(k, vec2(5.0), 14.0)) - 0.5) * 0.10;
    float f1 = 1.0 - abs(pc_n(kf, vec2(3.5, 13.0), 15.0) * 2.0 - 1.0) * 3.0;
    float fold = pow(clamp(f1, 0.0, 1.0), 1.6) * smoothstep(0.44, 0.62, pc_n(k, vec2(6.0), 16.0));
    float f2 = 1.0 - abs(pc_n(kf.yx + 4.0, vec2(6.0, 30.0), 17.0) * 2.0 - 1.0) * 3.2;
    float fold2 = clamp(f2, 0.0, 1.0) * smoothstep(0.50, 0.64, pc_n(k, vec2(8.0), 18.0));
    vec2 kh = k + (vec2(pc_n(k, vec2(4.0), 35.0), pc_n(k, vec2(4.0), 36.0)) - 0.5) * 0.04;
    // stretch marks: thin parallel splits of the grain
    float m = 1.0 - abs(pc_n(kh, vec2(12.0, 85.0), 19.0) * 2.0 - 1.0) * 5.0;
    float mark = clamp(m, 0.0, 1.0) * smoothstep(0.50, 0.62, pc_f(k, vec2(7.0), 20.0));
    // stubble left by the scraper
    float bare = smoothstep(0.42, 0.56, pc_f(k, vec2(6.0), 21.0) + (rf_h(id, 9.0) - 0.5) * 0.12);
    float stub = pc_n(kh, vec2(40.0, 260.0), 22.0) * 0.6 + pc_n(kh, vec2(24.0, 150.0), 23.0) * 0.4;
    float scrape = pc_n(k + (mid - 0.5) * 0.02, vec2(8.0, 48.0), 24.0);

    // the hide swells in the middle and is pulled down along the seam
    float swell = 1.0 - exp(-d / 0.045);
    h = 0.29 + 0.29 * swell + (big - 0.5) * 0.44 + (mid - 0.5) * 0.10 + rf_h(id, 25.0) * 0.06;
    h += (fold * 0.22 + fold2 * 0.06) * smoothstep(0.0, 0.05, d);
    h += (scrape - 0.5) * 0.05 - mark * 0.034 + (grain - 0.5) * 0.022 + (stub - 0.5) * 0.030
        * (1.0 - bare);

    col = rf_pick(rf_h(id, 26.0), rf_hex(0xD9D3C6), rf_hex(0xC3C6CC), rf_hex(0xE6E1D6),
        rf_hex(0xCDBFA8));
    col *= 0.84 + 0.32 * big;
    col = mix(col, rf_hex(0xB9A68A), smoothstep(0.50, 0.72, mid) * 0.35);
    col = mix(col, rf_hex(0xA9B0BC), smoothstep(0.54, 0.70, pc_f(k, vec2(4.0), 27.0)) * 0.45);
    col *= 0.92 + 0.16 * scrape;
    col = mix(col * (0.72 + 0.56 * stub), col, bare * 0.75 + 0.10);
    col = mix(col, rf_hex(0xF6F1E6), (fold * 0.45 + fold2 * 0.28));
    col = mix(col, rf_hex(0x9A8873), mark * 0.45);
    // dark spots of the animal, faint
    col *= 1.0 - 0.17 * smoothstep(0.66, 0.72, pc_f(k, vec2(13.0), 28.0));

    // seams: rolled hem, puckers between the stitches, thread of sinew that dives in its holes
    float tu = uv.x * STEP_U, tv = (uv.y + wob) * STEP_V;
    float pk = 0.5 - 0.5 * cos((dx > dy ? tu : tv) * 6.28318);  // 0 at the holes, 1 between them
    float reach = exp(-d / 0.022);
    h += (pk - 0.5) * 0.13 * reach * smoothstep(0.001, 0.010, d);
    h += 0.10 * pc_bell(d - 0.0085, 0.0055) - 0.13 * (1.0 - smoothstep(0.0, 0.0055, d));
    col *= 1.0 - 0.20 * reach * (1.0 - pk) - 0.10 * reach;
    col = mix(col, rf_hex(0xEFE7D8), 0.45 * pc_bell(d - 0.0085, 0.0040));
    col = mix(col, rf_hex(0x86725E), 1.0 - smoothstep(0.0006, 0.0042, d));
    float thread = 0.0, hole = 0.0, twist = 0.0;
    for (int i = 0; i < 6; i++) {
        bool across = i < 3;                                   // true: a seam between two rows
        float t = across ? tu : tv, period = across ? STEP_U : STEP_V;
        float s = across ? (rc.y < 0.5 ? dy : -dy) : (cc.y < 0.5 ? dx : -dx);
        float line = across ? 1.0 + mod(row + step(0.5, rc.y), ROWS)
                            : 11.0 + row * 7.0 + mod(cc.x + step(0.5, cc.y), COLS);
        float n = floor(t + 0.5) + float(i % 3 - 1);           // stitches sit on the whole numbers
        // no upright seam is stitched where three hides meet
        float at = rc.y + (n - t) / STEP_V * ROWS / rc.z;
        if (!across && min(at, 1.0 - at) * size.y < 0.026) continue;
        vec2 e = vec2(mod(n, period), line);
        float lean = (rf_h(e, 30.0) - 0.5) * 0.55 + 0.18;
        float half_l = 0.0150 + 0.0060 * rf_h(e, 31.0);
        float a = (t - n - (rf_h(e, 32.0) - 0.5) * 0.30) / period + lean * s;
        float wide = 0.0034 + 0.0009 * rf_h(e, 33.0);
        float end = abs(s) / half_l;
        float rr = abs(a) / (wide * (1.0 - 0.35 * smoothstep(0.75, 1.0, end)));
        float on = step(end, 1.0) * step(rr, 1.0) * step(0.06, rf_h(e, 34.0));
        float cord = on * sqrt(max(0.0, 1.0 - rr * rr)) * (1.0 - pow(min(end, 1.0), 5.0));
        if (cord > thread) {
            thread = cord;
            twist = 0.5 + 0.5 * sin((s + a * 1.3) * 1500.0);
        }
        hole = max(hole, 1.0 - smoothstep(0.0026, 0.0068, length(vec2(a, abs(s) - half_l))));
    }
    h -= hole * 0.08; col *= 1.0 - hole * 0.36;
    float lift = smoothstep(0.0, 0.35, thread);
    h = mix(h, 0.50 + 0.30 * thread + 0.03 * twist + (big - 0.5) * 0.30, lift);
    col = mix(col, mix(rf_hex(0x8E6D4A), rf_hex(0xDCC096), thread * (0.65 + 0.35 * twist)), lift);
    rough = 0.74 + 0.18 * grain;
"""

MATERIALS = {
    "face_salt_plaster": Material(
        surface(SALT, 1.0, 0.5, LIB), 1.86, 0.015, "face", ("narrows",),
        "Calce di mare a scaglie su pietra e mattoni, con sale e colature di ruggine", cavity=0.35),
    "face_ivory_lime": Material(
        surface(IVORY, 1.0, 0.5, LIB), 1.86, 0.015, "face", ("eight_vales",),
        "Calce avorio di montagna stesa a mano, crepe sottili e poche scaglie sulla terra", cavity=0.35),
    "face_sewn_hide": Material(
        surface(HIDE, 1.0, 0.5, LIB), 1.86, 0.015, "face", ("floe",),
        "Pelli chiare raschiate e cucite con tendine, con pieghe e grinze", cavity=0.35),
}
