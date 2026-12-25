"""The Narrows (sea gorge and harbour): the surfaces of the board narrows-1-rocce-terreni.

Each material is one custom shader node inside the Material Maker graph (see family_rock.py). The
loose elements (pebbles, shells, starfish, plants, barnacles) are packed here in Python, without
overlaps and with a fixed seed, and handed to the shader as constant arrays: no stamp repeats.
"""
import math
import random

from common import Material
from family_rock import _LIB, _custom

_MORE = _LIB + """
vec2 nr_rot(vec2 p, float a) { float s = sin(a), c = cos(a); return vec2(c * p.x + s * p.y, -s * p.x + c * p.y); }
vec2 nr_near(vec2 uv, vec2 at) { return fract(uv - at + 0.5) - 0.5; }
vec3 nr_ramp(float t, vec3 a, vec3 b, vec3 c, vec3 d) {
	t = clamp(t, 0.0, 1.0) * 3.0;
	return t < 1.0 ? mix(a, b, t) : (t < 2.0 ? mix(b, c, t - 1.0) : mix(c, d, t - 2.0));
}
// brush strokes: fbm stretched along a direction made of whole tiles, so it still repeats
float nr_brush(vec2 uv, ivec2 f, int s) {
	vec2 q = rk_warp(uv, ivec2(4), 2, 0.03, s + 50);
	return rk_f(q, f, 3, s);
}
// Distance to the border of a Voronoi cell with rounded corners (k: smaller is rounder).
float nr_soft_edge(vec2 uv, ivec2 n, float jitter, int s, float k) {
	vec2 p = uv * vec2(n);
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	float best = 1e9; vec2 br = vec2(0.0); ivec2 bg = ivec2(0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 g = ivec2(x, y);
		vec2 r = vec2(g) + 0.5 + (rk_h3(rk_wrap(i + g, n), s).xy - 0.5) * jitter - f;
		if (dot(r, r) < best) { best = dot(r, r); br = r; bg = g; }
	}
	float sum = 0.0;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 g = bg + ivec2(x, y);
		vec2 r = vec2(g) + 0.5 + (rk_h3(rk_wrap(i + g, n), s).xy - 0.5) * jitter - f;
		vec2 d = r - br;
		if (dot(d, d) > 1e-5) sum += exp(-k * dot(0.5 * (br + r), normalize(d)));
	}
	return max(0.0, -log(max(sum, 1e-9)) / k);
}
// Blades of grass, n cells per tile, rooted in every cell; flow is the main angle.
// Returns height 0..1 (0 where there is none); rnd is the random of the winning blade.
float nr_blades(vec2 uv, int n, float len, float wid, float flow, float spread, int s, out vec3 rnd, out float along) {
	vec2 p = uv * float(n);
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	float best = 0.0;
	rnd = vec3(0.5); along = 0.0;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 g = ivec2(x, y);
		ivec2 w = rk_wrap(i + g, ivec2(n));
		vec3 a = rk_h3(w, s), b = rk_h3(w, s + 9);
		vec2 d = nr_rot(f - vec2(g) - a.xy, flow + (a.z - 0.5) * spread);
		float t = d.x / (len * (0.6 + 0.4 * b.x));
		if (t < 0.0 || t > 1.0) continue;
		float across = d.y - (b.y - 0.5) * 0.7 * len * t * t;
		float half_w = wid * (0.35 + 0.65 * smoothstep(0.0, 0.3, t)) * pow(1.0 - t, 0.6);
		float e = abs(across) / max(half_w, 1e-4);
		if (e > 1.0) continue;
		float h = 0.25 + 0.3 * b.z + 0.3 * t + 0.15 * (1.0 - e * e);
		if (h > best) { best = h; rnd = b; along = t; }
	}
	return best;
}
"""


# Packing -----------------------------------------------------------------------------------
def pack(seed, layers, clump=0.0):
    """layers: (kind, count, r_min, r_max, clearance). Returns [(x, y, r, angle, kind, rnd, rnd, aspect)],
    r in tiles; big first; `clump` (0..1) refuses places far from the ones already taken."""
    rng = random.Random(seed)
    out = []
    for kind, count, lo, hi, clear in layers:
        done = tries = 0
        while done < count and tries < count * 400:
            tries += 1
            x, y, r = rng.random(), rng.random(), lo + (hi - lo) * rng.random() ** 1.5
            gap = 9.0
            for o in out:
                dx, dy = (abs(x - o[0]), abs(y - o[1]))
                gap = min(gap, math.hypot(min(dx, 1 - dx), min(dy, 1 - dy)) - (r + o[2]) * clear)
            if gap < 0 or (out and gap > 0.03 and rng.random() < clump):
                continue
            out.append((x, y, r, rng.random() * math.tau, kind, rng.random(), rng.random(), 0.68 + 0.28 * rng.random()))
            done += 1
    return out


def arrays(items):
    """The packed elements as two GLSL constant arrays, A (x, y, r, angle) and B (kind, rnd, rnd, aspect)."""
    def rows(part):
        return ",\n".join("vec4(%s)" % ", ".join("%.5f" % v for v in item[part:part + 4]) for item in items)
    n = len(items)
    return ("const int COUNT = %d;\nconst vec4 A[%d] = vec4[%d](\n%s);\nconst vec4 B[%d] = vec4[%d](\n%s);\n"
            % (n, n, n, rows(0), n, n, rows(4)))


