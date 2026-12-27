"""Stillmere (the marsh) as on its approved ground and rock board.

Four grounds (marsh turf with bare peat, cracked mud, dark river pebbles, duckweed on black water)
and two rock faces (cut peat bank, grey erratic boulder with moss). Each material is one Material
Maker shader node, built on the periodic noise and Voronoi of family_rock.py. Colours are sRGB.
"""
from common import Material
from family_rock import _LIB, _custom

_MARSH = _LIB + """
// Pebble cells: Voronoi with weighted seeds (stones of different size) and rounded corners.
rk_cell sm_peb(vec2 uv, ivec2 n, float jitter, float pw, float k, int s) {
	vec2 p = uv * vec2(n);
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	float best = 1e9; vec2 br = vec2(0.0); ivec2 bg = ivec2(0); float bw = 0.0;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 g = ivec2(x, y);
		vec3 a = rk_h3(rk_wrap(i + g, n), s);
		vec2 r = vec2(g) + 0.5 + (a.xy - 0.5) * jitter - f;
		float d = dot(r, r) - pw * a.z;
		if (d < best) { best = d; br = r; bg = g; bw = pw * a.z; }
	}
	float sum = 0.0;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		if (x == 0 && y == 0) continue;
		ivec2 g = bg + ivec2(x, y);
		vec3 a = rk_h3(rk_wrap(i + g, n), s);
		vec2 r = vec2(g) + 0.5 + (a.xy - 0.5) * jitter - f;
		vec2 d = r - br;
		float l = max(length(d), 1e-3);
		float e = (dot(r, r) - pw * a.z - dot(br, br) + bw) / (2.0 * l);
		sum += exp(-e / k);
	}
	sum += exp(-(0.60 + 0.5 * bw - length(br)) / k);   // no stone reaches far from its heart: round ends
	return rk_cell(-k * log(max(sum, 1e-30)), length(br), rk_h3(rk_wrap(i + bg, n), s + 7), -br);
}
"""

# Material Maker keeps one definition per function name, so no prototypes: each material first defines
# sm_grow (where tufts stand) or sm_leafy (where trefoils stand), then adds these.
_TUFTS = """
// Fans of curved blades leaning towards the top of the tile, as grass laid by wind and rain.
// len and width are in cells; grow(base) says where a tuft may stand.
void sm_tufts(vec2 uv, int n, int s, int blades, float len, float width, float spread, float lean,
		float base, float amp, float dens, vec3 c0, vec3 c1, vec3 c2, vec3 c3,
		inout float h, inout vec3 c, inout float r) {
	vec2 p = uv * float(n);
	ivec2 i = ivec2(floor(p));
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 g = i + ivec2(x, y);
		ivec2 w = rk_wrap(g, ivec2(n));
		vec3 a = rk_h3(w, s), b = rk_h3(w, s + 1);
		vec2 seat = vec2(g) + 0.2 + 0.6 * a.xy;
		vec2 d = p - seat;
		float size = len * (0.62 + 0.38 * a.z);
		if (dot(d, d) > size * size * 1.25) continue;
		if (b.x > dens * sm_grow(fract(seat / float(n)))) continue;
		float dir = (b.y - 0.5) * 2.0 * lean;
		for (int j = 0; j < blades; j++) {
			vec3 q = rk_h3(w * 16 + ivec2(j, j * 3), s + 2);
			vec3 q2 = rk_h3(w * 16 + ivec2(j, j * 3), s + 3);
			float t = (float(j) + 0.5 + 0.8 * (q.x - 0.5)) / float(blades) - 0.5;
			float ang = dir + t * spread;
			vec2 ax = vec2(sin(ang), -cos(ang));
			vec2 o = d - vec2(t * 0.28, (q.z - 0.5) * 0.10);
			float l = size * (0.55 + 0.45 * q.y) * (1.0 - 0.7 * abs(t) * abs(t));
			float u = dot(o, ax) / l;
			if (u <= 0.0 || u >= 1.0) continue;
			float v = dot(o, vec2(-ax.y, ax.x)) - (t * 0.75 + (q2.x - 0.5) * 0.70 + dir * 0.25) * u * u * l;
			float wd = width * (0.7 + 0.6 * q2.y) * pow(1.0 - u, 0.75) * (0.45 + 0.55 * smoothstep(0.0, 0.3, u));
			float e = 1.0 - abs(v) / wd;
			if (e <= 0.0) continue;
			float bh = base + amp * (0.15 + 0.55 * sin(min(u * 1.25 + 0.15, 1.45)) + 0.30 * q.z - 0.18 * u * u)
				+ 0.10 * amp * sqrt(e) + 0.05 * (b.z - 0.5);
			if (bh <= h) continue;
			h = bh;
			vec3 tip = b.z > 0.80 ? mix(c2, c3, 0.4 + 0.6 * q2.z) : mix(c1, c2, q2.z);
			c = mix(c0, tip, smoothstep(-0.15, 0.55, u)) * (0.88 + 0.22 * q.z);
			c *= 0.93 + 0.10 * smoothstep(-0.6, 0.6, v / wd);
			r = 0.86;
		}
	}
}
"""

