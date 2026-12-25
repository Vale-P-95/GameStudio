"""The Floe (ice coast), after the board floe-1-rocce-terreni: wind-combed snow, black ice with
trapped bubbles, cracked pack ice, frozen gravel beach with kelp, basalt columns, lichen rock.

Each recipe is one Material Maker custom shader node (it opens and edits in the GUI) with three
outputs: height, colour, roughness. All noise is periodic in the tile and hashed from fixed
constants, so the recipes are deterministic. Texture V runs down the walls.
"""
from common import Material
from family_ground_dry import _export_is_depth

COMMON = """
struct Fl { float h; vec3 c; float r; };

float fl_sat(float x) { return clamp(x, 0.0, 1.0); }
float fl_hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
vec2 fl_hash2(vec2 p) { return vec2(fl_hash(p), fl_hash(p + vec2(71.3, 19.7))); }

// gradient noise with f whole cycles in the tile, about -0.7..0.7
float fl_g(vec2 uv, vec2 f, float s) {
    vec2 p = uv * f;
    vec2 i = floor(p);
    vec2 k = p - i;
    vec2 e = k * k * k * (k * (k * 6.0 - 15.0) + 10.0);
    float v[4];
    for (int n = 0; n < 4; n++) {
        vec2 o = vec2(float(n & 1), float(n >> 1));
        float a = fl_hash(mod(i + o, f) + s * 7.13) * 6.28318;
        v[n] = dot(vec2(cos(a), sin(a)), k - o);
    }
    return mix(mix(v[0], v[1], e.x), mix(v[2], v[3], e.x), e.y);
}
// four octaves, 0..1 around 0.5
float fl_fbm(vec2 uv, vec2 f, float s) {
    float n = fl_g(uv, f, s) + fl_g(uv, f * 2.0, s + 1.0) * 0.5
            + fl_g(uv, f * 4.0, s + 2.0) * 0.25 + fl_g(uv, f * 8.0, s + 3.0) * 0.125;
    return fl_sat(0.5 + n * 0.75);
}
vec2 fl_g2(vec2 uv, vec2 f, float s) { return vec2(fl_g(uv, f, s), fl_g(uv, f, s + 40.0)); }

// straight-sided cells: (distance to the border in cells, id.x, id.y, distance to the seed)
vec4 fl_cells(vec2 uv, vec2 f, float s) {
    vec2 p = uv * f;
    vec2 i = floor(p);
    float d1 = 9.0;
    vec2 m1 = vec2(0.0);
    vec2 id = vec2(0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 w = mod(c, f);
        vec2 q = c + 0.06 + 0.88 * fl_hash2(w + s * 3.7) - p;
        float d = dot(q, q);
        if (d < d1) { d1 = d; m1 = q; id = w; }
    }
    float border = 9.0;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 q = c + 0.06 + 0.88 * fl_hash2(mod(c, f) + s * 3.7) - p;
        if (dot(q - m1, q - m1) > 0.0001) border = min(border, dot(0.5 * (m1 + q), normalize(q - m1)));
    }
    return vec4(border, id, sqrt(d1));
}

// a long straight crack that tiles: k = whole cycles along u and v. Distance in tiles.
float fl_line(vec2 uv, vec2 k, float at) {
    float x = fract(dot(uv, k) + at) - 0.5;
    return x / length(k);
}
"""

SNOW = """
// one family of wind ridges: gentle windward back, short steep lee. Returns (profile, lee, amount)
vec3 fl_drift(vec2 uv, float n, float bend, vec2 bf, float s) {
    float p = uv.y * n + bend * fl_g(uv, bf, s) + bend * 0.35 * fl_g(uv, bf * vec2(2.0, 2.0), s + 5.0);
    float t = fract(p);
    float w = 0.62;
    float back = smoothstep(0.0, 1.0, t / w);
    back = mix(back, pow(t / w, 1.6), 0.6);
    float prof = t < w ? back : 1.0 - smoothstep(0.0, 1.0, (t - w) / (1.0 - w));
    float lee = smoothstep(w - 0.03, w + 0.05, t) * (1.0 - smoothstep(0.93, 1.0, t));
    float amt = smoothstep(-0.28, 0.32, fl_g(uv, bf + vec2(1.0, 3.0), s + 9.0));
    return vec3(prof, lee, amt);
}
Fl fl_snow(vec2 uv) {
    vec2 w = uv + 0.022 * fl_g2(uv, vec2(3.0, 4.0), 1.0) + vec2(0.0, 0.007) * fl_g(uv, vec2(9.0, 12.0), 2.0);
    float swell = fl_fbm(w, vec2(2.0, 4.0), 3.0);
    vec3 a = fl_drift(w, 5.0, 1.25, vec2(2.0, 1.0), 11.0);
    vec3 b = fl_drift(w, 12.0, 1.9, vec2(3.0, 2.0), 12.0);
    // crossing, lens-shaped crests between the big drifts
    vec2 v = w + vec2(0.0, 0.020) * fl_g(uv, vec2(4.0, 3.0), 17.0) + vec2(0.0, 0.006) * fl_g(uv, vec2(9.0, 8.0), 18.0);
    vec3 c = vec3(pow(1.0 - fl_sat(abs(fl_g(v, vec2(5.0, 19.0), 13.0)) * 2.3), 1.7), 0.0, smoothstep(-0.35, 0.25, fl_g(uv, vec2(4.0, 6.0), 15.0)));
    vec3 d = vec3(pow(1.0 - fl_sat(abs(fl_g(v, vec2(10.0, 43.0), 14.0)) * 2.2), 1.5), 0.0, smoothstep(-0.35, 0.25, fl_g(uv, vec2(5.0, 9.0), 16.0)));
    c.y = smoothstep(0.02, 0.22, fl_g(v, vec2(5.0, 19.0), 13.0)) * 0.6;
    float h = 0.06 + swell * 0.34 + a.x * a.z * 0.25 + b.x * b.z * 0.13 + c.x * c.z * 0.095 + d.x * d.z * 0.034;
    float grit = fl_g(uv, vec2(150.0, 190.0), 4.0);
    h += grit * 0.005;
    float lee = fl_sat(a.y * a.z * 0.9 + b.y * b.z * 0.7 + c.y * c.z * 0.4);
    float crest = fl_sat(a.x * a.x * a.z * 0.55 + b.x * b.x * b.z * 0.5 + c.x * c.z * 0.42 + d.x * d.z * 0.26);
    vec3 col = mix(SN_BLUE, SN_CREAM, smoothstep(0.10, 0.62, crest + (fl_fbm(w, vec2(3.0, 9.0), 6.0) - 0.5) * 0.8));
    col = mix(col, SN_SHADE, lee * 0.7);
    // violet shade pools under the big drifts
    float pool = smoothstep(0.65, 0.86, fl_fbm(w, vec2(4.0, 7.0), 21.0) + (0.42 - h) * 0.55 + lee * 0.08);
    col = mix(col, mix(SN_VIOLET, SN_VIOLET * 1.22, crest), pool * 0.85);
    col *= 1.0 + grit * 0.06;
    Fl o;
    o.h = fl_sat(h);
    o.c = fl_c(col);
    o.r = fl_sat(0.80 - 0.18 * crest + grit * 0.15);
    // a few hair cracks in the crust
    vec2 q = uv + 0.03 * fl_g2(uv, vec2(4.0, 4.0), 30.0) + 0.006 * fl_g2(uv, vec2(24.0, 24.0), 31.0);
    float cr = 1.0 - smoothstep(0.0004, 0.0016, abs(fl_line(q, vec2(1.0, 2.0), 0.2)));
    cr *= smoothstep(0.05, 0.25, fl_g(uv, vec2(4.0, 3.0), 33.0));
    o.c = mix(o.c, vec3(0.45, 0.47, 0.60), cr * 0.6);
    o.h -= cr * 0.03;
    return o;
}
"""