# 1. Tide-line pebbles: ochre sand, big blue and sea-green pebbles, oyster shells, starfish ------
# kinds: 0 pebble, 1 shell, 2 starfish
_PEBBLES = arrays(pack(23, [(0, 8, 0.080, 0.112, 0.86), (2, 2, 0.080, 0.098, 0.95), (0, 16, 0.046, 0.068, 0.82),
                            (1, 14, 0.038, 0.070, 0.80), (0, 36, 0.022, 0.040, 0.86), (1, 9, 0.02, 0.03, 1.0),
                            (0, 62, 0.009, 0.018, 1.1)], clump=0.45)) + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float big = rk_f(uv, ivec2(4), 3, 3), fine = rk_n(uv, ivec2(300), 5), mid = rk_f(uv, ivec2(18), 3, 7);
	float wave = rk_warp(uv, ivec2(3), 3, 0.06, 11).y * 14.0;
	float rip = 0.5 + 0.5 * sin(wave * 6.2831853);
	float near = 0.0;                 // sand heaped, then shaded, round the stones
	float top = 0.0; vec3 tc = vec3(0.0); float tr = 0.6; float cover = 0.0;
	float base = 0.20 + 0.07 * big + 0.03 * rip * smoothstep(-0.2, 0.4, big) + 0.012 * mid + 0.008 * fine;
	for (int i = 0; i < COUNT; i++) {
		vec2 d = nr_near(uv, A[i].xy);
		float R = A[i].z;
		float l0 = length(d);
		if (l0 > R * 1.7) continue;
		near = max(near, 1.0 - smoothstep(R * 0.8, R * 1.4, l0));
		vec4 b = B[i];
		vec2 q = nr_rot(d, A[i].w) / R;
		float a = atan(q.y, q.x);
		int id = i * 13;
		if (b.x < 0.5) {              // pebble: a flattened, slightly lopsided ellipsoid
			vec2 e = vec2(q.x, q.y / b.w);
			float l = length(e) * (1.0 + 0.05 * sin(2.0 * a + b.y * 40.0) + 0.045 * sin(3.0 * a + b.z * 40.0) + 0.02 * sin(5.0 * a + b.y * 70.0) + 0.05 * rk_f(uv, ivec2(11), 2, 39));
			if (l >= 1.0) continue;
			float dome = pow(1.0 - pow(l, 2.3), 0.55) * (1.0 + 0.10 * rk_f(uv + b.yz, ivec2(14), 2, 38));
			float hh = 0.22 + (0.12 + 3.9 * min(R, 0.095)) * dome * (0.85 + 0.15 * b.z) + 0.07 * dome;
			if (hh < top) continue;
			top = hh; cover = smoothstep(1.0, 0.95, l);
			float k = b.y;
			vec3 col = k < 0.34 ? rk_rgb(0x64868F) : (k < 0.56 ? rk_rgb(0x5E918B) : (k < 0.72 ? rk_rgb(0x7CA5A4)
			         : (k < 0.82 ? rk_rgb(0x84B79C) : (k < 0.92 ? rk_rgb(0x96836F) : rk_rgb(0xE0C8A4)))));
			float br = nr_brush(uv + b.yz, ivec2(9, 26), 40), sp = rk_n(uv, ivec2(150), 41);
			col *= 1.0 + 0.38 * br + 0.05 * sp;
			col = mix(col, col * vec3(1.22, 1.24, 1.16) + 0.03, smoothstep(0.05, 0.4, rk_f(uv + b.zy, ivec2(12), 3, 43)) * 0.7);
			col = mix(col, rk_rgb(0x9A7A58), 0.6 * smoothstep(0.08, 0.5, rk_f(rk_warp(uv, ivec2(20), 3, 0.02, 46) + b.yz, ivec2(16), 3, 44)));
			float vein = abs(rk_f(uv + b.yz * 3.0, ivec2(9), 3, 45));
			col = mix(col, rk_rgb(0xBFD0C4), 0.55 * (1.0 - smoothstep(0.0, 0.025, vein)) * step(0.5, b.z));
			tc = mix(col * vec3(0.44, 0.40, 0.42), col, smoothstep(0.0, 0.30, 1.0 - l) * 0.75 + 0.25);
			tr = 0.28 + 0.16 * br + 0.1 * b.z;
		} else if (b.x < 1.5) {       // oyster shell: a ribbed fan with a frilled rim
			vec2 e = vec2(q.x + 0.75, q.y * 1.12);       // from the hinge
			float fa = atan(e.y, e.x), rib = sin(fa * 13.0 + 2.0 * sin(fa * 3.0 + b.y * 9.0));
			float edge = 1.62 * (1.0 - (0.10 + 0.14 * b.z) * fa * fa) * (1.0 + 0.055 * rib + 0.09 * sin(fa * 3.0 + b.z * 20.0) + 0.05 * sin(fa * 7.0 + b.y * 20.0));
			float l = length(e) / edge;
			if (l >= 1.0 || abs(fa) > 1.45) continue;
			float ring = fract(l * 4.5 + 0.10 * rib + 0.3 * rk_n(uv, ivec2(30), 51));
			float body = pow(max(0.0, 1.0 - pow(abs(l * 2.0 - 1.0), 3.0)), 0.5) * (1.0 + 0.25 * rk_f(uv + b.yz, ivec2(15), 2, 53)) * smoothstep(1.45, 1.1, abs(fa));
			float hh = 0.23 + (0.10 + 2.3 * R) * body * (0.82 + 0.09 * rib * l + 0.10 * ring);
			if (hh < top) continue;
			top = hh; cover = smoothstep(1.0, 0.94, l);
			vec3 col = mix(rk_rgb(0xFAEEDC), rk_rgb(0xEBC4AC), smoothstep(0.1, 0.9, 1.0 - l + 0.3 * (b.y - 0.5)));
			col = mix(col, rk_rgb(0xB08A84), 0.55 * smoothstep(0.55, 1.0, 1.0 - ring) * (0.4 + 0.6 * b.z));
			col = mix(col, rk_rgb(0x8E6A5E), 0.30 * smoothstep(0.1, -0.9, rib) * l);
			col *= 1.0 + 0.08 * rk_n(uv, ivec2(110), 52);
			tc = mix(col * vec3(0.52, 0.42, 0.40), col, smoothstep(0.0, 0.10, 1.0 - l));
			tr = 0.42;
		} else {                      // starfish: five tapering arms, a ridge of bumps on each
			a += 0.16 * sin(l0 / R * 4.0 + b.y * 6.0);
			float s = 6.2831853 / 5.0, k = floor(a / s + 0.5);
			float reach = 0.88 + 0.12 * rk_h3(ivec2(int(k), id), 61).x;
			vec2 m = length(q) * vec2(cos(a - k * s), sin(a - k * s));
			float along = clamp(m.x / reach, 0.0, 1.0);
			float wd = mix(0.42, 0.08, pow(along, 0.62));
			float l = length(vec2(max(m.x - reach * 0.93, 0.0), m.y)) / wd;
			if (l >= 1.0) continue;
			float body = sqrt(1.0 - l * l);
			vec2 bp = m * vec2(9.0, 11.0);
			float dots = smoothstep(0.42, 0.15, length(fract(bp + vec2(0.0, 0.5)) - 0.5));
			float hh = 0.24 + 0.25 * body * mix(1.0, 0.6, along) + 0.014 * dots * body;
			if (hh < top) continue;
			top = hh; cover = smoothstep(1.0, 0.92, l);
			vec3 col = mix(rk_rgb(0xD9502F), rk_rgb(0xF0834F), body * body * 0.8);
			col = mix(col, rk_rgb(0xF6B384), 0.35 * dots) * (1.0 + 0.1 * mid);
			tc = mix(col * vec3(0.55, 0.38, 0.40), col, smoothstep(0.0, 0.35, 1.0 - l));
			tr = 0.62;
		}
	}
	base += 0.05 * near;
	vec3 sand = nr_ramp(0.5 + 0.9 * big + 0.25 * mid, rk_rgb(0xB58A5C), rk_rgb(0xCDA46F), rk_rgb(0xDAB580), rk_rgb(0xE8C995));
	sand *= 1.0 + 0.055 * fine + 0.10 * nr_brush(uv, ivec2(10, 34), 71) + 0.05 * (rip - 0.5);
	sand = mix(sand, sand * vec3(0.70, 0.60, 0.55), near * 0.55);
	float grit = rk_vor(uv, ivec2(70), 1.0, 81).f1;
	sand = mix(sand, rk_rgb(0x7A5C46), 0.6 * smoothstep(0.16, 0.10, grit) * step(0.1, rk_n(uv, ivec2(9), 82)));
	c = mix(sand, tc, cover);
	h = max(base, mix(base, top, cover));
	r = mix(0.86 - 0.25 * smoothstep(0.1, -0.4, big), tr, cover);
}
"""


# 2. Clifftop turf: bright combed grass, violet-grey slabs breaking through, broad-leaved plants ---
_TURF = arrays(pack(5, [(0, 5, 0.052, 0.066, 0.62), (0, 11, 0.034, 0.048, 0.66), (0, 9, 0.024, 0.032, 0.7)], clump=0.75)) + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float low = rk_f(uv, ivec2(3), 3, 3), mid = rk_f(uv, ivec2(9), 3, 5), fine = rk_n(uv, ivec2(220), 6);
	// slabs: cells sheared to lean the same way, two sizes, each a tilted plane
	vec2 w = rk_warp(uv, ivec2(6), 4, 0.026, 9);
	vec2 sh = vec2(w.x + w.y, w.y);
	rk_cell a = rk_vor(sh, ivec2(8, 4), 1.0, 13);
	rk_cell b = rk_vor(sh + 0.13, ivec2(15, 9), 1.0, 15);
	float plane = dot(a.to, a.rnd.xy - 0.5) * 0.85 + dot(b.to, b.rnd.xy - 0.5) * 0.60;
	float joint = mix(0.35, 1.0, smoothstep(0.0, 0.06 + 0.10 * a.rnd.y, a.edge)) * (1.0 - 0.18 * step(0.45, b.rnd.z) * (1.0 - smoothstep(0.0, 0.05, b.edge)));
	float rock = 0.16 + (0.26 + 0.20 * a.rnd.z + 0.07 * b.rnd.z + plane * 0.55) * joint + 0.025 * rk_f(uv, ivec2(40), 3, 17);
	vec3 rc = nr_ramp(a.rnd.z * 0.6 + b.rnd.y * 0.4, rk_rgb(0x857A94), rk_rgb(0x9C8FA0), rk_rgb(0xAC9DA2), rk_rgb(0xC0B0A8));
	rc *= 1.0 + 0.55 * plane + 0.14 * nr_brush(sh, ivec2(14, 40), 19) + 0.04 * fine;
	rc = mix(rk_rgb(0x625B94), rc, smoothstep(0.30, 0.95, joint));
	float vein = abs(rk_f(sh, ivec2(12, 9), 4, 23));
	rc = mix(rc, rk_rgb(0x5A5084), 0.55 * (1.0 - smoothstep(0.0, 0.03, vein)));

	// where the turf stops: patches with a frayed rim, joints kept green near it
	float open_ = rk_f(rk_warp(uv, ivec2(5), 3, 0.05, 25), ivec2(3), 3, 27) + 0.10 * (joint - 0.7) + 0.05 * a.rnd.x;
	float flow = 1.75 + 1.1 * rk_n(uv, ivec2(4), 31) + 0.35 * rk_n(uv, ivec2(9), 32);
	vec3 k1, k2; float t1, t2;
	float g1 = nr_blades(uv, 30, 1.95, 0.26, flow, 0.8, 33, k1, t1);      // soft combed mass
	float g2 = nr_blades(uv + 0.37, 30, 1.95, 0.075, flow + 0.1, 1.0, 34, k2, t2);   // single blades over it
	g2 *= step(0.45, k2.x);
	float comb = max(g1 * 0.86, g2);
	bool top = g2 >= g1 * 0.86;
	vec3 kk = top ? k2 : k1;
	float tt = top ? t2 : t1;
	float rim = open_ - 0.17 - 0.10 * comb;                       // blades hang over the rock
	float turf = 1.0 - smoothstep(-0.01, 0.012, rim);
	float edge_in = smoothstep(-0.30, 0.0, rim);                   // 1 at the rim
	float cushion = 0.40 + 0.13 * low + 0.07 * mid - 0.10 * edge_in;
	float gh = cushion + 0.12 * comb;
	vec3 gc = nr_ramp(0.5 + 0.85 * low + 0.55 * mid, rk_rgb(0x809C40), rk_rgb(0x9CB242), rk_rgb(0xB3C14A), rk_rgb(0xC9D060));
	gc *= 0.86 + 0.20 * comb + 0.16 * (kk.z - 0.5) + 0.10 * tt;
	gc = mix(gc, rk_rgb(0xDBDD84), 0.28 * smoothstep(0.35, 1.0, tt) * step(0.45, kk.x));
	gc = mix(gc, rk_rgb(0x6C8C4A), 0.5 * step(0.78, kk.y));
	gc = mix(gc, gc * vec3(0.80, 0.82, 0.74), smoothstep(0.35, 0.05, comb));
	c = mix(rc, gc, turf);
	h = mix(rock, gh, turf);
	r = mix(0.74 + 0.1 * mid, 0.86, turf);
	c = mix(c, c * vec3(0.50, 0.46, 0.62), (1.0 - turf) * (1.0 - smoothstep(0.0, 0.05, rim)));   // shade under the turf lip

	// plants: a rosette of broad, toothed, blue-green leaves, two storeys
	for (int i = 0; i < COUNT; i++) {
		vec2 d = nr_near(uv, A[i].xy);
		float R = A[i].z * 1.25;
		float l0 = length(d) / R;
		if (l0 > 1.15 || open_ > 0.20) continue;
		c = mix(c, c * vec3(0.55, 0.66, 0.60), smoothstep(1.15, 0.5, l0) * 0.6);
		for (int st = 0; st < 2; st++) {
			float n = st == 0 ? 7.0 : 5.0, s = 6.2831853 / n;
			vec2 q = nr_rot(d / R, A[i].w + float(st) * 0.5 + B[i].y);
			float an = atan(q.y, q.x), kf = floor(an / s + 0.5);
			for (int o = -1; o <= 1; o++) {
				float kk2 = mod(kf + float(o) + n, n);
				vec3 u = rk_h3(ivec2(int(kk2), i * 3 + st), 91);
				float reach = (st == 0 ? 1.0 : 0.62) * (0.62 + 0.38 * u.x);
				vec2 m = nr_rot(q, (kf + float(o)) * s + (u.y - 0.5) * 0.7);
				float t = m.x / reach;
				if (t <= 0.0 || t >= 1.0) continue;
				float ac = m.y - (u.z - 0.5) * 0.35 * t * t;
				float wd = reach * 0.25 * pow(sin(3.14159 * pow(t, 0.8)), 0.8) * (1.0 + 0.24 * (abs(fract(t * 5.0) - 0.5) * 2.0 - 0.5));
				float e = abs(ac) / max(wd, 1e-4);
				if (e >= 1.0) continue;
				float rib = 1.0 - smoothstep(0.0, 0.14, e);
				float ph = cushion + 0.14 + 0.13 * float(st) + 0.13 * sin(t * 2.6) + 0.05 * u.z + 0.07 * e - 0.03 * rib;
				if (ph < h) continue;
				h = ph;
				vec3 pc = mix(rk_rgb(0x2F7E60), rk_rgb(0x64B283), clamp(0.15 + 0.55 * t + 0.4 * (u.x - 0.5) + 0.25 * float(st), 0.0, 1.0));
				pc *= ac > 0.0 ? 1.08 : 0.86;
				pc = mix(pc, rk_rgb(0x9CCB82), 0.55 * rib);
				pc *= mix(0.55, 1.0, smoothstep(0.0, 0.16, 1.0 - e)) * mix(0.6, 1.0, smoothstep(0.0, 0.35, t));
				c = pc; r = 0.55;
			}
		}
	}
}
"""