_TREFOIL = """
// Little plants of three round leaflets; size in cells.
void sm_trefoil(vec2 uv, int n, int s, float size, float base, float amp, float dens, float where_on, float notch,
		vec3 c0, vec3 c1, vec3 c2, vec3 c3, float rr, inout float h, inout vec3 c, inout float r) {
	vec2 p = uv * float(n);
	ivec2 i = ivec2(floor(p));
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 g = i + ivec2(x, y);
		ivec2 w = rk_wrap(g, ivec2(n));
		vec3 a = rk_h3(w, s), b = rk_h3(w, s + 1);
		vec2 seat = vec2(g) + 0.5 + 0.85 * (a.xy - 0.5);
		vec2 d = p - seat;
		float sz = size * (0.55 + 0.45 * a.z);
		if (dot(d, d) > sz * sz * 1.6) continue;
		if (b.x > dens * mix(1.0, sm_leafy(fract(seat / float(n))), where_on)) continue;
		int leaves = b.z < 0.16 ? 1 : (b.z < 0.34 ? 2 : 3);
		for (int j = 0; j < leaves; j++) {
			vec3 q = rk_h3(w * 8 + ivec2(j, 0), s + 2);
			float ang = b.y * 6.2832 + float(j) * 2.0944 + (q.x - 0.5) * 0.7;
			vec2 ax = vec2(cos(ang), sin(ang));
			float rad = sz * (0.40 + 0.18 * q.y);
			vec2 o = d - ax * rad * 1.02;
			float u = dot(o, ax) / rad, v = dot(o, vec2(-ax.y, ax.x)) / rad;
			v *= 1.0 + 0.18 * (q.z - 0.3);
			float e = 1.0 - length(vec2(u, v)) - notch * 0.35 * smoothstep(0.35, 0.0, abs(v)) * smoothstep(0.3, 1.0, u);
			if (e <= 0.0) continue;
			float bh = base + amp * (0.35 * b.x / max(dens, 0.01) + 0.25 * q.z + 0.14 * smoothstep(0.0, 0.16, e) + 0.30 * u * (q.x - 0.4) + 0.16 * v * (q.z - 0.5));
			if (bh <= h) continue;
			h = bh;
			float t = q.y * 0.6 + a.x * 0.4;
			c = t < 0.5 ? mix(c0, c1, t * 2.0) : mix(c1, c2, t * 2.0 - 1.0);
			if (fract(q.z * 7.7 + b.y) > 0.95) c = mix(c, c3, 0.6);
			c *= 0.80 + 0.18 * smoothstep(0.0, 0.10, e) + 0.12 * u + 0.10 * v * (q.x - 0.5);
			c = mix(c, c * 1.18, smoothstep(0.10, 0.0, abs(v)) * smoothstep(-0.9, 0.0, u) * 0.6);
			r = rr;
		}
	}
}
"""