BLACK_ICE = """
// air bubbles frozen in the ice: x = glow, y = dome of the top ones, z = shadow around them
vec3 fl_bubbles(vec2 uv, float f, float rmin, float rmax, float s, float bias) {
    vec2 p = uv * f;
    vec2 i = floor(p);
    vec3 o = vec3(0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 w = mod(c, vec2(f));
        vec2 at = c + 0.15 + 0.7 * fl_hash2(w + s);
        vec2 u = at / f;
        // they rise in strings along two leaning seams and in loose clouds
        vec2 q = u + 0.05 * fl_g2(u, vec2(3.0, 3.0), 50.0);
        float seam = min(abs(fl_line(q, vec2(2.0, 1.0), 0.13)), abs(fl_line(q, vec2(1.0, -1.0), 0.55)));
        float dens = exp(-seam * seam / 0.0016) * (0.75 + 1.9 * fl_g(u, vec2(5.0, 5.0), 51.0));
        dens += smoothstep(0.10, 0.42, fl_g(u, vec2(6.0, 6.0), 52.0)) * 0.95 + bias;
        if (fl_hash(w + s + 5.5) > dens) continue;
        float z = fl_hash(w + s + 9.0);
        float R = mix(rmin, rmax, z * fl_sat(dens + 0.2));
        vec2 d = p - at;
        float an = fl_hash(w + s + 3.0) * 6.28318;
        d = vec2(d.x * cos(an) + d.y * sin(an), -d.x * sin(an) + d.y * cos(an));
        d.y *= 1.0 + 0.45 * fl_hash(w + s + 13.0);
        float a = atan(d.y, d.x);
        float e = length(d) / (R * (1.0 + 0.10 * sin(a * 2.0 + z * 9.0) + 0.05 * sin(a * 3.0 + z * 20.0)));
        float inside = 1.0 - smoothstep(0.92, 1.04, e);
        float rim = smoothstep(0.55, 0.95, e) * inside * (0.55 + 0.45 * sin(a + z * 30.0));
        float spot = 1.0 - smoothstep(0.05, 0.32, length(d / R - vec2(-0.30, 0.34)));
        float glow = fl_sat(rim * 0.95 + spot * 0.9 + inside * 0.20) * (0.45 + 0.55 * fl_hash(w + s + 21.0));
        o.x = max(o.x, glow);
        o.y = max(o.y, sqrt(fl_sat(1.0 - e * e)));
        o.z = max(o.z, 1.0 - smoothstep(0.9, 1.5, e));
    }
    return o;
}
Fl fl_ice(vec2 uv) {
    vec2 w = uv + 0.05 * fl_g2(uv, vec2(3.0, 3.0), 1.0);
    float deep = fl_fbm(w, vec2(3.0, 3.0), 2.0);
    float cloud = fl_fbm(w + 0.02 * fl_g2(uv, vec2(9.0, 9.0), 5.0), vec2(6.0, 7.0), 3.0);
    vec3 c = mix(IC_DEEP, IC_MID, smoothstep(0.25, 0.80, deep));
    c = mix(c, IC_HAZE, smoothstep(0.55, 0.95, cloud) * 0.5);
    float h = 0.62 + (deep - 0.5) * 0.10 + (cloud - 0.5) * 0.05;
    float r = 0.10 + 0.10 * cloud;
    // smoky blobs far below the surface
    float motes = smoothstep(0.10, 0.55, fl_g(uv + 0.01 * fl_g2(uv, vec2(31.0, 31.0), 62.0), vec2(30.0, 34.0), 60.0)) * smoothstep(0.0, 0.35, fl_g(uv, vec2(9.0, 9.0), 61.0));
    c = mix(c, IC_VEIL, motes * 0.18);
    // cracks: a white hair line on top and a pale curtain that sinks to one side
    vec2 q = uv + 0.030 * fl_g2(uv, vec2(4.0, 4.0), 70.0) + 0.0045 * fl_g2(uv, vec2(22.0, 22.0), 71.0);
    vec2 dirs[9] = vec2[9](vec2(2.0, 3.0), vec2(1.0, -1.0), vec2(1.0, 1.0), vec2(1.0, -2.0), vec2(3.0, 1.0), vec2(1.0, 3.0), vec2(2.0, -1.0), vec2(1.0, 0.0), vec2(3.0, -2.0));
    for (int k = 0; k < 9; k++) {
        float fk = float(k);
        float d = fl_line(q, dirs[k], fl_hash(vec2(fk, 4.0)));
        float on = smoothstep(-0.04, 0.26, fl_g(uv, vec2(4.0, 4.0), 80.0 + fk));
        float line = (1.0 - smoothstep(0.0002, 0.0011 + 0.0006 * on, abs(d))) * on;
        float wide = 0.012 + 0.055 * fl_hash(vec2(fk, 9.0));
        float veil = step(0.0, d) * (1.0 - smoothstep(0.0, wide, d)) * on;
        veil *= 0.35 + 0.65 * fl_fbm(uv + 0.1 * dirs[k], vec2(14.0, 14.0), 90.0 + fk);
        c = mix(c, IC_VEIL, veil * 0.42);
        c = mix(c, IC_WHITE, line * 0.45);
        h -= line * 0.16;
        r = mix(r, 0.6, line);
    }
    // bubbles, from the deep and dim to the big ones under the skin
    vec3 b1 = fl_bubbles(uv, 84.0, 0.12, 0.42, 100.0, 0.10);
    vec3 b2 = fl_bubbles(uv, 46.0, 0.15, 0.50, 200.0, 0.02);
    vec3 b3 = fl_bubbles(uv, 24.0, 0.16, 0.52, 300.0, -0.12);
    c = mix(c, IC_VEIL, b1.x * 0.8);
    c = mix(c, IC_DEEP, b2.z * 0.35);
    c = mix(c, IC_WHITE, b2.x * 0.85);
    c = mix(c, IC_DEEP, b3.z * 0.45);
    c = mix(c, IC_WHITE, b3.x * 0.95);
    h += b1.y * 0.03 + b2.y * 0.12 + b3.y * 0.26;
    // frost dust blown over the surface
    float dust = smoothstep(0.60, 0.80, fl_fbm(uv, vec2(5.0, 9.0), 120.0)) * smoothstep(0.1, 0.45, fl_g(uv, vec2(170.0, 170.0), 121.0));
    c = mix(c, IC_VEIL, dust * 0.6);
    h += dust * 0.03;
    Fl o;
    o.h = fl_sat(h);
    o.c = fl_c(c);
    o.r = fl_sat(mix(r, 0.75, dust));
    return o;
}
"""