# 3. Kelp shelf: indigo wet rock in flowing ledges, dark weed, turquoise pools, white barnacles -----
def _barnacles(seed):
    """Clusters of two to four cups each."""
    rng = random.Random(seed)
    out = []
    for x, y, _, _, _, _, _, _ in pack(seed, [(0, 13, 0.05, 0.075, 1.0)]):
        size, turn = 0.021 + 0.015 * rng.random(), rng.random() * math.tau
        for k in range(rng.choice((1, 2, 2, 3, 4))):
            a = turn + k * 2.2 + rng.random() * 0.5
            d = 0.0 if k == 0 else size * (1.45 + 0.3 * rng.random())
            out.append(((x + d * math.cos(a)) % 1, (y + d * math.sin(a)) % 1, size * (1.0 if k == 0 else 0.55 + 0.35 * rng.random()),
                        rng.random() * math.tau, 0, rng.random(), rng.random(), 0.86 + 0.14 * rng.random()))
    return out


_KELP = arrays(_barnacles(31)) + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 w = rk_warp(uv, ivec2(3), 3, 0.05, 3);
	float low = rk_f(w, ivec2(3, 5), 3, 5);
	float fl = rk_f(w, ivec2(4, 11), 3, 7);                       // ledges drawn out along x
	float fl2 = rk_f(w + 0.02 * fl, ivec2(9, 30), 3, 9);
	float ledge = fract(fl * 2.6 + fl2 * 0.5 + 0.5);              // terraces: gentle back, sharp lip
	float lip = smoothstep(0.0, 0.25, ledge) * (1.0 - 0.75 * smoothstep(0.86, 1.0, ledge));
	float fine = rk_n(uv, ivec2(240), 11);
	float ground = 0.36 + 0.30 * low + 0.10 * fl + 0.09 * (lip - 0.5) + 0.06 * fl2;
	vec3 rc = nr_ramp(0.5 + 0.8 * fl + 0.7 * fl2, rk_rgb(0x4A5A84), rk_rgb(0x60749E), rk_rgb(0x7282AC), rk_rgb(0x8C9ABC));
	rc = mix(rc, rk_rgb(0x4B8590), 0.75 * smoothstep(-0.05, 0.4, rk_f(w, ivec2(4, 12), 4, 13)));
	rc = mix(rc * vec3(0.50, 0.52, 0.62), rc, lip * 0.7 + 0.3);
	rc *= 1.0 + 0.04 * fine;
	h = ground; r = 0.30 + 0.18 * fl2;

	// weed: long wet fronds plastered along the ledges, olive, teal and nearly black
	float wm = rk_f(rk_warp(uv, ivec2(8), 3, 0.03, 15), ivec2(4, 9), 4, 17);
	float flow = 0.45 * rk_n(uv, ivec2(4), 19) + 0.25 * rk_n(uv, ivec2(9), 20);
	vec3 k1, k2; float t1, t2;
	float g1 = nr_blades(uv, 24, 1.85, 0.12, flow, 0.9, 21, k1, t1);
	float g2 = nr_blades(uv + 0.43, 40, 1.85, 0.17, flow + 3.1416, 1.3, 22, k2, t2);
	float comb = max(g1, g2 * 0.85);
	vec3 kk = g1 >= g2 * 0.85 ? k1 : k2;
	float weed = smoothstep(-0.02, 0.03, wm - 0.12 + 0.24 * comb);
	float hue = 0.5 + 1.1 * rk_f(w + 0.3, ivec2(5, 12), 3, 24) + 0.35 * (kk.x - 0.5);
	vec3 wc = nr_ramp(hue, rk_rgb(0x2A5C6C), rk_rgb(0x3C8A8C), rk_rgb(0x4A6E62), rk_rgb(0x6E7046));
	wc *= 0.74 + 0.72 * comb + 0.25 * (kk.y - 0.5);
	c = mix(rc, wc, weed);
	h = mix(h, ground + 0.02 + 0.10 * comb, weed);
	r = mix(r, 0.38, weed);

	// pools in the hollows: flat, clear, with a pale rim
	float level = 0.232 + 0.006 * rk_n(uv, ivec2(26), 26);
	float bottom = 0.36 + 0.36 * low + 0.16 * fl;                 // smoother than the ledges, clean shores
	float wet = 1.0 - smoothstep(-0.006, 0.006, bottom - level);
	vec3 pc = mix(rk_rgb(0x36B3A0), rk_rgb(0x239490), smoothstep(0.0, 0.14, level - bottom));
	pc *= 1.0 + 0.10 * nr_brush(uv, ivec2(5, 14), 28);
	float shore = 1.0 - smoothstep(0.006, 0.016, abs(bottom - level));
	c = mix(c, c * vec3(0.52, 0.55, 0.62), 1.0 - smoothstep(0.0, 0.05, abs(bottom - level - 0.03)));
	c = mix(c, pc, wet);
	c = mix(c, rk_rgb(0x8AD6C6), shore * 0.55 * smoothstep(-0.1, 0.4, rk_n(uv, ivec2(34), 29)));
	h = mix(h, min(h, 0.21), wet);
	h = mix(h, 0.20, smoothstep(0.0, 0.02, level - bottom));
	r = mix(r, 0.05, wet);
	// glints of standing water on the ledges
	float gl = smoothstep(0.47, 0.60, rk_f(w, ivec2(16, 60), 2, 37)) * (1.0 - weed) * (1.0 - wet);
	c = mix(c, rk_rgb(0xA9BEDC), gl * 0.7);

	// barnacles: cups of overlapping plates round a dark mouth
	for (int i = 0; i < COUNT; i++) {
		vec2 d = nr_near(uv, A[i].xy);
		float R = A[i].z * 1.12, l0 = length(d) / R;
		if (l0 > 1.7) continue;
		c = mix(c, c * vec3(0.40, 0.38, 0.52), smoothstep(1.6, 0.8, l0) * 0.75);
		vec2 q = nr_rot(d, A[i].w) / R; q.y /= B[i].w;
		// two crowns of pointed plates, the inner one taller, leaning round an off-centre mouth
		float l = 9.0, p = 0.0, wall = 0.0, inner = 0.0;
		for (int k = 0; k < 2; k++) {
			vec2 qq = (q - (k == 0 ? vec2(0.0) : vec2(0.16, 0.10))) / (k == 0 ? 1.0 : 0.60);
			float n = k == 0 ? 5.0 : 4.0, a = atan(qq.y, qq.x) + float(k) * 0.8 + B[i].y * 5.0;
			float pp = fract(a / 6.2831853 * n + 0.12 * sin(a + B[i].z * 9.0));
			float ll = length(qq) * (0.92 + 0.20 * pow(abs(pp - 0.5) * 2.0, 3.0) + 0.06 * sin(a * 2.0 + B[i].y * 20.0));
			if (ll < 1.0) { l = ll; p = pp; inner = float(k); }
			else if (k == 0) l = min(l, ll);
		}
		if (l >= 1.0) continue;
		wall = smoothstep(1.0, 0.55, l);
		float seam = smoothstep(0.32, 0.5, abs(p - 0.5));
		float mouth = inner * (1.0 - smoothstep(0.26, 0.42, l));
		float hh = 0.42 + 0.25 * sqrt(wall) + inner * (0.10 + 0.20 * sqrt(wall)) - 0.34 * mouth - 0.05 * seam;
		h = max(hh, h + 0.02);
		vec3 bc = mix(rk_rgb(0xC7AFA0), rk_rgb(0xFBF1E0), wall * (0.6 + 0.4 * inner));
		bc *= (1.0 - 0.24 * seam) * (1.0 + 0.10 * sin(l * 26.0) * (1.0 - wall));
		bc = mix(bc, rk_rgb(0x54424A), mouth * 0.85);
		c = mix(bc * vec3(0.50, 0.42, 0.46), bc, smoothstep(0.0, 0.14, 1.0 - l));
		r = 0.7;
	}
}
"""


# 4. Salt crust: cream plates with white rims, sinking on one side under shallow sea-green brine ----
_SALT = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 w = rk_warp(uv, ivec2(5), 4, 0.034, 3);
	const ivec2 N = ivec2(4, 5);
	rk_cell a = rk_vor(w, N, 0.95, 11);
	float edge = nr_soft_edge(w, N, 0.95, 11, 22.0);
	rk_cell b = rk_vor(rk_warp(uv, ivec2(9), 4, 0.04, 4) + 0.21, ivec2(9, 10), 1.0, 13);
	float low = rk_f(uv, ivec2(2, 2), 3, 5), mid = rk_f(uv, ivec2(10), 4, 7), fine = rk_n(uv, ivec2(260), 9);
	float frost = rk_f(uv, ivec2(44), 3, 15);
	float bed = 0.10 * (a.rnd.z - 0.5) + 0.60 * low - 0.01;           // height of the plate over the brine
	float e = edge + 0.012 * mid - 0.014 * (0.5 + a.rnd.y);
	float body = 1.0 - exp(-max(e, 0.0) * 17.0);
	float vein = (1.0 - smoothstep(0.0, 0.030, b.edge)) * step(0.55, b.rnd.x) * smoothstep(0.04, 0.2, e);
	float plate = 0.27 + min(bed, 0.12) + 0.34 * body + 0.06 * mid + 0.03 * frost + 0.035 * vein;
	float level = 0.40;
	float dry = smoothstep(-0.014, 0.014, plate - level);

	vec3 pc = nr_ramp(0.55 + 0.9 * mid + 0.35 * (a.rnd.x - 0.5), rk_rgb(0xDFCDBB), rk_rgb(0xE9DDCE), rk_rgb(0xF0E8DE), rk_rgb(0xF7F2EA));
	pc = mix(pc, rk_rgb(0xECC4A6), 0.55 * smoothstep(0.0, 0.45, nr_brush(uv, ivec2(6, 13), 17)));
	pc = mix(pc, rk_rgb(0xD6E0D8), 0.45 * smoothstep(0.05, 0.45, rk_f(uv, ivec2(6), 3, 19)));
	pc = mix(pc, rk_rgb(0xE5B898), 0.45 * smoothstep(0.02, 0.06, e) * (1.0 - smoothstep(0.06, 0.16, e)) * step(0.4, a.rnd.x));
	pc = mix(pc, rk_rgb(0xFFFBF3), 0.75 * vein);
	pc *= 1.0 + 0.05 * frost + 0.02 * fine;

	// brine: drowned plates show through, their seams stand as white threads of salt
	float deep = clamp((level - plate) * 3.0, 0.0, 1.0);
	vec3 bc = mix(rk_rgb(0xB4D6C8), rk_rgb(0x86BAAF), deep);
	bc *= 1.0 + 0.12 * nr_brush(uv, ivec2(4, 11), 23);
	float sunk = smoothstep(0.05, -0.10, bed);
	float thread = (1.0 - smoothstep(0.010, 0.034, edge + 0.02 * mid)) * sunk;
	float thin = (1.0 - smoothstep(0.0, 0.030, b.edge + 0.02 * mid)) * sunk * step(0.35, b.rnd.y);
	float salt = max(thread, thin * 0.7);
	float foam = (1.0 - smoothstep(0.0, 0.05, level - plate + 0.02 * frost)) * (1.0 - dry);
	bc = mix(bc, rk_rgb(0xF6F6EE), max(salt * 0.9, foam * 0.75));

	c = mix(bc, pc, dry);
	h = mix(0.35 + 0.05 * salt + 0.03 * foam, plate, dry);
	r = mix(mix(0.07, 0.55, salt), 0.80 + 0.1 * frost, dry);
}
"""