# Marsh turf: laid grass in fans, clover carpets, bare fibrous peat showing through.
_TURF = _MARSH + """
float sm_bare(vec2 uv) {
	return rk_f(rk_warp(uv, ivec2(6), 3, 0.05, 901), ivec2(4, 6), 4, 907) + 0.22 * rk_n(uv, ivec2(17, 27), 930) - 0.27;
}
float sm_grow(vec2 uv) { return 1.0 - 0.97 * smoothstep(-0.05, 0.03, sm_bare(uv)); }
float sm_leafy(vec2 uv) {
	float b = sm_bare(uv);
	return smoothstep(0.10, 0.30, rk_f(uv, ivec2(6), 3, 940) + 0.30 * smoothstep(-0.25, -0.02, b)) * (1.0 - smoothstep(0.02, 0.07, b));
}
""" + _TUFTS + _TREFOIL + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(140), 3, 1);
	float low = rk_f(uv, ivec2(4), 3, 3);
	float bare = sm_bare(uv + 0.004 * vec2(grain, 0.0));
	// peat: low mounds of matted fibres, torn into shreds that lie across the tile
	vec2 q = rk_warp(uv, ivec2(7), 4, 0.022, 5);
	float mound = rk_f(q, ivec2(7, 12), 3, 6);
	float fib = rk_f(q, ivec2(18, 84), 4, 7);
	float ridge = 1.0 - abs(rk_f(q, ivec2(8, 34), 4, 8));
	h = 0.17 + 0.08 * low + 0.12 * mound + 0.06 * fib + 0.20 * (ridge - 0.75) + 0.012 * grain;
	c = mix(rk_rgb(0x36261A), rk_rgb(0x745640), clamp(0.40 + 1.0 * fib + 0.6 * mound + 0.9 * (ridge - 0.78), 0.0, 1.0));
	c = mix(c, rk_rgb(0x8C6D55), 0.40 * smoothstep(0.15, 0.55, fib + 0.5 * mound));
	r = 0.88 + 0.08 * grain;
	// thatch of old grass under the living one
	float turf = 1.0 - smoothstep(-0.05, 0.02, bare);
	float mat_ = rk_f(rk_warp(uv, ivec2(7), 3, 0.03, 9), ivec2(70, 34), 3, 10);
	float warm = rk_f(uv, ivec2(3, 4), 4, 11);
	vec3 lawn = mix(rk_rgb(0x55561F), rk_rgb(0x85803A), clamp(0.5 + 0.9 * mat_, 0.0, 1.0));
	c = mix(c, lawn, turf);
	h = mix(h, 0.27 + 0.10 * low + 0.05 * mat_, turf);
	vec3 g0 = rk_rgb(0x54561F), g1 = rk_rgb(0x767630), g2 = rk_rgb(0x9A9448), g3 = rk_rgb(0xAC8C48);
	float lift = 0.05 * low;
	sm_tufts(uv, 36, 100, 7, 1.12, 0.085, 1.5, 0.9, 0.25 + lift, 0.13, 1.0, g0, g1 * 0.96, g2 * 0.92, g3, h, c, r);
	sm_tufts(uv, 21, 110, 10, 1.12, 0.050, 1.6, 0.8, 0.29 + lift, 0.20, 0.95, g0, g1, g2, g3, h, c, r);
	sm_trefoil(uv, 42, 130, 0.92, 0.42 + lift, 0.14, 0.95, 1.0, 0.8, rk_rgb(0x46602A), rk_rgb(0x5E7630), rk_rgb(0x788A3C), rk_rgb(0xA89048), 0.7, h, c, r);
	sm_tufts(uv, 13, 115, 15, 1.12, 0.036, 1.7, 0.6, 0.33 + lift, 0.30, 0.75, g0, g1, g2 * 1.04, g3, h, c, r);
	sm_tufts(uv, 8, 120, 24, 1.10, 0.024, 1.9, 0.4, 0.36 + lift, 0.42, 0.50, g0 * 0.95, g1 * 1.05, g2 * 1.02, g3, h, c, r);
	// broad warm and green drifts, so the ground is not one tone from afar
	float veg = smoothstep(0.0, 0.05, c.g - c.r + 0.06);
	c = mix(c, c * vec3(1.12, 1.02, 0.92), veg * smoothstep(0.0, 0.45, warm));
	c = mix(c, c * vec3(0.88, 0.98, 0.95), veg * smoothstep(0.0, 0.45, -warm));
	c *= 1.09 + 0.05 * grain;
}
"""

# Cracked mud: broad smeared plates, deep violet cracks that fork into hairlines, small puddles.
_MUD = _MARSH + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(150), 3, 1);
	vec2 q = rk_warp(rk_warp(uv, ivec2(4), 3, 0.045, 3), ivec2(18), 3, 0.007, 4);
	rk_cell a = rk_vor(q, ivec2(4, 5), 1.0, 41);
	rk_cell b = rk_vor(rk_warp(q, ivec2(8), 2, 0.012, 15), ivec2(9, 8), 1.0, 16);
	float ea = a.edge / 4.5, eb = b.edge / 8.5;
	// cracks swell and pinch along their way
	float wa = 0.0030 + 0.017 * smoothstep(-0.25, 0.55, rk_f(uv, ivec2(5), 3, 17));
	float on = smoothstep(0.02, 0.22, rk_f(uv, ivec2(5), 3, 18) + 0.45 * (a.rnd.x - 0.5));
	float wb = 0.0048 * on * (0.25 + 0.6 * smoothstep(0.07, 0.0, ea));
	// smears left by drying water and by fingers of wind
	vec2 sw = rk_warp(uv, ivec2(4), 3, 0.09, 20);
	float ang = 0.6 * (a.rnd.y - 0.5);
	float smear = rk_f(sw + ang * 0.02, ivec2(9, 26), 4, 21);
	float gouge = 1.0 - smoothstep(0.0, 0.10, abs(rk_f(sw, ivec2(8, 13), 3, 22)));
	gouge *= smoothstep(0.05, 0.35, rk_f(uv, ivec2(7), 2, 23));
	float lump = rk_f(uv, ivec2(8), 4, 24);
	float plate = 0.66 + 0.12 * (a.rnd.x - 0.5) + dot(a.to, a.rnd.yz - 0.5) * 0.14 + 0.07 * lump + 0.05 * smear
		+ 0.02 * smoothstep(0.075, 0.02, ea) - 0.012 * gouge + 0.008 * grain;
	float lipa = sqrt(clamp((ea - wa) / 0.016, 0.0, 1.0)), lipb = sqrt(clamp((eb - wb) / 0.006, 0.0, 1.0));
	float bedh = 0.10 + 0.07 * lump + 0.02 * grain;
	h = mix(bedh, plate, ea > wa ? 0.45 + 0.55 * lipa : 0.45 * smoothstep(wa * 0.35, wa, ea));
	h -= on * 0.16 * (1.0 - lipb) * smoothstep(0.0, 0.01, ea - wa);
	c = mix(rk_rgb(0x5C4B37), rk_rgb(0x846B48), clamp(0.52 + 1.3 * smear + 0.45 * lump + 0.55 * (a.rnd.z - 0.5), 0.0, 1.0));
	c = mix(c, rk_rgb(0xA8855A), 0.55 * smoothstep(0.08, 0.5, smear + 0.3 * lump));
	c = mix(c, rk_rgb(0x5B4232), 0.15 * gouge);
	c = mix(c, rk_rgb(0x7A6A6A), 0.30 * smoothstep(0.15, 0.5, rk_f(uv, ivec2(5), 4, 25)));
	c *= 1.0 + 0.06 * grain;
	c = mix(c, rk_rgb(0xB08E68), 0.30 * smoothstep(wa + 0.002, wa + 0.007, ea) * smoothstep(wa + 0.020, wa + 0.008, ea));
	c = mix(c, rk_rgb(0x46302A), 0.80 * on * (1.0 - smoothstep(wb, wb + 0.003, eb)));
	vec3 deep = mix(rk_rgb(0x2C1F22), rk_rgb(0x4B4058), smoothstep(0.0, 0.5, rk_f(uv, ivec2(9), 3, 26)));
	c = mix(deep, c, smoothstep(wa * 0.55, wa + 0.004, ea));
	r = 0.80 + 0.12 * grain + 0.08 * smear;
	// a puddle here and there, lying where the cracks widen
	rk_cell w = rk_vor(rk_warp(uv, ivec2(6), 4, 0.055, 61), ivec2(3), 0.9, 63);
	float dip = 0.60 - w.f1 * (0.50 + 0.4 * w.rnd.y) - step(0.23, w.rnd.x) + 0.05 * lump;
	float pool = smoothstep(0.415, 0.435, dip);
	float shore = smoothstep(0.24, 0.42, dip);
	h = mix(h, min(h, 0.34), shore * 0.85);
	c = mix(c, c * rk_rgb(0xA08C80), shore * 0.8);
	r = mix(r, 0.42, shore);
	// stones and crumbs: round the pools, in the cracks, a few on the plates
	for (int k = 0; k < 2; k++) {
		rk_cell p = sm_peb(rk_warp(uv, ivec2(18), 2, 0.006, 70 + k), ivec2(k == 0 ? 19 : 38), 0.9, 0.35, 0.05, 72 + k);
		float want = 0.03 + 0.92 * smoothstep(0.33, 0.39, dip) * (1.0 - smoothstep(0.44, 0.48, dip)) + (k == 0 ? 0.0 : 0.30 * smoothstep(0.02, 0.0, ea));
		float e = p.edge - 0.09 - 0.16 * p.rnd.z;
		if (p.rnd.x > want || e <= 0.0) continue;
		float ph = (k == 0 ? 0.28 : 0.24) + (ea > wa && shore < 0.3 ? 0.38 : 0.06) + (k == 0 ? 0.22 : 0.12) * sqrt(1.0 - pow(1.0 - min(e / 0.26, 1.0), 2.0)) * (0.6 + 0.4 * p.rnd.y);
		if (ph <= h) continue;
		h = ph; pool = 0.0;
		c = rk_pick(p.rnd.y, rk_rgb(0x6E523C), rk_rgb(0x8A6A4C), rk_rgb(0x5D5452), rk_rgb(0x7B4F3C), rk_rgb(0x6A5C50));
		c *= 0.62 + 0.42 * smoothstep(0.0, 0.16, e) + 0.16 * lump;
		r = 0.7;
	}
	vec3 water = mix(rk_rgb(0x50555A), rk_rgb(0x9A8D7C), smoothstep(0.0, 0.45, rk_f(rk_warp(uv, ivec2(6), 3, 0.03, 27), ivec2(7, 22), 3, 28)));
	c *= vec3(1.04, 1.08, 0.98);
	h = mix(h, 0.30, pool);
	c = mix(c, water, pool);
	r = mix(r, 0.06, pool);
}
"""

