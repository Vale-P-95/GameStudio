"""Hollow Plains: rocks, cut banks, slabs, rutted earth and house walls, after the approved board
concept-varieta-2026-12-24/hollow-plains-1-rocce-terreni and the walls board of the same land.

Same method as family_rock.py: each material is one custom shader node with periodic, integer
hashed patterns (deterministic). GAIN at the end of a recipe matches the mean colour of the board.
"""
from common import Material
from family_rock import _custom

# Layers with wavy borders, blocks inside a layer, rounded box profile, brush strokes.
_LAYERS = """
float hr_border(float x, int k, int n, float jit, float wav, int s) {
	int m = ((k % n) + n) % n;
	float w = 0.62 * rk_n(vec2(x, 0.0), ivec2(3, 1), s + m * 13) + 0.38 * rk_n(vec2(x, 0.0), ivec2(8, 1), s + 5 + m * 13);
	return float(k) + jit * (rk_h3(ivec2(m, 0), s).x - 0.5) + wav * w;
}
struct hr_lay { int id; float dt; float db; float thick; vec3 rnd; };
// dt: distance from the top border, db: from the lower one, in layer units (v grows downwards)
hr_lay hr_layer(float x, float y, int n, float jit, float wav, int s) {
	float yy = y * float(n);
	int k = int(floor(yy)) - 1;
	float lo = hr_border(x, k, n, jit, wav, s), hi = lo;
	for (int i = 0; i < 4; i++) {
		hi = hr_border(x, k + 1, n, jit, wav, s);
		if (yy < hi) break;
		k++; lo = hi;
	}
	int id = ((k % n) + n) % n;
	return hr_lay(id, yy - lo, hi - yy, max(hi - lo, 0.05), rk_h3(ivec2(id, 3), s + 77));
}
struct hr_blk { int id; float dl; float dr; vec3 rnd; };
hr_blk hr_block(float x, int n, int row, float jit, int s) {
	float xx = (x + rk_h3(ivec2(row, 9), s).y) * float(n);
	int k = int(floor(xx)) - 1;
	float lo = float(k) + jit * (rk_h3(ivec2((k + n * 4) % n, row), s).x - 0.5), hi = lo;
	for (int i = 0; i < 4; i++) {
		hi = float(k + 1) + jit * (rk_h3(ivec2((k + 1 + n * 4) % n, row), s).x - 0.5);
		if (xx < hi) break;
		k++; lo = hi;
	}
	int id = (k + n * 4) % n;
	return hr_blk(id, xx - lo, hi - xx, rk_h3(ivec2(id, row), s + 55));
}
// distance inside a box with corners of radius r, from the distances to its four sides
float hr_box(float l, float r, float t, float b, float rad) {
	vec2 q = max(vec2(rad) - vec2(min(l, r), min(t, b)), 0.0);
	return rad - length(q);
}
float hr_round(float d, float w) { float t = 1.0 - clamp(d / w, 0.0, 1.0); return sqrt(max(1.0 - t * t, 0.0)); }
// chiselled planes: linear noise on triangles, so the faces meet in creases and never in steps
float hr_facet(vec2 uv, ivec2 f, int s) {
	vec2 p = rk_warp(uv, f, 2, 0.30 / float(f.x), s + 9) * vec2(f);
	ivec2 i = ivec2(floor(p));
	vec2 t = fract(p);
	float a = rk_h3(rk_wrap(i, f), s).x, d = rk_h3(rk_wrap(i + ivec2(1, 1), f), s).x;
	float v = t.x > t.y ? a + t.x * (rk_h3(rk_wrap(i + ivec2(1, 0), f), s).x - a) + t.y * (d - rk_h3(rk_wrap(i + ivec2(1, 0), f), s).x)
		: a + t.y * (rk_h3(rk_wrap(i + ivec2(0, 1), f), s).x - a) + t.x * (d - rk_h3(rk_wrap(i + ivec2(0, 1), f), s).x);
	return v - 0.5;
}
// flat strokes of a loaded brush, -1..1, stretched by f
float hr_brush(vec2 uv, ivec2 f, int s) {
	vec2 q = rk_warp(uv, ivec2(4), 3, 0.010, s);
	float a = rk_n(q, f, s + 1), b = rk_n(q, f * ivec2(2, 3), s + 2);
	float v = a * 0.65 + b * 0.35;
	return mix(v, smoothstep(-0.12, 0.12, v) * 2.0 - 1.0, 0.45) * 0.7;
}
"""


def recipe(code, gain, strength=1.0):
    text = _LAYERS + code.replace("GAIN", "vec3(%.3f, %.3f, %.3f)" % gain)
    return lambda g: _custom(g, text, strength)