# 5. Gorge cliff: warm grey-brown pillars split in chiselled blocks, indigo in the clefts -----------
_GORGE = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 w = rk_warp(uv, ivec2(4), 4, 0.022, 3);
	// pillars, blocks inside them, chisel facets on the blocks: three sizes of broken plane
	rk_cell a = rk_vor(w + vec2(0.05 * sin(w.y * 6.2831853), 0.0), ivec2(7, 2), 0.9, 11);
	rk_cell b = rk_vor(w + 0.17, ivec2(9, 3), 1.0, 13);
	rk_cell d = rk_vor(rk_warp(uv, ivec2(9), 2, 0.008, 5) + 0.31, ivec2(16, 6), 1.0, 15);
	float open_ = 0.35 + 0.65 * smoothstep(-0.25, 0.25, rk_n(uv, ivec2(6, 4), 14));
	float cleft = mix(1.0, smoothstep(0.0, 0.055, a.edge), open_);
	float split = mix(1.0, smoothstep(0.0, 0.035, b.edge), 0.75 * step(0.55, b.rnd.z));
	float pa = dot(a.to, (a.rnd.xy - 0.5) * vec2(1.1, 0.3)), pb = dot(b.to, b.rnd.xy - 0.5), pd = dot(d.to, d.rnd.xy - 0.5);
	float body = 0.40 + 0.26 * a.rnd.z + 0.16 * (b.rnd.z - 0.5) + 0.62 * pa + 0.46 * pb + 0.16 * pd;
	float bevel = min(1.0, 0.55 + a.edge * 2.2) * (0.90 + 0.10 * smoothstep(0.0, 0.2, b.edge));
	float crack = 1.0 - smoothstep(0.0, 0.022, abs(rk_f(w, ivec2(9, 3), 4, 17)));
	crack *= smoothstep(0.0, 0.3, rk_n(uv, ivec2(5), 18));
	float grit = rk_f(uv, ivec2(48), 4, 19), brush = nr_brush(uv, ivec2(34, 9), 21);
	h = body * bevel * mix(0.42, 1.0, cleft) * mix(0.84, 1.0, split) - 0.07 * crack + 0.03 * grit + 0.02 * brush;

	vec3 col = nr_ramp(0.42 * a.rnd.x + 0.38 * b.rnd.x + 0.2 * d.rnd.z, rk_rgb(0x766554), rk_rgb(0x8B7762), rk_rgb(0x9E8970), rk_rgb(0xB29C80));
	col = mix(col, rk_rgb(0x85747A), 0.6 * step(0.72, b.rnd.y));                      // a cooler block here and there
	col *= 1.0 + 0.55 * pa + 0.60 * pb + 0.40 * pd + 0.16 * brush + 0.09 * grit;
	col = mix(col, rk_rgb(0xAE7446), 0.40 * smoothstep(0.10, 0.5, rk_f(uv, ivec2(6, 3), 4, 23)));   // rust of the sea wind
	float hollow = smoothstep(0.34, 0.17, h);
	col = mix(col, rk_rgb(0x4B4988), 0.75 * hollow);
	col = mix(col, rk_rgb(0x55498A), 0.40 * (1.0 - split) * cleft);
	col = mix(col, rk_rgb(0x443658), 0.7 * crack);
	float ridge = (1.0 - smoothstep(0.02, 0.06, abs(b.edge - 0.09))) * split * cleft;
	col = mix(col, rk_rgb(0xD8BE98), 0.16 * ridge * smoothstep(-0.2, 0.4, brush));
	float lich = smoothstep(0.34, 0.46, rk_f(uv, ivec2(9), 4, 27)) * (1.0 - hollow);
	col = mix(col, rk_rgb(0x8E9446) * (1.0 + 0.3 * grit), lich * 0.75);
	c = col;
	r = 0.80 + 0.10 * grit - 0.25 * hollow;
}
"""


# 6. Slipway slabs: long blue-grey slates of the harbour, chipped, ochre sand and grass in the joints
_SLIP = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	const float ROWS = 6.0;
	vec2 w = rk_warp(uv, ivec2(5), 4, 0.011, 3) + 0.004 * vec2(rk_f(uv, ivec2(40), 2, 4), rk_f(uv, ivec2(40), 2, 6));
	// courses of uneven depth, slabs of uneven length
	float y = w.y * ROWS, k = floor(y);
	float lo = k + 0.62 * (rk_h3(ivec2(int(mod(k, ROWS)), 0), 21).x - 0.5);
	if (y < lo) k -= 1.0;
	float hi = k + 1.0 + 0.62 * (rk_h3(ivec2(int(mod(k + 1.0, ROWS)), 0), 21).x - 0.5);
	if (y >= hi) k += 1.0;
	lo = k + 0.62 * (rk_h3(ivec2(int(mod(k, ROWS)), 0), 21).x - 0.5);
	hi = k + 1.0 + 0.62 * (rk_h3(ivec2(int(mod(k + 1.0, ROWS)), 0), 21).x - 0.5);
	int row = int(mod(k, ROWS));
	float N = 2.0 + floor(rk_h3(ivec2(row, 1), 23).x * 2.0);
	float skew = (rk_h3(ivec2(row, 2), 23).y - 0.5) * 0.16 * (y - lo);
	float x = (w.x + rk_h3(ivec2(row, 3), 23).z) * N + skew, j = floor(x);
	float jl = j + 0.55 * (rk_h3(ivec2(int(mod(j, N)), row), 25).x - 0.5);
	if (x < jl) j -= 1.0;
	float jr = j + 1.0 + 0.55 * (rk_h3(ivec2(int(mod(j + 1.0, N)), row), 25).x - 0.5);
	if (x >= jr) j += 1.0;
	jl = j + 0.55 * (rk_h3(ivec2(int(mod(j, N)), row), 25).x - 0.5);
	jr = j + 1.0 + 0.55 * (rk_h3(ivec2(int(mod(j + 1.0, N)), row), 25).x - 0.5);
	vec3 id = rk_h3(ivec2(int(mod(j, N)), row), 27);
	vec2 e = vec2(min(x - jl, jr - x) / N, min(y - lo, hi - y) / ROWS);      // distance to the sides, in tiles
	float rad = 0.022;
	vec2 q = max(rad - e, 0.0);
	float edge = rad - length(q);                                              // rounded corners
	if (min(e.x, e.y) > rad) edge = min(e.x, e.y);
	float chip = rk_f(uv, ivec2(22), 3, 31);
	edge -= 0.007 + 0.008 * smoothstep(0.0, 0.6, chip);
	vec2 ctr = vec2((x - 0.5 * (jl + jr)) / N, (y - 0.5 * (lo + hi)) / ROWS);
	// a break right across some slabs
	float br = dot(ctr, nr_rot(vec2(1.0, 0.0), id.x * 3.0 + 0.4)) + 0.05 * (id.y - 0.5) + 0.018 * rk_f(uv, ivec2(12), 3, 33);
	float broken = step(0.42, id.z) * (1.0 - smoothstep(0.0015, 0.006, abs(br)));
	float side = br > 0.0 ? 1.0 : -1.0;
	float cleave = rk_f(rk_warp(uv, ivec2(7), 2, 0.02, 34), ivec2(5, 8), 4, 35 + int(id.x * 5.0));
	float fs = cleave * 3.0 + 0.5 * id.y, flake = (floor(fs) + smoothstep(0.55, 1.0, fract(fs))) / 3.0;                                   // slate splits in thin leaves
	float grit = rk_f(uv, ivec2(60), 3, 37), low = rk_f(uv, ivec2(3), 3, 39), brush = nr_brush(uv, ivec2(9, 30), 41);
	float slab = 0.56 + 0.17 * (id.x - 0.5) + dot(ctr, id.yz - 0.5) * 1.1 + 0.07 * flake + 0.03 * grit + 0.03 * brush
	           + step(0.42, id.z) * side * 0.02 - 0.16 * broken;
	slab -= 0.20 * (1.0 - smoothstep(0.0, 0.016, edge));
	float sand = 0.37 + 0.30 * max(low, -0.2) + 0.03 * rk_f(uv, ivec2(20), 3, 43) + 0.02 * grit;
	float on = smoothstep(-0.001, 0.003, edge) * smoothstep(-0.02, 0.02, slab - sand);

	vec3 sc = nr_ramp(id.y * 0.8 + 0.35 * cleave + 0.1, rk_rgb(0x55615F), rk_rgb(0x667674), rk_rgb(0x7A8882), rk_rgb(0x929888));
	sc *= 1.0 + 0.16 * brush + 0.08 * grit + 0.20 * (flake - cleave);
	sc = mix(sc, rk_rgb(0xBE9468), 0.7 * smoothstep(0.02, 0.45, rk_f(uv, ivec2(7), 4, 45) + 0.25 * brush));
	sc = mix(sc, rk_rgb(0xB4C0BC), 0.5 * (1.0 - smoothstep(0.0, 0.006, abs(edge - 0.012))) * smoothstep(-0.2, 0.3, chip));
	sc = mix(sc, rk_rgb(0x34384C), max(broken * 0.85, 0.5 * (1.0 - smoothstep(0.0, 0.008, edge))));
	vec3 gc = nr_ramp(0.5 + 0.8 * rk_f(uv, ivec2(9), 3, 47), rk_rgb(0x946B42), rk_rgb(0xAE8350), rk_rgb(0xC0965E), rk_rgb(0xD0AA72));
	gc *= 1.0 + 0.12 * grit;
	h = mix(sand, slab, on); c = mix(gc, sc, on); r = mix(0.90, 0.52 + 0.2 * cleave + 0.1 * grit, on);

	// grass in some joints
	vec3 kk; float t;
	float g = nr_blades(uv, 30, 1.6, 0.10, 6.0 * rk_n(uv, ivec2(6), 51), 3.0, 53, kk, t);
	float where = smoothstep(0.10, 0.22, rk_f(uv, ivec2(5), 3, 55)) * (1.0 - smoothstep(0.004, 0.022, edge));
	float gm = step(0.02, g) * step(0.35, where * (0.6 + g));
	c = mix(c, mix(rk_rgb(0x5E7230), rk_rgb(0xA8AC4C), t * 0.7 + 0.3 * kk.x) * (0.7 + 0.4 * g), gm);
	h = mix(h, max(h, 0.46 + 0.20 * g), gm);
	r = mix(r, 0.85, gm);
}
"""