# Dark river pebbles: slate and rust, large stones with smaller ones wedged between.
_PEBBLES = _MARSH + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(150), 3, 1);
	h = 0.05 + 0.03 * grain;
	c = rk_rgb(0x2A211E);
	r = 0.8;
	for (int k = 0; k < 4; k++) {
		int n = k == 0 ? 6 : (k == 1 ? 9 : (k == 2 ? 15 : 27));
		vec2 q = rk_warp(uv, ivec2(k < 2 ? 9 : 20), 2, k < 2 ? 0.010 : 0.005, 10 + k);
		rk_cell p = sm_peb(q, ivec2(n, k == 1 ? n + 1 : n), 0.95, 0.42, k == 3 ? 0.09 : 0.11, 21 + k * 9);
		float keep = k == 0 ? 0.42 : (k == 1 ? 0.80 : 0.94);
		float e = p.edge - (k == 0 ? 0.03 : 0.005);
		if (p.rnd.x > keep || e <= 0.0) continue;
		float t = min(e / (k == 0 ? 0.30 : 0.34), 1.0);
		float dome = sqrt(1.0 - pow(1.0 - t, 2.4));
		float id = fract(p.rnd.x * 11.3 + p.rnd.y);
		float top = k == 0 ? 0.62 : (k == 1 ? 0.52 : (k == 2 ? 0.36 : 0.22));
		float strokes = rk_f(rk_warp(uv + p.rnd.xy, ivec2(5), 2, 0.05, 40), p.rnd.z > 0.5 ? ivec2(17, 10) : ivec2(10, 17), 4, 41 + k);
		float ph = top * (0.42 + 0.58 * dome) + 0.10 * (p.rnd.z - 0.5) + dot(p.to, p.rnd.yz - 0.5) * 0.20 * dome
			+ 0.030 * strokes * dome + 0.006 * grain + (k == 0 ? 0.10 : 0.06) * dome;
		if (ph <= h) continue;
		h = ph;
		vec3 a = rk_pick(id, rk_rgb(0x465050), rk_rgb(0x3D4444), rk_rgb(0x535850), rk_rgb(0x51493C), rk_rgb(0x3E4A4C));
		if (fract(id * 17.0) > 0.93) a = rk_rgb(0x74705F);
		// rust soaks one side of the stone
		float side = dot(normalize(p.to + 1e-4), normalize(p.rnd.yz - 0.5 + 1e-4)) * p.f1;
		float rust = smoothstep(0.05, 0.50, side + 0.55 * strokes + 0.9 * (fract(id * 5.3) - 0.60) + 0.08);
		c = mix(a, mix(rk_rgb(0x57412F), rk_rgb(0x775C40), clamp(0.5 + strokes, 0.0, 1.0)), rust * 0.80);
		float brush = rk_f(rk_warp(uv + p.rnd.yz, ivec2(8), 3, 0.03, 45), ivec2(26, 44), 3, 46);
		c *= 1.0 + 0.34 * strokes + 0.34 * brush + 0.08 * grain;
		h += 0.012 * brush * dome;
		c = mix(c, rk_rgb(0x82867E), 0.28 * smoothstep(0.20, 0.55, strokes) * (1.0 - rust));
		// dark rim with a cold violet glint on the shaded side
		float down = smoothstep(0.0, 0.5, dot(normalize(p.to + 1e-4), vec2(-0.5, 0.86)));
		c = mix(c, rk_rgb(0x4A4470), 0.55 * down * smoothstep(0.35, 0.10, t));
		c *= mix(0.42, 1.0, smoothstep(0.0, 0.26, t));
		c *= k == 3 ? 0.76 : (k == 2 ? 0.90 : 1.02);
		r = 0.50 + 0.18 * strokes + 0.10 * p.rnd.y + 0.12 * rust;
	}
}
"""

# Duckweed: drifts of three-leaved rafts on still black water, peat showing through the shallows.
_DUCKWEED = _MARSH + """
float sm_leafy(vec2 uv) {
	float d = rk_f(rk_warp(uv, ivec2(3), 3, 0.05, 50), ivec2(4, 3), 4, 57) + 0.42 * rk_f(uv, ivec2(13), 3, 52);
	return smoothstep(-0.10, 0.13, d);
}
""" + _TREFOIL + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = rk_warp(uv, ivec2(3), 4, 0.10, 3);
	float slow = rk_f(q, ivec2(4, 7), 4, 5);
	float sheen = 1.0 - abs(rk_f(q, ivec2(4, 9), 3, 6));
	h = 0.22 + 0.025 * slow;
	c = mix(rk_rgb(0x22272B), rk_rgb(0x333B40), clamp(0.5 + slow, 0.0, 1.0));
	float shoal = smoothstep(0.12, 0.50, rk_f(uv, ivec2(3, 4), 4, 8));
	float fib = rk_f(q, ivec2(8, 40), 3, 9);
	c = mix(c, mix(rk_rgb(0x33281F), rk_rgb(0x56402F), clamp(0.5 + fib, 0.0, 1.0)), 0.80 * shoal);
	c = mix(c, rk_rgb(0x66727F), 0.42 * smoothstep(0.93, 1.0, sheen) * smoothstep(0.0, 0.3, rk_f(uv, ivec2(6), 3, 10)));
	r = 0.07;
	// faint rings where a drop or a fish touched the water
	rk_cell g = rk_vor(uv, ivec2(4), 0.9, 12);
	float rad = g.f1 * 9.0, amp = step(g.rnd.x, 0.40) * smoothstep(2.4, 1.0, rad);
	float ring = amp * smoothstep(0.80, 1.0, sin(rad * 9.5));
	c = mix(c, rk_rgb(0x8590A0), 0.40 * ring);
	h += 0.03 * ring;
	// shade of the rafts on the water
	float cover = sm_leafy(uv);
	c *= 1.0 - 0.30 * cover;
	vec3 l0 = rk_rgb(0x5B6A2B), l1 = rk_rgb(0x808C3A), l2 = rk_rgb(0x9CA64A), l3 = rk_rgb(0xB58A50);
	sm_trefoil(uv, 52, 200, 0.78, 0.30, 0.22, 0.62, 1.0, 0.0, l0 * 0.80, l1 * 0.82, l2 * 0.85, l3, 0.50, h, c, r);
	sm_trefoil(uv, 38, 210, 0.95, 0.44, 0.30, 0.60, 1.0, 0.5, l0, l1, l2, l3, 0.46, h, c, r);
	sm_trefoil(uv, 29, 220, 0.95, 0.60, 0.34, 0.42, 1.0, 0.6, l0 * 1.05, l1 * 1.05, l2 * 1.05, l3, 0.46, h, c, r);
	sm_trefoil(uv, 40, 230, 0.55, 0.32, 0.18, 0.045, 0.0, 0.0, l0, l1, l2, l3, 0.5, h, c, r);
}
"""