# Lens shaped ledges that pinch out, worn brows above, undercut and rust below.
_SANDSTONE = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = rk_warp(uv, ivec2(3, 4), 3, 0.030, 3);
	q.y += 0.035 * rk_f(uv, ivec2(2, 1), 2, 4);
	vec2 qa = q + vec2(0.0, 0.006) * rk_f(uv, ivec2(16, 9), 3, 5);
	// beds of 10-30 cm broken into blocks, each more or less proud than its neighbours
	hr_lay l = hr_layer(qa.x + 0.13, qa.y + 0.018 * rk_f(uv, ivec2(4, 3), 3, 21), 19, 0.95, 0.62, 23);
	hr_blk k = hr_block(qa.x + 0.012 * rk_f(uv, ivec2(9, 14), 3, 25), 3 + int(l.rnd.x * 3.99), l.id, 0.95, 27);
	// the ledges shift sideways at every bed, so their ends are stepped and never one clean cut
	rk_cell a = rk_vor(qa + vec2(0.16 * (l.rnd.z - 0.5) + 0.05 * (k.rnd.z - 0.5), 0.0), ivec2(2, 7), 0.95, 12);
	float ends = min(k.dl, k.dr), joint = smoothstep(-0.05, 0.2, rk_f(uv, ivec2(5, 8), 2, 29));
	// from the crown of each ledge (-) to its foot (+)
	float ya = a.to.y, yb = l.dt / l.thick - 0.5;
	float ea = a.edge, eb = l.db;
	float brow = hr_round(ea, 0.26);
	float under = smoothstep(0.05, 0.62, ya);
	float ledge = (0.40 + 0.42 * a.rnd.x) * (0.30 + 0.70 * brow) - 0.30 * under + 0.10 * a.to.x * (a.rnd.y - 0.5);
	float sub = 0.32 * (k.rnd.x - 0.45) * hr_round(ends, 0.05) + 0.15 * hr_round(l.dt, 0.30) * hr_round(l.db, 0.16) - 0.12 * yb;
	// thin beds, uneven, following the warp
	hr_lay t = hr_layer(q.x, q.y + 0.012 * rk_f(uv, ivec2(5, 6), 3, 31), 46, 0.9, 0.35, 33);
	float bed = hr_round(t.dt, 0.35 * t.thick) * hr_round(t.db, 0.25 * t.thick);
	float show = smoothstep(-0.25, 0.30, rk_f(uv, ivec2(4, 5), 3, 35));
	// slanting broken faces, as wide chisel cuts
	float facet = 0.62 * hr_facet(q, ivec2(7, 11), 41) + 0.38 * hr_facet(q, ivec2(15, 25), 43);
	float mid = rk_f(q, ivec2(8, 16), 4, 45), grain = rk_f(uv, ivec2(150, 190), 2, 47);
	// a few upright joints
	float crack = (1.0 - smoothstep(0.004, 0.030, ends)) * joint;
	h = 0.22 + ledge * 0.80 + sub + 0.050 * (bed - 0.7) * show + 0.26 * facet + 0.08 * mid + 0.010 * grain - 0.08 * crack;
	h = 0.04 + 0.92 * smoothstep(-0.15, 1.10, h);
	float s1 = hr_brush(vec2(q.x, q.y), ivec2(6, 60), 61), s2 = hr_brush(q + 0.3, ivec2(11, 34), 67);
	// light on the crowns, honey on the faces, rust in the undercuts
	float up = clamp(0.56 - 0.55 * ya - 0.24 * yb + 0.30 * (a.rnd.z - 0.5) + 0.34 * (k.rnd.y - 0.5) + 0.30 * s1 + 0.22 * s2 + 0.70 * facet, 0.0, 1.0);
	c = mix(rk_rgb(0x7C4331), rk_rgb(0xB06C42), smoothstep(0.05, 0.34, up));
	c = mix(c, rk_rgb(0xD39A58), smoothstep(0.32, 0.56, up));
	c = mix(c, rk_rgb(0xF0C680), smoothstep(0.60, 0.86, up));
	c = mix(c, rk_rgb(0x9A6A5C), 0.45 * smoothstep(0.25, 0.65, rk_f(uv, ivec2(4, 7), 3, 71)));      // mauve in shade
	c = mix(c, rk_rgb(0xC9A878), 0.40 * smoothstep(0.30, 0.60, rk_f(uv, ivec2(5, 6), 3, 73)));
	c *= 1.0 - 0.26 * show * (1.0 - bed);
	c = mix(c, rk_rgb(0x55302A), 0.80 * (1.0 - smoothstep(0.010, 0.060, ea + 0.02 * s1)) * smoothstep(-0.45, 0.1, ya));
	c = mix(c, rk_rgb(0x643A2E), 0.55 * (1.0 - smoothstep(0.03, 0.16, eb + 0.04 * s1)));
	c = mix(c, rk_rgb(0xFBDCA0), 0.42 * smoothstep(0.03, 0.08, l.dt) * (1.0 - smoothstep(0.10, 0.28, l.dt + 0.08 * s2)));
	c = mix(c, rk_rgb(0xFBE0A6), 0.65 * smoothstep(0.02, 0.07, ea) * (1.0 - smoothstep(0.08, 0.19, ea + 0.05 * s2)) * smoothstep(0.0, -0.35, ya));
	c = mix(c, rk_rgb(0x55302A), 0.7 * crack);
	c *= (1.0 + 0.07 * grain + 0.10 * mid) * GAIN;
	r = 0.86 + 0.06 * grain + 0.05 * s1;
}
"""

# Smooth cream and rust layers of a cut bank, with laminations, runnels, pebbles and dead roots.
_CUTBANK = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = uv + vec2(0.0, 0.026) * rk_f(uv, ivec2(2, 1), 2, 3) + vec2(0.0, 0.0035) * rk_f(uv, ivec2(26, 20), 3, 5) + vec2(0.0, 0.010) * rk_f(uv, ivec2(6, 5), 2, 6);
	hr_lay a = hr_layer(q.x, q.y, 11, 1.0, 0.62, 7);
	float grain = rk_f(uv, ivec2(150), 3, 9), mid = rk_f(uv, ivec2(9, 14), 4, 10);
	float s1 = hr_brush(q, ivec2(5, 70), 13), s2 = hr_brush(q + 0.4, ivec2(9, 28), 17);
	// three families: hard cream, tan, soft rust
	const int KIND[11] = int[11](0, 2, 1, 0, 1, 2, 2, 0, 1, 2, 1);
	int kind = KIND[a.id];
	float hard = kind == 0 ? 0.76 : (kind == 1 ? 0.58 : 0.36);
	hard += 0.16 * (a.rnd.x - 0.5);
	float w = 0.10 + 0.10 * a.rnd.y;
	float lip = hr_round(a.dt, w) * hr_round(a.db, w * 1.4);
	hr_lay t = hr_layer(q.x + 0.31, q.y + 0.004 * s2, 60, 0.9, 0.4, 21);
	float lam = hr_round(t.dt, 0.4 * t.thick) * smoothstep(0.0, 0.2 * t.thick, t.db);
	float show = smoothstep(-0.2, 0.3, rk_f(uv, ivec2(4, 7), 3, 23));
	// scoops worn by water, running down, and broken blocks in the hard layers
	float run = rk_f(rk_warp(uv, ivec2(5), 3, 0.02, 25), ivec2(12, 2), 3, 27);
	hr_blk b = hr_block(uv.x + 0.012 * rk_f(uv, ivec2(12), 3, 29), 4 + a.id % 3, a.id, 0.8, 31);
	float jd = min(b.dl, b.dr);
	float joint = kind == 2 ? 0.0 : (1.0 - smoothstep(0.0, 0.040, jd)) * step(kind == 0 ? 0.62 : 0.85, b.rnd.x) * smoothstep(-0.1, 0.2, rk_f(uv, ivec2(6, 9), 2, 30));
	float block = kind == 2 ? 0.0 : (b.rnd.y - 0.5) * 0.16 * hr_round(jd, 0.10);
	float facet = (0.6 * hr_facet(q, ivec2(8, 13), 33) + 0.4 * hr_facet(q, ivec2(17, 30), 35)) * (kind == 2 ? 0.6 : 1.0);
	h = 0.14 + (hard + block) * (0.42 + 0.58 * lip) + 0.13 * run + 0.22 * facet + 0.08 * mid + 0.030 * (lam - 0.7) * show + 0.010 * grain - 0.16 * joint;
	vec3 lo, hi;
	if (kind == 0) { lo = rk_rgb(0xD9A760); hi = rk_rgb(0xF8D592); }
	else if (kind == 1) { lo = rk_rgb(0xBC803F); hi = rk_rgb(0xE4AF66); }
	else { lo = rk_rgb(0x8A4E28); hi = rk_rgb(0xBF7A3E); }
	c = mix(lo, hi, clamp(0.5 + 0.55 * s1 + 0.45 * s2 + 0.8 * facet + 0.5 * (a.rnd.z - 0.5) + 0.35 * run, 0.0, 1.0));
	// thin veils of the neighbour's colour, as wet brush strokes along the beds
	c = mix(c, kind == 2 ? rk_rgb(0xDDA35C) : rk_rgb(0xA8642F), 0.55 * smoothstep(0.32, 0.62, rk_f(q, ivec2(3, 44), 3, 24)));
	c *= 1.0 - 0.17 * show * (1.0 - lam);
	c = mix(c, rk_rgb(0x74401F), 0.55 * (1.0 - smoothstep(0.02, 0.10, a.db + 0.03 * s1)));
	if (kind != 2) c = mix(c, rk_rgb(0xFFE4AA), 0.5 * smoothstep(0.03, 0.08, a.dt) * (1.0 - smoothstep(0.10, 0.22, a.dt + 0.05 * s2)));
	c = mix(c, rk_rgb(0x5E3320), 0.75 * joint);
	c = mix(c, rk_rgb(0xA5612F), 0.32 * smoothstep(0.15, 0.5, -run) * (kind == 2 ? 0.0 : 1.0));     // rust washed down
	// pebbles held in the soft layers
	rk_cell p = rk_vor(rk_warp(uv, ivec2(30), 2, 0.004, 41), ivec2(26, 34), 0.8, 43);
	float rad = 0.20 + 0.22 * p.rnd.y;
	float peb = hr_round(rad - p.f1, rad) * step(p.f1, rad) * step(p.rnd.x, (kind == 2 ? 0.26 : 0.03) * smoothstep(-0.2, 0.2, rk_f(uv, ivec2(5, 6), 2, 44)));
	if (peb > 0.0) {
		h += 0.10 * peb;
		c = mix(c, mix(rk_rgb(0xB98A58), rk_rgb(0xEBCB94), p.rnd.z) * (0.80 + 0.25 * peb), smoothstep(0.1, 0.45, peb));
	}
	c *= (1.0 + 0.08 * grain + 0.10 * mid) * GAIN;
	r = (kind == 2 ? 0.94 : 0.84) + 0.05 * grain;
}
"""