PACK = """
Fl fl_pack(vec2 uv) {
    // facetted warp: borders become broken straight runs, not curves
    vec2 w = uv + 0.045 * fl_g2(uv, vec2(3.0, 3.0), 1.0);
    vec4 j = fl_cells(uv, vec2(26.0, 26.0), 8.0);
    w += (fl_hash2(j.yz + 3.0) - 0.5) * 0.013;
    vec4 a = fl_cells(w, vec2(4.0, 4.0), 4.0);
    float open = 0.012 + 0.19 * smoothstep(-0.22, 0.42, fl_g(uv, vec2(4.0, 4.0), 6.0));
    float edge = a.x - open;                    // cells from the lip of the plate
    vec2 id = a.yz;
    // secondary cracks split the plates; close to the gaps the pieces come loose and sink
    vec4 b = fl_cells(w + 0.02 * fl_g2(uv, vec2(7.0, 7.0), 3.0), vec2(9.0, 8.0), 9.0);
    float loose = (1.0 - smoothstep(0.02, 0.30, edge)) * step(0.36, fl_hash(b.yz + 2.0));
    float split = b.x - 0.012 - 0.07 * loose * fl_hash(b.yz + 7.0);
    float has = smoothstep(0.12, 0.4, fl_g(uv, vec2(4.0, 4.0), 12.0) + loose * 0.7);
    float body = smoothstep(0.0, 0.012, edge);
    float crack = (1.0 - smoothstep(0.0, 0.018, split)) * has;

    float snow = fl_fbm(uv, vec2(6.0, 8.0), 20.0);
    float grain = fl_g(uv, vec2(120.0, 120.0), 21.0);
    float crust = fl_fbm(uv + 0.02 * fl_g2(uv, vec2(8.0, 8.0), 22.0), vec2(18.0, 26.0), 23.0);
    vec2 tilt = fl_hash2(id + 5.0) - 0.5;
    vec2 rel = fl_g2(uv, vec2(2.0, 2.0), 24.0);
    // shallow broken steps in the crust: tilted sheets with a sharp side
    vec4 sh = fl_cells(uv + 0.05 * fl_g2(uv, vec2(4.0, 5.0), 50.0) + 0.010 * fl_g2(uv, vec2(16.0, 16.0), 51.0), vec2(6.0, 9.0), 52.0);
    float sheet = fl_hash(sh.yz + 1.0);
    float top = -0.05 + 0.13 * sheet + dot(fl_hash2(sh.yz + 6.0) - 0.5, fl_g2(uv, vec2(5.0, 6.0), 53.0)) * 0.12 + 0.70 + 0.16 * fl_hash(id + 1.0) + dot(tilt, rel) * 0.25 + (snow - 0.5) * 0.12 + (crust - 0.5) * 0.045 + grain * 0.012;
    top -= loose * (0.10 + 0.24 * fl_hash(b.yz + 4.0)) + (1.0 - smoothstep(0.0, 0.10, edge)) * 0.05;
    top -= crack * mix(0.12, 0.35, loose);

    // ledges of split ice under the lip, then the water-blue bottom
    vec4 s = fl_cells(w + 0.3, vec2(17.0, 15.0), 13.0);
    float ledge = smoothstep(-0.075, -0.055, edge + (fl_hash(s.yz) - 0.5) * 0.07);
    float down = fl_sat(-edge / 0.17);
    float bottom = 0.08 + 0.10 * fl_fbm(uv, vec2(7.0, 7.0), 30.0) + 0.05 * fl_hash(s.yz + 3.0);
    float side = mix(bottom, 0.36 + 0.16 * fl_hash(s.yz + 1.0), ledge);
    float h = mix(side, top, body);

    vec3 c = mix(PK_SHADE, PK_SNOW, smoothstep(0.22, 0.56, snow * 0.6 + crust * 0.4 + 0.02));
    c = mix(c, PK_WARM, smoothstep(0.52, 0.75, crust * 0.5 + snow * 0.5) * 0.6);
    c *= 0.95 + 0.09 * fl_hash(id + 11.0) + grain * 0.10;
    c = mix(c, PK_ICE, (1.0 - smoothstep(0.0, 0.05, sh.x)) * 0.45 * smoothstep(0.0, 0.3, fl_g(uv, vec2(6.0, 6.0), 54.0)));
    c *= 0.93 + 0.12 * sheet;
    c = mix(c, PK_ICE * (0.85 + 0.4 * fl_hash(b.yz + 6.0)), loose * 0.42);
    // thin blue ice where the wind has swept the lip
    float lip = 1.0 - smoothstep(0.0, 0.05 + 0.05 * crust, edge);
    c = mix(c, PK_ICE, lip * 0.45);
    c = mix(c, PK_BLUE, crack * mix(0.45, 0.85, loose));
    vec3 deep = mix(PK_BLUE, PK_DEEP, smoothstep(0.15, 0.95, down + (fl_fbm(uv, vec2(9.0, 9.0), 31.0) - 0.5) * 0.7));
    // fracture lines and curtains caught in the clear ice
    float vein = 1.0 - smoothstep(0.0, 0.045, s.x);
    float smear = fl_fbm(vec2(uv.x + uv.y, uv.y), vec2(30.0, 6.0), 33.0);
    deep = mix(deep, PK_ICE, vein * 0.40 * step(0.35, fl_hash(s.yz + 8.0)) + smoothstep(0.55, 0.85, smear) * 0.45);
    vec3 step_c = mix(PK_BLUE, PK_ICE, 0.30 + 0.65 * fl_hash(s.yz + 2.0)) * (0.85 + 0.3 * smear);
    deep = mix(deep, step_c, ledge * 0.8);
    c = mix(deep, c, body);
    // long hair lines running over everything
    vec2 q = uv + 0.012 * fl_g2(uv, vec2(5.0, 5.0), 40.0);
    for (int k = 0; k < 4; k++) {
        float fk = float(k);
        float d = abs(fl_line(q, vec2(1.0 + mod(fk, 3.0), k > 1 ? 2.0 : -1.0 - 2.0 * fk), 0.21 + fk * 0.27));
        float l = (1.0 - smoothstep(0.0004, 0.0018, d)) * smoothstep(0.0, 0.2, fl_g(uv, vec2(5.0, 5.0), 41.0 + fk));
        c = mix(c, mix(PK_SNOW, PK_ICE * 0.85, body), l * 0.75);
        h += (body < 0.5 ? 0.03 : -0.035) * l;
    }
    Fl o;
    o.h = fl_sat(h);
    o.c = fl_c(c);
    o.r = fl_sat(mix(0.16 + 0.15 * smear, 0.82 + grain * 0.15 - loose * 0.25 - lip * 0.15, body));
    return o;
}
"""