# Peat bank: the cut face, ochre root mat over brown fibre, a black seam, brown again.
_PEAT = _MARSH + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(150), 3, 1);
	vec2 q = rk_warp(uv, ivec2(6), 4, 0.016, 3);
	float y = fract(q.y + 0.035 * rk_f(uv, ivec2(2, 2), 3, 5) + 0.010 * rk_f(uv, ivec2(18, 6), 3, 6));
	// seams: 0 ochre, 1 brown, 2 black, 3 brown
	float t0 = 0.0, t1 = 0.20, t2 = 0.50, t3 = 0.74;
	int L = y < t1 ? 0 : (y < t2 ? 1 : (y < t3 ? 2 : 3));
	float lo = L == 0 ? t0 : (L == 1 ? t1 : (L == 2 ? t2 : t3)), hi = L == 0 ? t1 : (L == 1 ? t2 : (L == 2 ? t3 : 1.0));
	float ds = min(y - lo, hi - y);
	// torn lumps drawn out along the seam; only a few of their borders open into cracks
	ivec2 n = L == 2 ? ivec2(3, 15) : (L == 0 ? ivec2(9, 17) : ivec2(7, 13));
	rk_cell b = rk_vor(rk_warp(q, ivec2(7, 12), 4, 0.035, 18), n, 1.0, 20 + L);
	float open = smoothstep(0.0, 0.30, rk_f(uv, ivec2(6, 9), 3, 19));
	float eb = b.edge;
	float block = mix(1.0, sqrt(clamp(eb / 0.24, 0.0, 1.0)), 0.35 + 0.65 * open);
	float fib = rk_f(rk_warp(uv, ivec2(8), 4, 0.030, 9), ivec2(13, 64), 4, 10);
	float torn = 1.0 - abs(rk_f(q, ivec2(8, 24), 4, 11));
	float lump = rk_f(q, ivec2(7, 11), 4, 12);
	float hole = smoothstep(0.30, 0.55, rk_f(rk_warp(uv, ivec2(9), 2, 0.02, 14), ivec2(13, 22), 3, 15)) * (L == 2 ? 0.4 : 1.0);
	float prot = L == 0 ? 0.62 : (L == 1 ? 0.52 : (L == 2 ? 0.30 : 0.46));
	h = prot * (0.70 + 0.30 * sqrt(clamp(ds / 0.018, 0.0, 1.0))) + (L == 2 ? 0.08 : 0.20) * (b.rnd.x - 0.5) * block
		+ dot(b.to, b.rnd.yz - 0.5) * 0.16 * block - 0.08 * (1.0 - block) + (L == 2 ? 0.08 : 0.18) * lump
		+ 0.09 * fib + 0.26 * (torn - 0.76) - 0.16 * hole + 0.012 * grain;
	float t = clamp(0.38 + 0.8 * fib + 0.35 * (b.rnd.y - 0.5) + 0.9 * (torn - 0.80) + 0.5 * lump - 0.6 * hole, 0.0, 1.0);
	if (L == 0) c = mix(rk_rgb(0x432B17), rk_rgb(0xA06E30), t);
	else if (L == 2) c = mix(rk_rgb(0x1D1C1C), rk_rgb(0x46443F), t);
	else c = mix(rk_rgb(0x32231A), rk_rgb(0x705239), t);
	if (L == 1) c = mix(c, rk_rgb(0x8E6230), 0.50 * smoothstep(0.05, 0.45, rk_f(q, ivec2(5, 9), 5, 16)));
	c = mix(c, rk_rgb(0x443A4C), 0.22 * smoothstep(0.15, 0.5, rk_f(uv, ivec2(5, 7), 4, 13)));
	c = mix(c, rk_rgb(0x211718), 0.60 * open * (1.0 - smoothstep(0.0, 0.09, eb)));
	c = mix(c, rk_rgb(0x1E1618), 0.65 * (1.0 - smoothstep(0.0, 0.007, ds)));
	c *= 1.0 + 0.10 * grain;
	r = L == 2 ? 0.52 + 0.2 * t : 0.86 + 0.08 * grain;
	// ends of rootlets and rushes hanging down the face from the ochre mat
	for (int k = 0; k < 3; k++) {
		float nx = k == 0 ? 17.0 : (k == 1 ? 29.0 : 43.0);
		float x = (uv.x + 0.055 * rk_f(uv, ivec2(4, 5), 3, 60 + k) + 0.008 * rk_f(uv, ivec2(16, 18), 2, 64 + k)) * nx;
		int id = int(floor(x)); id = (id % int(nx) + int(nx)) % int(nx);
		vec3 a = rk_h3(ivec2(id, k), 70);
		float head = 0.02 + 0.80 * step(0.7, a.y) * fract(a.y * 9.0) + 0.05 * a.x;
		float len = 0.12 + 0.38 * a.z, v = fract(y - head) / len;
		if (a.x > 0.50 || v > 1.0) continue;
		float wd = (k == 0 ? 0.07 : 0.10) * smoothstep(0.0, 0.08, v) * (1.0 - 0.80 * v);
		float e = 1.0 - abs(fract(x) - 0.3 - 0.4 * a.z) / wd;
		if (e <= 0.0) continue;
		float rh = h + 0.05 + 0.10 * sqrt(e) * (1.0 - 0.5 * v);
		h = rh;
		c = mix(rk_rgb(0x4A3022), a.y > 0.6 ? rk_rgb(0x8E6835) : rk_rgb(0x6A4C32), 0.25 + 0.75 * sqrt(e)) * (1.05 - 0.35 * v);
		r = 0.85;
	}
}
"""

# Grey erratic: one mass of broad blue-grey planes, warm where the sun wears it, moss and grass on it.
_ERRATIC = _MARSH + """
float sm_moss(vec2 uv) { return rk_f(rk_warp(uv, ivec2(5), 3, 0.05, 302), ivec2(7, 8), 4, 303) + 0.20 * rk_f(uv, ivec2(22), 3, 301) - 0.09; }
float sm_grow(vec2 uv) { return smoothstep(-0.01, 0.04, sm_moss(uv)); }
""" + _TUFTS + """
// Hewn faces: the lowest of many tilted, slightly hollow planes. Returns height, distance to the crease, tone.
vec3 sm_hewn(vec2 uv, ivec2 n, float slope, int s) {
	vec2 p = uv * vec2(n);
	ivec2 i = ivec2(floor(p));
	float a = 1e9, b = 1e9, tone = 0.0;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 g = i + ivec2(x, y);
		vec3 o = rk_h3(rk_wrap(g, n), s), k = rk_h3(rk_wrap(g, n), s + 1);
		vec2 d = p - vec2(g) - o.xy;
		float v = 0.35 * o.z + dot(d, k.xy - 0.5) * 2.0 * slope + 0.42 * dot(d, d);
		if (v < a) { b = a; a = v; tone = k.z; } else if (v < b) b = v;
	}
	return vec3(a, b - a, tone);
}
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(150), 3, 1);
	vec2 q = rk_warp(uv, ivec2(3), 4, 0.060, 3);
	float fold = 1.0 - abs(rk_f(rk_warp(uv, ivec2(4), 3, 0.07, 8), ivec2(5, 6), 4, 9));
	float strokes = rk_f(rk_warp(uv, ivec2(4), 3, 0.10, 10), ivec2(10, 22), 4, 11);
	vec3 big = sm_hewn(rk_warp(uv, ivec2(4), 4, 0.045, 21), ivec2(5, 5), 0.75, 22);
	vec3 chip = sm_hewn(rk_warp(uv, ivec2(8), 3, 0.024, 24), ivec2(11, 13), 0.75, 25);
	float chips = smoothstep(-0.10, 0.25, rk_f(uv, ivec2(4), 3, 27));
	h = 0.56 + 1.00 * big.x + (0.10 + 0.30 * chips) * chip.x + 0.12 * (fold - 0.72) + 0.022 * strokes + 0.005 * grain;
	// some creases have opened into cracks
	float open = smoothstep(0.02, 0.35, rk_f(uv, ivec2(4), 3, 12));
	float crack = open * (1.0 - smoothstep(0.004, 0.034, big.y));
	float hair = 0.7 * chips * smoothstep(0.05, 0.35, rk_f(uv, ivec2(6), 3, 13)) * (1.0 - smoothstep(0.004, 0.030, chip.y));
	h -= 0.14 * crack + 0.04 * hair;
	float t = clamp(0.5 + 0.7 * (big.z - 0.5) + 0.35 * chips * (chip.z - 0.5) + 0.55 * strokes + 0.3 * chips * (chip.z - 0.5), 0.0, 1.0);
	c = t < 0.5 ? mix(rk_rgb(0x647370), rk_rgb(0x8E9B8E), t * 2.0) : mix(rk_rgb(0x8E9B8E), rk_rgb(0xC0BC9A), t * 2.0 - 1.0);
	c = mix(c, rk_rgb(0xCBAF82), 0.60 * smoothstep(0.05, 0.50, rk_f(uv, ivec2(4, 3), 4, 14) + 0.25 * strokes));
	c = mix(c, rk_rgb(0x67638A), 0.22 * smoothstep(0.12, 0.45, rk_f(uv, ivec2(4, 5), 4, 15) + 0.4 * (0.5 - big.z)));
	c = mix(c, rk_rgb(0xDCCFA8), 0.50 * (1.0 - open) * smoothstep(0.07, 0.0, big.y) * smoothstep(-0.2, 0.3, strokes) + 0.22 * chips * smoothstep(0.08, 0.0, chip.y));
	c = mix(c, rk_rgb(0x36323E), 0.80 * max(crack, 0.75 * hair));
	c *= 1.0 + 0.09 * grain;
	r = 0.78 + 0.10 * grain;
	// moss pads with short grass, fringed at their rim
	float m = sm_moss(uv);
	float pad = smoothstep(0.0, 0.05, m), body = smoothstep(0.0, 0.30, m);
	float fur = rk_f(rk_warp(uv, ivec2(9), 3, 0.02, 16), ivec2(80, 50), 3, 17);
	vec3 moss = mix(rk_rgb(0x626B2C), rk_rgb(0x9A9C4A), clamp(0.45 + 0.8 * fur + 0.4 * body, 0.0, 1.0));
	c = mix(c * (1.0 - 0.35 * smoothstep(-0.05, 0.0, m)), moss, pad);
	h += pad * (0.05 + 0.12 * body + 0.03 * fur);
	r = mix(r, 0.95, pad);
	float rock_h = h;
	float th = 0.0; vec3 tc = c; float tr = r;
	vec3 g0 = rk_rgb(0x6A712F), g1 = rk_rgb(0x858A3C), g2 = rk_rgb(0xAEAA54), g3 = rk_rgb(0xC4A45C);
	sm_tufts(uv, 38, 310, 6, 1.10, 0.062, 1.9, 1.3, 0.02, 0.09, 1.0, g0, g1, g2, g3, th, tc, tr);
	sm_tufts(uv, 24, 320, 8, 1.10, 0.050, 2.1, 1.0, 0.04, 0.13, 0.55, g0, g1, g2, g3, th, tc, tr);
	if (th > 0.0) { h = rock_h + th; c = tc; r = tr; }
	c *= vec3(1.12, 1.06, 0.94);
	h = h * 0.88 + 0.02;
}
"""


def _recipe(code, strength):
    def recipe(g):
        _custom(g, code.replace(_LIB, "", 1), strength)
    return recipe


MATERIALS = {
    "stillmere_marsh_turf": Material(
        _recipe(_TURF, 0.4), 3.2, 0.14, "land_stillmere", ("stillmere",),
        "Erba di palude piegata a ciuffi, trifoglio e chiazze di torba nuda", 0.45),
    "stillmere_cracked_mud": Material(
        _recipe(_MUD, 0.75), 3.6, 0.12, "land_stillmere", ("stillmere",),
        "Fango spaccato a grandi placche, con crepe viola e piccole pozze", 0.55),
    "stillmere_dark_pebbles": Material(
        _recipe(_PEBBLES, 1.4), 2.4, 0.12, "land_stillmere", ("stillmere",),
        "Ciottoli di fiume scuri, ardesia e ruggine, incastrati fitti", 0.45),
    "stillmere_duckweed": Material(
        _recipe(_DUCKWEED, 0.35), 2.4, 0.04, "land_stillmere", ("stillmere",),
        "Lenticchia d'acqua a chiazze sull'acqua nera e ferma", 0.35),
    "stillmere_peat_bank": Material(
        _recipe(_PEAT, 1.4), 2.4, 0.18, "land_stillmere", ("stillmere",),
        "Taglio verticale della torba: strati bruni, ocra e una vena nera", 0.5),
    "stillmere_grey_erratic": Material(
        _recipe(_ERRATIC, 1.5), 3.0, 0.20, "land_stillmere", ("stillmere",),
        "Masso erratico grigio azzurro a piani larghi, con muschio ed erba", 0.45, saturation=0.75, value=0.8),
}