# Edges of thin flat slabs lying on each other, with dark gaps.
_SLABS = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = uv + vec2(0.0, 0.020) * rk_f(uv, ivec2(2, 1), 2, 3) + vec2(0.003, 0.0045) * rk_f(uv, ivec2(18, 22), 3, 5);
	float grain = rk_f(uv, ivec2(140), 3, 9), mid = rk_f(uv, ivec2(9, 14), 4, 10);
	hr_lay a = hr_layer(q.x, q.y, 15, 0.80, 0.42, 407);
	int nb = 1 + int(a.rnd.x * 2.99);
	hr_blk b = hr_block(q.x + 0.010 * rk_f(uv, ivec2(9, 14), 3, 11), nb, a.id, 0.7, 413);
	// metres (tile 2.4 m): each slab is a box, a little wedge shaped, with its own gap
	float my = 2.4 / 15.0, mx = 2.4 / float(nb);
	float tilt = (b.rnd.x - 0.5) * 0.10 * (b.dl - b.dr);
	float gap = 0.003 + 0.020 * b.rnd.y * smoothstep(-0.3, 0.5, rk_f(uv, ivec2(4, 9), 2, 15));
	float t = a.dt * my - gap - max(tilt, 0.0), d = a.db * my - max(-tilt, 0.0);
	float box = hr_box(b.dl * mx - 0.006, b.dr * mx - 0.006, t, d, 0.022);
	box += 0.007 * mid;
	float body = hr_round(box, 0.028);
	float prot = 0.40 + 0.52 * fract(a.rnd.y * 3.0 + b.rnd.z * 0.55);
	// chipped arrises: flat bites taken from the edge
	float facet = 0.6 * hr_facet(uv, ivec2(9, 14), 21) + 0.4 * hr_facet(uv, ivec2(19, 32), 23);
	float chip = smoothstep(0.034, 0.0, box) * smoothstep(0.05, 0.30, rk_f(uv, ivec2(13, 20), 2, 24)) * step(0.0, box);
	// one or two splitting planes inside the slab
	float split = abs(fract((a.dt / a.thick) * (1.0 + floor(b.rnd.y * 2.99)) + 0.09 * rk_f(uv, ivec2(6, 3), 3, 25)) - 0.5) * a.thick;
	float open = smoothstep(-0.05, 0.25, rk_f(uv, ivec2(7, 9), 2, 27));
	float line = step(0.33, b.rnd.y) * (1.0 - smoothstep(0.0, 0.07, 0.5 * a.thick - split)) * open;
	// upright scratches of the broken face
	float hatch = rk_n(uv + 0.004 * mid, ivec2(110, 14), 31) * smoothstep(0.0, 0.4, rk_f(uv, ivec2(6, 8), 2, 33));
	bool inside = box > 0.0;
	float step_in = (a.dt / a.thick) * 0.09;
	h = inside ? 0.10 + (prot - step_in) * (0.30 + 0.70 * body) + 0.26 * facet * body + 0.07 * mid - 0.13 * chip - 0.07 * line + 0.018 * hatch + 0.010 * grain
		: 0.06 + 0.03 * mid;
	float s1 = hr_brush(q, ivec2(7, 56), 41), s2 = hr_brush(uv.yx, ivec2(13, 26), 43);
	float v = clamp(0.52 + 0.75 * (b.rnd.z - 0.5) + 0.26 * s1 + 0.18 * s2 + 0.8 * facet - 0.35 * (a.dt / a.thick - 0.5), 0.0, 1.0);
	c = mix(rk_rgb(0x8E5430), rk_rgb(0xBE8148), smoothstep(0.05, 0.40, v));
	c = mix(c, rk_rgb(0xDCA864), smoothstep(0.42, 0.65, v));
	c = mix(c, rk_rgb(0xF2CC8C), smoothstep(0.70, 0.95, v));
	c = mix(c, rk_rgb(0xA08064), 0.45 * step(0.72, b.rnd.x));                                       // greyer slabs
	c = mix(c, rk_rgb(0xFFE3AE), 0.70 * smoothstep(0.004, 0.012, box) * (1.0 - smoothstep(0.016, 0.034, t + 0.010 * s2)));
	c = mix(c, rk_rgb(0xE9BE80), 0.45 * chip);
	c = mix(c, rk_rgb(0x633823), 0.70 * line);
	c *= 1.0 + 0.10 * hatch + 0.10 * mid + 0.08 * grain;
	c = mix(rk_rgb(0x4C2A20), c, smoothstep(-0.002, 0.009, box));
	c *= GAIN;
	r = 0.86 + 0.06 * grain - 0.04 * chip;
}
"""

# Dry ochre track: ruts run along v, each with its own width, crumbling banks, clods and pebbles.
_RUTTED = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(150), 3, 9), mid = rk_f(uv, ivec2(9), 4, 10);
	float crumble = rk_f(rk_warp(uv, ivec2(20), 2, 0.01, 11), ivec2(26, 22), 4, 12);
	float x = uv.x + 0.040 * rk_f(uv, ivec2(1, 2), 2, 3) + 0.011 * rk_f(uv, ivec2(5, 9), 3, 5) + 0.011 * crumble + 0.008 * rk_f(uv, ivec2(12, 16), 3, 6);
	hr_blk a = hr_block(x, 5, 0, 0.75, 17);
	float wid = a.dl + a.dr, u = a.dl / wid;                       // 0..1 across ridge plus rut
	float along = rk_n(vec2(uv.y, 0.0), ivec2(3, 1), 60 + a.id) * 0.5 + 0.5;
	float share = 0.42 + 0.16 * a.rnd.y;                           // part taken by the rut
	float deep = 0.45 + 0.35 * a.rnd.x + 0.20 * along;
	float rut = smoothstep(0.0, 0.14, u) * (1.0 - smoothstep(share, share + 0.18, u));
	float bump = sin(clamp((u - share) / (1.0 - share), 0.0, 1.0) * 3.14159);
	h = 0.60 - 0.46 * rut * deep + 0.13 * bump * (0.4 + 0.6 * a.rnd.z) + 0.10 * mid;
	// second, shallower wheel mark on the flats
	float side = abs(u - share - 0.33 * (1.0 - share));
	h -= 0.05 * (1.0 - smoothstep(0.02, 0.07, side)) * step(0.4, a.rnd.z) * along;
	// clods: crumbs of three sizes, thick on the banks
	float bank = clamp(4.0 * rut * (1.0 - rut), 0.0, 1.0);
	float near_h = h, clod = 0.0, tone = 0.0;
	for (int i = 0; i < 3; i++) {
		int n = i == 0 ? 20 : (i == 1 ? 38 : 70);
		rk_cell k = rk_vor(rk_warp(uv, ivec2(n), 2, 0.16 / float(n), 21 + i), ivec2(n), 0.9, 25 + i);
		float on = smoothstep(0.0, 0.16, 0.12 + 0.10 * bank + 0.24 * rk_f(uv, ivec2(6), 2, 29 + i) - k.rnd.x);
		float body = min(k.edge, 0.62 - k.f1) - 0.05 - 0.20 * k.rnd.y + 0.22 * crumble - 0.4 * (1.0 - on);
		float m = hr_round(body, 0.26) * step(0.0, body);
		if (m * (i == 0 ? 0.13 : (i == 1 ? 0.075 : 0.04)) > clod) { clod = m * (i == 0 ? 0.13 : (i == 1 ? 0.075 : 0.04)); tone = k.rnd.z - 0.4; }
	}
	h += clod * (0.8 + 0.5 * crumble) + 0.085 * crumble + 0.05 * hr_facet(uv, ivec2(22, 16), 13) + 0.010 * grain;
	float s1 = hr_brush(uv.yx, ivec2(7, 44), 41), s2 = hr_brush(uv.yx + 0.3, ivec2(12, 20), 43);
	float v = clamp(0.66 - 0.42 * rut * deep + 0.30 * bump + 0.22 * s1 + 0.20 * s2 + 0.35 * mid + 0.30 * tone * step(0.004, clod) - 0.12 * bank, 0.0, 1.0);
	c = mix(rk_rgb(0xA9713B), rk_rgb(0xCF9650), smoothstep(0.02, 0.32, v));
	c = mix(c, rk_rgb(0xE6B667), smoothstep(0.32, 0.62, v));
	c = mix(c, rk_rgb(0xF0CB84), smoothstep(0.66, 0.98, v));
	c = mix(c, rk_rgb(0xB9773A), 0.45 * smoothstep(0.15, 0.5, rk_f(uv, ivec2(5, 4), 4, 47)));
	c *= 1.0 + 0.22 * crumble + 0.10 * grain;
	c = mix(c, rk_rgb(0x8A5630), 0.45 * bank * smoothstep(-0.1, 0.4, -crumble));
	// loose stones, gathered in the ruts
	for (int i = 0; i < 2; i++) {
		rk_cell p = rk_vor(rk_warp(uv, ivec2(22), 2, 0.006, 51 + i), ivec2(i == 0 ? 17 : 36), 0.95, 53 + i);
		float on = smoothstep(0.0, 0.06, 0.05 + 0.10 * rut + 0.16 * rk_f(uv, ivec2(4), 2, 57) - p.rnd.x);
		float body = min(p.edge, 0.55 - p.f1) - 0.06 - 0.16 * p.rnd.y - 0.5 * (1.0 - on);
		if (body > 0.0) {
			float m = hr_round(body, 0.20);
			h += (i == 0 ? 0.13 : 0.075) * m;
			vec3 pc = mix(rk_rgb(0xB08A58), rk_rgb(0xE9C88E), p.rnd.z);
			c = mix(c * 0.6, pc * (0.84 + 0.20 * m + 0.2 * mid), smoothstep(0.15, 0.45, m));
		}
	}
	// thin dry straws trodden into the earth
	float st = 0.0;
	for (int i = 0; i < 2; i++) {
		rk_cell g = rk_vor(uv, ivec2(24 + 11 * i), 0.8, 71 + i);
		float an = g.rnd.y * 6.2832;
		vec2 l = mat2(vec2(cos(an), -sin(an)), vec2(sin(an), cos(an))) * g.to;
		l.y += 0.25 * l.x * l.x * (g.rnd.z - 0.5) * 6.0;
		st = max(st, step(g.rnd.x, 0.16) * (1.0 - smoothstep(0.020, 0.040, abs(l.y))) * (1.0 - smoothstep(0.30, 0.42, abs(l.x))));
	}
	c = mix(c, rk_rgb(0xF0C566), 0.75 * st);
	h += 0.018 * st;
	c *= GAIN;
	c /= max(1.0, c.r / 0.96);   // over-bright spots keep their hue instead of turning green
	r = 0.93 + 0.05 * grain - 0.10 * (1.0 - bump) * rut;
}
"""