GRAVEL = """
// loose stones, f per side; returns (height, tone id, edge 0..1, seed y); keep: share of cells filled
vec4 fl_stones(vec2 uv, float f, float keep, float patchy, float s) {
    vec2 p = uv * f + 0.10 * fl_g2(uv, vec2(f * 1.5, f * 1.5) - mod(vec2(f * 1.5), 1.0), s + 60.0);
    vec2 i = floor(p);
    vec4 best = vec4(0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 w = mod(c, vec2(f));
        vec2 at = c + 0.10 + 0.80 * fl_hash2(w + s);
        float k = keep + patchy * fl_g(at / f, vec2(4.0, 4.0), 70.0);
        if (fl_hash(w + s + 5.0) > k) continue;
        vec2 d = p - at;
        float an = fl_hash(w + s + 7.0) * 3.14159;
        d = vec2(d.x * cos(an) + d.y * sin(an), -d.x * sin(an) + d.y * cos(an));
        float z = fl_hash(w + s + 9.0);
        float R = 0.26 + 0.30 * z;
        d.y *= 1.12 + 0.55 * fl_hash(w + s + 11.0);
        // between an ellipse and a broken block, with a few flattened sides
        float e = length(d);
        for (int q = 0; q < 4; q++) {
            float aq = (float(q) + fl_hash(w + s + float(q) * 3.0)) * 1.5708;
            e = max(e, dot(d, vec2(cos(aq), sin(aq))) * (1.06 + 0.22 * fl_hash(w + s + 20.0 + float(q))));
        }
        e /= R;
        if (e > 1.0) continue;
        float h = pow(1.0 - e * e, 0.42) * (0.55 + 0.45 * z) + dot(d, fl_hash2(w + s + 30.0) - 0.5) * 0.7 * (1.0 - e);
        if (h > best.x) best = vec4(h, fl_hash(w + s + 13.0), e, fl_hash(w + s + 17.0));
    }
    return best;
}
vec3 fl_stone_tone(vec4 s, float grit) {
    float t = s.y * 5.0;
    vec3 c = t < 1.0 ? GR_A : (t < 2.0 ? GR_B : (t < 3.0 ? GR_C : (t < 4.0 ? GR_D : GR_E)));
    return c * (0.72 + 0.50 * s.w) * (0.86 + 0.28 * grit);
}
// where the weed lies, 0..1
float fl_weed(vec2 u) { return fl_sat(0.5 + 1.15 * fl_g(u, vec2(4.0, 4.0), 3.0) + 0.5 * fl_g(u, vec2(5.0, 5.0), 4.0)); }

// fronds: (height, across -1..1, along 0..1, id)
vec4 fl_kelp(vec2 uv, float f, float s) {
    vec2 p = uv * f;
    vec2 i = floor(p);
    vec4 best = vec4(0.0);
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 w = mod(c, vec2(f));
        vec2 at = c + fl_hash2(w + s);
        vec2 d = p - at;
        if (dot(d, d) > 1.6) continue;
        float cover = fl_weed(at / f);
        if (cover < 0.54 + 0.10 * fl_hash(w + s + 2.0)) continue;
        float an = 1.1 + 2.6 * fl_g(at / f, vec2(3.0, 3.0), 8.0) + (fl_hash(w + s + 4.0) - 0.5) * 2.0;
        d = vec2(d.x * cos(an) + d.y * sin(an), -d.x * sin(an) + d.y * cos(an));
        float L = 1.0 + 0.85 * fl_hash(w + s + 6.0);
        float t = (d.x + L * 0.5) / L;
        if (t < 0.0 || t > 1.0) continue;
        float ph = fl_hash(w + s + 8.0) * 6.28;
        float mid = 0.20 * sin(t * 4.0 + ph) + 0.035 * sin(t * 10.0 + ph * 2.0);
        float wide = (0.075 + 0.09 * fl_hash(w + s + 10.0)) * smoothstep(0.0, 0.22, t) * sqrt(fl_sat((1.0 - t) / 0.35));
        wide *= 1.0 + 0.20 * sin(t * 30.0 + ph) * sin(t * 11.0 + ph * 3.0);
        float a = (d.y - mid) / max(wide, 0.001);
        if (abs(a) > 1.0) continue;
        float ruffle = sin(t * 34.0 + ph + a * 1.6) * a * a;
        float h = 0.50 + 0.36 * fl_hash(w + s + 12.0) + 0.16 * ruffle + 0.10 * (1.0 - a * a) - 0.12 * t;
        if (h > best.x) best = vec4(h, a, t, fl_hash(w + s + 14.0));
    }
    return best;
}
Fl fl_gravel(vec2 uv) {
    float bed = fl_fbm(uv, vec2(4.0, 5.0), 1.0);
    float grit = fl_fbm(uv, vec2(40.0, 40.0), 2.0);
    float fine = fl_g(uv, vec2(190.0, 190.0), 5.0);
    float h = 0.16 + bed * 0.18 + (grit - 0.5) * 0.09 + fine * 0.03;
    vec3 c = mix(GR_EARTH, GR_SAND, smoothstep(0.30, 0.72, grit * 0.55 + bed * 0.45 + fine * 0.12));
    float r = 0.88;
    float amp[4] = float[4](0.05, 0.09, 0.17, 0.30);
    float fr[4] = float[4](88.0, 44.0, 22.0, 9.0);
    float kp[4] = float[4](0.62, 0.52, 0.40, 0.22);
    for (int k = 0; k < 4; k++) {
        vec4 s = fl_stones(uv, fr[k], kp[k], k == 3 ? 0.5 : 0.8, 20.0 + float(k) * 31.0);
        if (s.x <= 0.0) continue;
        float top = 0.17 + bed * 0.18 + s.x * amp[k] + (grit - 0.5) * 0.02;
        if (top > h) {
            vec3 sc = fl_stone_tone(s, grit);
            sc = mix(sc, sc * 0.62, smoothstep(0.72, 1.0, s.z));
            c = mix(c, sc, k == 0 ? 0.8 : 1.0);
            h = top;
            r = 0.62 + 0.25 * grit;
        }
    }
    // frozen film: fills the low ground with milky ice, thin and broken at its edge
    float film = fl_fbm(uv + 0.02 * fl_g2(uv, vec2(10.0, 10.0), 40.0), vec2(6.0, 6.0), 41.0);
    float level = 0.08 + 0.52 * smoothstep(0.46, 0.80, film);
    float ice = smoothstep(-0.015, 0.05, level - h) * smoothstep(0.47, 0.56, film);
    float shine = fl_fbm(uv, vec2(12.0, 16.0), 42.0);
    vec3 icec = mix(GR_ICE, GR_FROST, smoothstep(0.35, 0.65, shine));
    c = mix(c, icec, ice * 0.60);
    h = mix(h, max(h, level * 0.92 + (shine - 0.5) * 0.02), ice);
    r = mix(r, 0.28 + 0.35 * shine, ice);
    // kelp thrown on the beach
    float weed = fl_weed(uv);
    vec4 k1 = fl_kelp(uv, 14.0, 300.0);
    vec4 k2 = fl_kelp(uv, 22.0, 400.0);
    vec4 k = k1.x * 1.08 > k2.x ? k1 : k2;
    float under = smoothstep(0.50, 0.70, weed);
    c = mix(c, GR_KELP * 0.5, under * 0.45);
    if (k.x > 0.0) {
        float rib = 1.0 - smoothstep(0.0, 0.16, abs(k.y));
        float edge = smoothstep(0.70, 0.98, abs(k.y));
        vec3 kc = mix(GR_KELP, GR_GOLD, fl_sat(k.w * 0.75 + (k.x - 0.6) * 1.1));
        kc *= 0.72 + 0.6 * fl_fbm(uv, vec2(30.0, 30.0), 50.0);
        kc = mix(kc, GR_GOLD * 1.25, rib * 0.25);
        // rime on the ruffled edges
        float rime = edge * smoothstep(0.42, 0.62, fl_fbm(uv, vec2(14.0, 14.0), 51.0));
        rime = max(rime, smoothstep(0.66, 0.80, fl_fbm(uv, vec2(20.0, 20.0), 52.0)) * 0.85);
        kc = mix(kc, GR_FROST, rime * 0.65);
        c = kc;
        h = max(h + 0.05, 0.26 + bed * 0.12 + k.x * 0.58);
        r = mix(0.30 + 0.25 * grit, 0.75, rime);
    }
    Fl o;
    o.h = fl_sat(h);
    o.c = fl_c(c);
    o.r = fl_sat(r);
    return o;
}
"""