def _recipe(code, strength):
    def recipe(g):
        _custom(g, _MORE[len(_LIB):] + code, strength)
    return recipe


MATERIALS = {
    "narrows_tide_pebbles": Material(
        _recipe(_PEBBLES, 1.2), 2.4, 0.13, "narrows", ("narrows",),
        "Battigia: sabbia ocra con ciottoli blu e verde mare, conchiglie e stelle marine", 0.45),
    "narrows_clifftop_turf": Material(
        _recipe(_TURF, 0.9), 3.6, 0.16, "narrows", ("narrows",),
        "Prato di scogliera pettinato dal vento, con lastre viola e piante a foglia larga", 0.35),
    "narrows_kelp_shelf": Material(
        _recipe(_KELP, 1.1), 3.2, 0.12, "narrows", ("narrows",),
        "Scoglio di bassa marea indaco con alghe, pozze turchesi e balani bianchi", 0.45),
    "narrows_salt_crust": Material(
        _recipe(_SALT, 0.8), 3.6, 0.09, "narrows", ("narrows",),
        "Crosta di sale a placche color crema che affonda nella salamoia verde acqua", 0.4),
    "narrows_gorge_cliff": Material(
        _recipe(_GORGE, 1.5), 4.0, 0.28, "narrows", ("narrows",),
        "Parete della gola: pilastri bruni a blocchi scheggiati, indaco nelle fenditure", 0.5),
    "narrows_slipway_slabs": Material(
        _recipe(_SLIP, 1.2), 3.0, 0.09, "narrows", ("narrows",),
        "Lastre d'ardesia dello scalo, con sabbia ocra ed erba nelle fughe", 0.5),
}