# Cream limewash over golden cob: scales have fallen and show the lumpy straw clay.
_PLASTER = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(150), 3, 9), mid = rk_f(uv, ivec2(7), 4, 10);
	// angular plates: a plate falls as a whole where the wall is weak
	vec2 q = rk_warp(uv, ivec2(6), 4, 0.022, 3);
	rk_cell p = rk_vor(q, ivec2(7, 6), 1.0, 5);
	float weak = 0.62 * rk_f(uv, ivec2(5, 4), 2, 87) + 0.16 * rk_f(q, ivec2(12), 3, 88) + 0.34 * (p.rnd.x - 0.5);
	float lim = 0.32;
	float bare = smoothstep(lim, lim + 0.012, weak);
	float rim = smoothstep(lim - 0.09, lim, weak) * (1.0 - bare);
	float under = smoothstep(lim, lim + 0.10, weak);
	// limewash laid by hand: broad soft swells and overlapping strokes
	vec2 d1 = vec2(uv.y + uv.x, uv.x * 2.0 - uv.y), d2 = vec2(uv.y - uv.x, uv.x + uv.y * 0.0);   // slanting strokes, still periodic
	float s1 = hr_brush(d1, ivec2(5, 9), 21), s2 = hr_brush(d2, ivec2(5, 14), 23), s3 = hr_brush(d2, ivec2(9, 46), 25);
	float swell = rk_f(uv, ivec2(4), 3, 27);
	float hp = 0.72 + 0.14 * swell + 0.022 * s1 + 0.022 * s2 + 0.10 * hr_facet(uv, ivec2(9, 7), 28) + 0.05 * mid + 0.008 * grain + 0.05 * rim;
	float ck = p.edge / 6.5;
	float live = smoothstep(-0.02, 0.22, rk_f(uv, ivec2(4), 3, 31) + 0.45 * smoothstep(0.0, lim, weak) - 0.12);
	float crack = (1.0 - smoothstep(0.0006, 0.0034, ck)) * live;
	hp -= 0.12 * crack;
	rk_cell k = rk_vor(uv, ivec2(17), 1.0, 33);
	float pock = step(k.rnd.x, 0.05) * smoothstep(0.11, 0.04, k.f1 * (1.0 + 0.8 * grain));
	hp -= 0.10 * pock;
	vec3 cp = mix(rk_rgb(0xE3AE6C), rk_rgb(0xF8D198), clamp(0.60 + 0.42 * s1 + 0.36 * s2 + 0.20 * s3 + 0.40 * swell, 0.0, 1.0));
	cp = mix(cp, rk_rgb(0xD98F4C), 0.42 * smoothstep(0.22, 0.55, rk_f(uv + 0.2, ivec2(4, 3), 4, 37)));
	cp = mix(cp, rk_rgb(0xFFE6B8), 0.60 * smoothstep(0.35, 0.9, rim));
	cp = mix(cp, rk_rgb(0x8E5833), 0.75 * max(crack, pock));
	cp *= 1.0 + 0.05 * grain;
	// cob: rounded clods with short straws
	rk_cell b = rk_vor(rk_warp(uv, ivec2(9), 3, 0.018, 41), ivec2(13, 15), 0.95, 43);
	float lump = hr_round(b.edge, 0.32), rough = rk_f(uv, ivec2(24), 4, 45);
	float hc = 0.14 + (0.10 + 0.14 * b.rnd.x) * lump + 0.40 * hr_facet(uv, ivec2(15, 17), 46) + 0.16 * rough + 0.12 * swell + 0.012 * grain;
	hc -= 0.10 * (1.0 - under);
	vec3 cc = mix(rk_rgb(0xAE6A2C), rk_rgb(0xE6A34C), clamp(0.15 + 0.55 * lump + 0.5 * (b.rnd.z - 0.5) + 0.7 * rough, 0.0, 1.0));
	cc = mix(rk_rgb(0x7C461F), cc, 1.0 - 0.6 * (1.0 - smoothstep(0.0, 0.10, b.edge)) * smoothstep(-0.15, 0.2, rk_f(uv, ivec2(7), 2, 47)));
	for (int i = 0; i < 3; i++) {
		rk_cell g = rk_vor(uv, ivec2(29 + 10 * i), 0.8, 71 + i);
		float an = g.rnd.y * 6.2832;
		vec2 l = mat2(vec2(cos(an), -sin(an)), vec2(sin(an), cos(an))) * g.to;
		float st = step(g.rnd.x, 0.5) * (1.0 - smoothstep(0.025, 0.050, abs(l.y + 0.8 * l.x * l.x * (g.rnd.z - 0.5)))) * (1.0 - smoothstep(0.30, 0.42, abs(l.x)));
		cc = mix(cc, rk_rgb(0xF4CB78), 0.75 * st);
		hc += 0.030 * st;
	}
	cc *= mix(0.55, 1.0, under);
	h = mix(hp, hc, bare);
	c = mix(cp, cc, bare) * GAIN;
	r = mix(0.80 + 0.05 * grain, 0.95, bare);
}
"""

# Honey blocks in loose courses, close joints, some blocks split into two or into small stones.
_FIELDSTONE = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(150), 3, 9), mid = rk_f(uv, ivec2(9), 4, 10);
	vec2 q = uv + vec2(0.008, 0.007) * vec2(rk_f(uv, ivec2(7), 3, 3), rk_f(uv, ivec2(7), 3, 4));
	const int N = 8;
	hr_lay a = hr_layer(q.x, q.y, N, 0.65, 0.20, 7);
	hr_blk b = hr_block(q.x + (a.rnd.y - 0.5) * 0.05 * (a.dt - a.db), 4 + int(a.rnd.x * 2.99), a.id, 0.75, 13);
	float my = 2.4 / float(N), mx = 2.4 / float(4 + int(a.rnd.x * 2.99));
	float l = b.dl * mx, d = b.dr * mx, t = a.dt * my, u = a.db * my;
	vec3 id = b.rnd;
	// a third of the blocks are two thin ones, some of those have the lower one cut again
	if (b.rnd.x < 0.36) {
		float cut = (0.40 + 0.2 * b.rnd.y) * a.thick * my + 0.018 * (b.dl - b.dr) * (b.rnd.z - 0.5) * 4.0;
		bool low = t > cut;
		if (low) { t -= cut; id = fract(id * 7.31 + 0.23); } else u = cut - t;
		if (low == (b.rnd.z > 0.5)) {
			float cx = (0.35 + 0.3 * b.rnd.z) * (l + d);
			if (l > cx) { l -= cx; id = fract(id * 5.17 + 0.41); } else d = cx - l;
		}
	}
	float gap = 0.005 + 0.005 * id.y;
	float rad = 0.022 + 0.035 * id.z;
	float box = hr_box(l - gap, d - gap, t - gap, u - gap, rad) + 0.006 * mid;
	float body = hr_round(box, 0.045);
	float facet = 0.65 * hr_facet(uv, ivec2(12, 13), 21) + 0.35 * hr_facet(uv, ivec2(25, 27), 23);
	float fill = 0.10 + 0.10 * rk_f(uv, ivec2(30), 3, 27) + 0.05 * mid;
	float stone = 0.14 + (0.42 + 0.34 * id.x) * body + 0.24 * facet * body + 0.09 * mid * body
		+ ((l - d) * (id.y - 0.5) + (t - u) * (id.z - 0.5)) * 0.45 * body + 0.012 * grain;
	float on = smoothstep(0.0, 0.006, box);
	h = mix(fill, max(stone, fill), on);
	float s1 = hr_brush(uv + id.xy * 0.0, ivec2(9, 22), 41), s2 = hr_brush(uv.yx, ivec2(12, 26), 43);
	float tone = fract(id.x * 3.7 + id.z);
	c = rk_pick(tone, rk_rgb(0xD69C52), rk_rgb(0xC79C5E), rk_rgb(0xE8B062), rk_rgb(0xBB9158), rk_rgb(0xD8A764));
	c *= 0.93 + 0.14 * id.y;
	c = mix(c, c * vec3(1.16, 1.12, 1.06), smoothstep(0.0, 0.6, s1 + facet) * 0.8);
	c = mix(c, c * vec3(0.84, 0.78, 0.72), smoothstep(0.1, 0.7, -s2 - facet) * 0.7);
	c = mix(c, rk_rgb(0xE09A3C), 0.28 * smoothstep(0.18, 0.5, rk_f(uv, ivec2(5), 4, 47)));           // ochre bloom
	c = mix(c, rk_rgb(0xFBDDA2), 0.55 * smoothstep(0.010, 0.018, box) * (1.0 - smoothstep(0.020, 0.040, min(t, l) + 0.008 * s1)));
	// hair cracks across the bigger stones
	float ck = (1.0 - smoothstep(0.0, 0.020, abs(rk_f(rk_warp(uv, ivec2(5), 3, 0.02, 51), ivec2(6), 3, 53)))) * smoothstep(0.28, 0.4, rk_f(uv, ivec2(5), 2, 55));
	h -= 0.05 * ck * on;
	c = mix(c, rk_rgb(0x7A4C2C), 0.55 * ck);
	c *= 1.0 + 0.09 * grain + 0.16 * mid;
	vec3 earth = mix(rk_rgb(0x6A3F22), rk_rgb(0xA86E34), clamp(0.4 + 1.2 * rk_f(uv, ivec2(20), 3, 57), 0.0, 1.0));
	c = mix(earth, c, smoothstep(0.0, 0.010, box)) * GAIN;
	c /= max(1.0, c.r / 0.96);   // over-bright spots keep their hue instead of turning green
	r = mix(0.95, 0.84 + 0.06 * grain, on);
}
"""