BASALT = """
float fl_edge(float j, float n, float v, float s) {
    float w = mod(j, n);
    return j + (fl_hash(vec2(w, 3.3 + s)) - 0.5) * 0.62 + 0.10 * fl_g(vec2(v, w / n), vec2(3.0, n), s)
         + 0.03 * fl_g(vec2(v, w / n), vec2(17.0, n), s + 1.0);
}
// break line r of column i, in blocks
float fl_break(float r, float col, float m, float x) {
    vec2 k = vec2(col, mod(r, m));
    return r + (fl_hash(k + 20.0) - 0.5) * 0.7 + (fl_hash(k + 21.0) - 0.5) * 0.16 * x;
}
Fl fl_basalt(vec2 uv) {
    float n = 6.0;
    float m = 3.0;
    float x = uv.x * n;
    float i = floor(x) - 1.0;
    float lo = fl_edge(i, n, uv.y, 0.0);
    float hi = lo;
    for (int k = 0; k < 4; k++) {
        hi = fl_edge(i + 1.0, n, uv.y, 0.0);
        if (hi > x) break;
        i += 1.0;
        lo = hi;
    }
    float col = mod(i, n);
    float a = (x - lo) / (hi - lo);             // 0..1 across the column
    float width = hi - lo;                      // in columns
    // three faces of the prism, of different width
    float f1 = 0.16 + 0.20 * fl_hash(vec2(col, 5.0));
    float f2 = 1.0 - 0.14 - 0.24 * fl_hash(vec2(col, 6.0));
    float face = a < f1 ? 0.0 : (a < f2 ? 1.0 : 2.0);
    float bev = face < 0.5 ? a / f1 : (face < 1.5 ? 1.0 : (1.0 - a) / (1.0 - f2));
    float prism = mix(0.0, 1.0, bev) ;
    float lean = (a - 0.5) * (fl_hash(vec2(col, 7.0)) - 0.5) * 0.35;
    // blocks: the column has snapped across; every block stands a little in or out
    float y = uv.y * m + fl_hash(vec2(col, 11.0)) * 3.0;
    float r = floor(y) - 1.0;
    float jag = 0.055 * fl_g(uv, vec2(24.0, 5.0), 9.0) + 0.018 * fl_g(uv, vec2(60.0, 9.0), 10.0) + 0.05 * (1.0 - bev);
    float up = fl_break(r, col, m, a - 0.5) + jag;
    float dn = up;
    for (int k = 0; k < 4; k++) {
        dn = fl_break(r + 1.0, col, m, a - 0.5) + jag;
        if (dn > y) break;
        r += 1.0;
        up = dn;
    }
    vec2 id = vec2(col, mod(r, m));
    // from top to bottom the blocks mostly step outwards, then the column starts again further back
    float ph = floor(fl_hash(vec2(col, 41.0)) * m);
    float z = (mod(r + ph, m) + 0.55 * fl_hash(id + 30.0)) / m;
    float zup = (mod(r - 1.0 + ph, m) + 0.55 * fl_hash(vec2(col, mod(r - 1.0, m)) + 30.0)) / m;
    float from_top = y - up;                    // blocks below the break above
    float from_bot = dn - y;
    float side = min(a, 1.0 - a) * width + 0.012 * fl_g(uv, vec2(40.0, 22.0), 12.0);
    float seam = 1.0 - smoothstep(0.012, 0.050, side);
    float snap = 1.0 - smoothstep(0.006, 0.030, min(from_top, from_bot));

    float rough = fl_fbm(uv, vec2(18.0, 7.0), 13.0);
    vec4 chip = fl_cells(uv + 0.014 * fl_g2(uv, vec2(12.0, 6.0), 14.0) + 0.004 * fl_g2(uv, vec2(40.0, 30.0), 37.0), vec2(17.0, 7.0), 15.0);
    float scar = fl_hash(chip.yz + 2.0);
    float grain = fl_g(uv, vec2(140.0, 110.0), 16.0);
    // upright chisel-like flutes
    float flute = fl_g(uv + vec2(0.01 * fl_g(uv, vec2(6.0, 6.0), 18.0), 0.0), vec2(56.0, 4.0), 17.0);
    float h = 0.20 + 0.20 * fl_hash(vec2(col, 8.0)) + 0.26 * z + 0.24 * prism + lean;
    h += (rough - 0.5) * 0.05 + (scar - 0.5) * 0.11 + flute * 0.028
       + dot(fl_hash2(chip.yz + 5.0) - 0.5, fl_g2(uv, vec2(18.0, 8.0), 36.0)) * 0.10 + grain * 0.012;
    h -= seam * 0.40 + snap * 0.10;
    // where a block stands out, its broken top shows: a flat many-sided step, pale and brown
    float out_ = z - zup;
    float lipy = (0.16 + 0.34 * fl_sat(out_ * 1.5)) * mix(0.30, 1.0, fl_sat(bev * 1.15)) + 0.03 * fl_g(uv, vec2(26.0, 6.0), 28.0);
    float cap = smoothstep(0.04, 0.10, out_) * (1.0 - smoothstep(lipy - 0.015, lipy, from_top));
    h -= cap * 0.24 * out_ * (1.0 - fl_sat(from_top / max(lipy, 0.01)));
    h = mix(h, h - 0.12 * smoothstep(0.0, 1.0, prism) + 0.10, cap);

    vec3 c = mix(BA_DARK, BA_MID, fl_sat(rough * 0.9 + (scar - 0.5) * 0.5));
    c = mix(c, BA_BROWN, smoothstep(0.60, 0.90, fl_fbm(uv, vec2(5.0, 4.0), 19.0)) * 0.30);
    c *= (0.74 + 0.42 * fl_hash(id + 33.0)) * (face < 0.5 ? 1.35 : (face < 1.5 ? 1.0 : 0.66));
    c *= 1.0 + flute * 0.35 + grain * 0.18;
    // worn paler arrises
    float arris = 1.0 - smoothstep(0.0, 0.05, min(abs(a - f1), abs(a - f2)));
    c = mix(c, BA_EDGE, arris * 0.42 * smoothstep(0.35, 0.65, rough));
    c = mix(c, BA_EDGE, (1.0 - smoothstep(0.02, 0.07, from_top)) * 0.35);
    c = mix(c, BA_DARK * 0.45, seam * 0.8);
    float rr = 0.62 + 0.25 * rough;
    vec3 top = mix(BA_MID, BA_TOP, fl_fbm(uv, vec2(9.0, 12.0), 29.0)) * (0.78 + 0.45 * scar) * (1.0 + grain * 0.2);
    c = mix(c, top, cap);
    float lip = (1.0 - smoothstep(0.0, 0.035, abs(from_top - lipy))) * smoothstep(0.04, 0.10, out_);
    c = mix(c, BA_EDGE, lip * 0.55);
    // snow lies on the steps, thicker at the back, and drips over the lip here and there
    float lie = fl_fbm(uv + 0.015 * fl_g2(uv, vec2(12.0, 12.0), 34.0), vec2(9.0, 12.0), 22.0);
    float snow = smoothstep(0.58, 0.62, lie + 0.22 * (1.0 - from_top / max(lipy, 0.01))) * cap;
    float drip = lipy + 0.30 * (fl_fbm(uv, vec2(26.0, 3.0), 35.0) - 0.42);
    snow = max(snow, smoothstep(0.04, 0.10, out_) * step(lipy, from_top + 0.02) * (1.0 - smoothstep(drip - 0.02, drip, from_top)) * smoothstep(0.50, 0.56, lie));
    snow *= smoothstep(0.02, 0.05, side);
    // and packs in the joints here and there
    float pack = seam * smoothstep(0.55, 0.62, fl_fbm(uv, vec2(5.0, 4.0), 24.0));
    float white = max(snow, pack * 0.8);
    c = mix(c, mix(BA_ICE, BA_SNOW, fl_fbm(uv, vec2(12.0, 14.0), 27.0)), white);
    h += snow * 0.12 + pack * 0.16; 
    rr = mix(rr, 0.70, white);
    Fl o;
    o.h = fl_sat(h);
    o.c = fl_c(c);
    o.r = fl_sat(rr);
    return o;
}
"""

LICHEN = """
// broken block faces: the highest of many tilted, flat-sided chips. (height, id, edge)
vec4 fl_blocks(vec2 uv, vec2 f, float slope, float s) {
    vec2 p = uv * f;
    vec2 i = floor(p);
    float b1 = -9.0;
    float b2 = -9.0;
    vec2 id = vec2(0.0);
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
        vec2 c = i + vec2(float(x), float(y));
        vec2 w = mod(c, f);
        vec2 d = p - c - fl_hash2(w + s);
        float z = fl_hash(w + s + 4.0) * 0.7;
        float fall = -9.0;
        for (int q = 0; q < 5; q++) {
            float an = (float(q) + 0.8 * fl_hash(w + s + float(q) * 5.0)) * 1.2566;
            fall = max(fall, dot(d, vec2(cos(an), sin(an))) * (0.5 + 1.1 * fl_hash(w + s + 50.0 + float(q))));
        }
        float top = dot(d, fl_hash2(w + s + 8.0) - 0.5) * 0.55;
        float h = z + min(top, 0.42 - fall * slope);
        if (h > b1) { b2 = b1; b1 = h; id = w; } else if (h > b2) b2 = h;
    }
    return vec4(b1, id, b1 - b2);
}
Fl fl_lichen(vec2 uv) {
    vec2 w = uv + 0.018 * fl_g2(uv, vec2(5.0, 5.0), 1.0) + 0.004 * fl_g2(uv, vec2(30.0, 30.0), 2.0);
    vec4 a = fl_blocks(w, vec2(4.0, 3.0), 0.95, 10.0);
    vec4 b = fl_blocks(w, vec2(11.0, 9.0), 0.9, 30.0);
    float rough = fl_fbm(uv, vec2(14.0, 14.0), 3.0);
    float grain = fl_g(uv, vec2(130.0, 130.0), 4.0);
    // veins and streaks of the slate-blue rock run down to the left
    vec2 sh = vec2(uv.x + uv.y, uv.y);
    float vein = fl_g(sh + 0.02 * fl_g2(uv, vec2(6.0, 6.0), 6.0), vec2(34.0, 5.0), 5.0);
    // deep splits
    vec4 k = fl_cells(w + vec2(0.0, 0.0), vec2(3.0, 2.0), 7.0);
    float kw = 0.004 + 0.040 * smoothstep(-0.1, 0.4, fl_g(uv, vec2(3.0, 3.0), 8.0));
    float crack = 1.0 - smoothstep(kw * 0.5, kw + 0.012, k.x);
    crack *= smoothstep(0.50, 0.60, fl_fbm(uv, vec2(5.0, 5.0), 9.0));  // most joints stay closed
    float edge = 1.0 - smoothstep(0.0, 0.035, a.w);
    float edge2 = 1.0 - smoothstep(0.0, 0.03, b.w);
    float h = 0.14 + a.x * 0.80 + (b.x - 0.5) * 0.22 + (rough - 0.5) * 0.12 + vein * 0.035 + grain * 0.012;
    float base = h;
    h -= crack * 0.40;
    vec3 c = mix(LI_DARK, LI_MID, fl_sat(rough * 0.75 + 0.55 * fl_hash(a.yz + 2.0) - 0.15));
    c = mix(c, LI_PALE, fl_sat(fl_hash(b.yz + 2.0) - 0.35) * 0.95);
    c *= 1.0 + vein * 0.45 + grain * 0.22;
    c = mix(c, LI_DARK * 0.7, max(edge * 0.5, edge2 * 0.35));
    c = mix(c, LI_DARK * 0.35, crack);
    float r = 0.70 + 0.2 * rough;
    // iron stains
    float rust = smoothstep(0.56, 0.74, fl_fbm(w, vec2(3.0, 5.0), 40.0)) * smoothstep(0.35, 0.65, fl_fbm(uv, vec2(16.0, 12.0), 41.0));
    c = mix(c, LI_RUST, rust * 0.72 * (1.0 - crack));
    // snow in the hollows and along the upper lips
    float sn = fl_fbm(uv + 0.02 * fl_g2(uv, vec2(8.0, 8.0), 50.0), vec2(11.0, 17.0), 51.0) + (0.45 - base) * 0.45 + edge * 0.06;
    float snow = smoothstep(0.74, 0.79, sn) ;
    c = mix(c, mix(LI_ICE, LI_SNOW, fl_fbm(uv, vec2(10.0, 12.0), 52.0)), snow * 0.92);
    h += snow * 0.05;
    // lichen: crusts of small lobes, thick and pale in the middle, on the dry crowns
    vec2 lw = uv + 0.020 * fl_g2(uv, vec2(12.0, 12.0), 60.0) + 0.007 * fl_g2(uv, vec2(40.0, 40.0), 61.0);
    float area = fl_fbm(lw, vec2(9.0, 9.0), 62.0) + (base - 0.45) * 0.30 - snow * 0.4 - crack * 0.4;
    vec4 lobe = fl_cells(lw, vec2(48.0, 48.0), 63.0);
    float th = 0.565 + (fl_hash(lobe.yz) - 0.5) * 0.20;
    float li = smoothstep(th, th + 0.025, area);
    float lump = fl_sat(1.0 - lobe.w * 1.1);
    vec3 lc = mix(LI_MOSS, LI_LICHEN, fl_sat(lump * 0.9 + (area - th) * 2.2));
    lc = mix(lc, LI_BLOOM, smoothstep(0.08, 0.2, area - th) * fl_hash(lobe.yz + 3.0) * 0.8);
    lc *= 0.82 + 0.6 * (fl_fbm(uv, vec2(60.0, 60.0), 64.0) - 0.25);
    c = mix(c, lc, li * 0.95);
    h += li * (0.025 + lump * 0.05);
    r = mix(r, 0.93, li);
    r = mix(r, 0.75, snow);
    Fl o;
    o.h = fl_sat(h);
    o.c = fl_c(c);
    o.r = fl_sat(r);
    return o;
}
"""