_LAND = ("hollow_plains",)
MATERIALS = {
    "hollow_sandstone": Material(
        recipe(_SANDSTONE, (0.955, 0.95, 0.93)), 4.0, 0.30, "land_hollow_rock", _LAND,
        "Arenaria color miele a cenge ondulate, con strati sottili e sottosquadri ruggine: rupi, archi e massi.", cavity=0.6),
    "hollow_cutbank": Material(
        recipe(_CUTBANK, (1.08, 1.05, 0.84)), 4.0, 0.16, "land_hollow_rock", _LAND,
        "Scarpata tagliata a bande crema e ruggine, con ciottoli: argini, pareti dei pozzi naturali, trincee.", cavity=0.5),
    "hollow_slabs": Material(
        recipe(_SLABS, (1.05, 1.04, 0.94)), 2.4, 0.18, "land_hollow_rock", _LAND,
        "Lastre piatte impilate viste di taglio: cataste, gradoni e bordi di pietra.", cavity=0.55),
    "hollow_rutted": Material(
        recipe(_RUTTED, (1.13, 1.12, 1.04)), 4.0, 0.20, "land_hollow_rock", _LAND,
        "Terra ocra solcata dalle ruote, con zolle, sassi e paglia: piste e carrarecce (solchi lungo v).", cavity=0.45),
    "hollow_plaster": Material(
        recipe(_PLASTER, (1.06, 1.12, 0.98)), 2.8, 0.06, "land_hollow_rock", _LAND,
        "Calce crema caduta a scaglie sopra terra cruda e paglia: muri di case e fornaci.", cavity=0.45),
    "hollow_fieldstone": Material(
        recipe(_FIELDSTONE, (1.24, 1.27, 1.12)), 2.4, 0.10, "land_hollow_rock", _LAND,
        "Blocchi color miele in corsi irregolari con giunti stretti: muretti, pozzi, basamenti e scale.", cavity=0.5),
}