# Colours as seen on the board (0..255), and the gain that brings the finished mean on the swatch.
PALETTES = {
    "snow": ((1.03, 1.05, 0.97), {
        "SN_CREAM": (252, 238, 212), "SN_BLUE": (178, 211, 224), "SN_SHADE": (158, 186, 214), "SN_VIOLET": (134, 134, 204)}),
    "ice": ((1.06, 1.07, 0.99), {
        "IC_DEEP": (10, 28, 48), "IC_MID": (26, 54, 82), "IC_HAZE": (42, 78, 108), "IC_VEIL": (110, 142, 164),
        "IC_WHITE": (206, 224, 232)}),
    "pack": ((0.99, 1.04, 1.0), {
        "PK_SNOW": (214, 222, 234), "PK_SHADE": (168, 196, 222), "PK_WARM": (230, 230, 230), "PK_ICE": (130, 196, 226),
        "PK_BLUE": (44, 128, 184), "PK_DEEP": (12, 70, 124)}),
    "gravel": ((1.10, 1.32, 1.42), {
        "GR_A": (142, 124, 104), "GR_B": (112, 108, 106), "GR_C": (120, 98, 78), "GR_D": (96, 82, 84), "GR_E": (160, 148, 130),
        "GR_SAND": (168, 148, 126), "GR_EARTH": (92, 76, 60), "GR_ICE": (134, 146, 158), "GR_FROST": (190, 180, 182),
        "GR_KELP": (42, 27, 9), "GR_GOLD": (74, 50, 22)}),
    "basalt": ((0.90, 0.95, 0.90), {
        "BA_DARK": (30, 32, 40), "BA_MID": (70, 74, 86), "BA_BROWN": (84, 70, 62), "BA_EDGE": (124, 116, 112), "BA_TOP": (92, 84, 80),
        "BA_ICE": (116, 144, 184), "BA_SNOW": (190, 200, 222)}),
    "lichen": ((0.96, 1.0, 1.02), {
        "LI_DARK": (48, 62, 76), "LI_MID": (96, 114, 130), "LI_PALE": (142, 154, 164), "LI_RUST": (140, 82, 48),
        "LI_ICE": (150, 172, 198), "LI_SNOW": (216, 220, 228), "LI_MOSS": (92, 102, 56), "LI_LICHEN": (158, 164, 108),
        "LI_BLOOM": (208, 204, 156)}),
}


def surface(key, code, normal_strength):
    """One custom shader node with outputs height, colour, roughness."""
    gain, colours = PALETTES[key]
    head = "".join("const vec3 %s = vec3(%.4f, %.4f, %.4f);\n" % ((n,) + tuple(v / 255.0 for v in rgb))
                   for n, rgb in colours.items())
    head += "vec3 fl_c(vec3 c) { return clamp(c * vec3(%.3f, %.3f, %.3f), 0.0, 1.0); }\n" % gain

    def recipe(g):
        node = g.node("shader")
        g.nodes[-1]["shader_model"] = {
            "name": "fl_" + key, "code": "", "instance": "", "global": COMMON + head + code,
            "inputs": [], "parameters": [],
            "outputs": [{"type": "f", "f": "fl_%s($uv).h" % key},
                        {"type": "rgb", "rgb": "fl_%s($uv).c" % key},
                        {"type": "f", "f": "fl_%s($uv).r" % key},
                        {"type": "f", "f": "1.0 - fl_%s($uv).h" % key}],
        }
        g.material(node, node, roughness=node, normal_strength=normal_strength, depth_scale=0.5)
        for c in g.connections:  # pick the right output of the shader node for each map
            if c["from"] == node and c["to"] == "Material":
                c["from_port"] = {0: 1, 2: 2, 6: 3 if _export_is_depth() else 0}[c["to_port"]]
    return recipe


MATERIALS = {
    "floe_combed_snow": Material(
        surface("snow", SNOW, 0.6), 4.0, 0.16, "land_floe", ("floe",),
        "Neve pettinata dal vento: creste sinuose color crema, fianchi azzurri e conche viola", cavity=0.25, saturation=0.6),
    "floe_black_ice": Material(
        surface("ice", BLACK_ICE, 0.6), 3.0, 0.03, "land_floe", ("floe",),
        "Ghiaccio nero trasparente con file di bolle intrappolate, crepe bianche e veli", cavity=0.2, ink=False),
    "floe_pack_ice": Material(
        surface("pack", PACK, 0.9), 4.0, 0.30, "land_floe", ("floe",),
        "Banchisa spezzata: lastroni innevati, schegge affondate e fenditure di ghiaccio blu", cavity=0.35),
    "floe_gravel_kelp": Material(
        surface("gravel", GRAVEL, 0.7), 3.0, 0.14, "land_floe", ("floe",),
        "Spiaggia ghiacciata di ghiaia e ciottoli, con pellicola di ghiaccio e fuco brinato", cavity=0.5),
    "floe_basalt_columns": Material(
        surface("basalt", BASALT, 1.0), 3.0, 0.32, "land_floe", ("floe",),
        "Colonne di basalto viste di fianco: prismi spezzati, giunti profondi e neve sui gradini", cavity=0.5),
    "floe_lichen_rock": Material(
        surface("lichen", LICHEN, 0.8), 3.0, 0.24, "land_floe", ("floe",),
        "Roccia grigio-azzurra fratturata con croste di licheni, macchie di ruggine e neve", cavity=0.5),
}
