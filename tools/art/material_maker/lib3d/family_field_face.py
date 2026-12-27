"""Faces for the building atlases (atlas_volume.py): field stone, frost-split slate, peeled
paint.

One Material Maker shader node each, on the periodic noise of family_rock. The two stones have no
landmark, because every modelled stone wears a random window of them; the painted boards repeat
every quarter of the tile downwards, because the strip of the atlas is 512 rows high.
Lengths marked px are pixels of the 2048 face (1100 px = 1 m on a house).
"""
from common import Material
from family_rock import _custom

# Split rock: the lowest of many flat-sided hollows, so flat faces meet in sharp, worn arrises.
_SHARED = """
const float PX = 2048.0;
struct ff_split { float h; float ridge; vec3 rnd; };
// n points on the tile, each the bottom of a hollow with four or five flat sides; `slope` is how
// steep, `lean` how uneven the sides are. ridge: distance, in cells, from the nearest arris.
ff_split ff_facets(vec2 uv, ivec2 n, float slope, float lean, int s) {
	vec2 p = uv * vec2(n);
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	float a = 1e9, b = 1e9; vec2 ga = vec2(0.0), gb = vec2(1.0); vec3 rnd = vec3(0.0);
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 c = rk_wrap(i + ivec2(x, y), n);
		vec3 q = rk_h3(c, s), t = rk_h3(c, s + 5);
		vec2 d = f - vec2(float(x), float(y)) - q.xy;
		float sides = t.y > 0.5 ? 5.0 : 4.0;
		float v = -1e9; vec2 g = vec2(0.0); float side = 0.0;
		for (float k = 0.0; k < sides; k++) {
			vec3 u = rk_h3(c, s + 11 + int(k));
			float ang = (k + t.x + 0.5 * (u.x - 0.5)) / sides * 6.28318;
			vec2 m = vec2(cos(ang), sin(ang)) * slope * (1.0 + lean * (u.y - 0.5));
			float w = dot(d, m);
			if (w > v) { v = w; g = m; side = u.z; }
		}
		v += (q.z - 0.5) * 0.7 * slope;
		if (v < a) { b = a; gb = ga; a = v; ga = g; rnd = vec3(t.z, side, fract(t.z * 5.3 + side)); }
		else if (v < b) { b = v; gb = g; }
	}
	float soft = 0.045 * slope, melt = max(soft - (b - a), 0.0);  // worn arris
	float ridge = (b - a) / max(length(gb - ga), 0.3 * slope);
	return ff_split((a - melt * melt / (4.0 * soft)) / slope, ridge, rnd);
}
// 0 below and 1 above a ragged line of the field `v` (its level); `soft` is the foot of the step
float ff_step(float v, float level, float soft) { return smoothstep(level - soft, level +
		soft, v); }
"""

_FIELD_STONE = _SHARED + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = rk_warp(uv, ivec2(5), 4, 0.016, 3);
	q = rk_warp(q, ivec2(38), 3, 0.0022, 5);
	float grain = rk_f(uv, ivec2(210), 3, 7);
	float crumb = rk_f(uv, ivec2(70), 4, 8);
	float broad = rk_f(uv, ivec2(3), 3, 9);
	// the split: large scoops, smaller flakes struck off in places, their crests worn
	ff_split a = ff_facets(q, ivec2(8, 7), 1.0, 1.4, 11);
	ff_split b = ff_facets(rk_warp(q, ivec2(16), 2, 0.004, 13), ivec2(23, 19), 1.0, 1.1, 17);
	float struck = smoothstep(-0.12, 0.22, rk_f(uv, ivec2(6), 3, 19));
	// layers that broke away and left a step with a ragged brink
	// (brinks follow the facets: their height bends the line)
	float line = 0.75 * rk_f(uv, ivec2(5, 6), 3, 23) + 0.45 * (a.h - 0.15) + 0.20 * (b.h - 0.15);
	float other = 0.75 * rk_f(uv, ivec2(6, 5), 3, 31) - 0.40 * (a.h - 0.15) + 0.22 * (b.h - 0.15);
	float s1 = ff_step(line, 0.10, 0.020), s2 = ff_step(other, -0.12, 0.024);
	float s3 = ff_step(line, 0.155, 0.018);
	float brink = max(s1 * (1.0 - smoothstep(0.12, 0.17, line)),
		s2 * (1.0 - smoothstep(-0.095, -0.03, other)));
	float foot = max((1.0 - s1) * smoothstep(0.02, 0.09, line), (1.0 - s2) * smoothstep(-0.22,
			-0.13, other));
	// pits in families, of two sizes
	float pitted = smoothstep(0.16, 0.45, rk_f(uv, ivec2(7), 3, 37));
	rk_cell p1 = rk_vor(rk_warp(uv, ivec2(50), 2, 0.004, 41), ivec2(58), 1.0, 43);
	rk_cell p2 = rk_vor(rk_warp(uv, ivec2(30), 2, 0.006, 45), ivec2(27), 1.0, 47);
	float pit = 1.0 - smoothstep(0.10, 0.40, p1.f1 / (0.35 + p1.rnd.x) + 0.45 * crumb);
	pit *= step(0.35, p1.rnd.y) * pitted;
	float hole = 1.0 - smoothstep(0.08, 0.36, p2.f1 / (0.35 + p2.rnd.x) + 0.55 * crumb);
	pit = max(pit, 0.8 * hole * step(0.90, p2.rnd.y));
	// a few long cracks, opening and closing
	vec2 bent = rk_warp(rk_warp(uv, ivec2(9), 4, 0.034, 51), ivec2(60), 3, 0.0035, 52);
	rk_cell k = rk_vor(bent, ivec2(5, 4), 1.0, 53);
	float copen = smoothstep(0.08, 0.50, rk_f(uv, ivec2(8), 3, 55));
	float crack = (1.0 - smoothstep(0.2, 1.0, k.edge / (0.0045 + 0.0055 * copen)));
	crack *= smoothstep(0.0, 0.25, copen);
	h = 0.40 + 0.54 * (a.h - 0.15) + 0.34 * (b.h - 0.15) * (0.35 + 0.65 * struck)
		+ 0.11 * (s1 - 0.5) + 0.09 * (s2 - 0.5)
		+ 0.05 * s3 + 0.06 * broad + 0.035 * crumb + 0.016 * grain - 0.09 * pit - 0.15 * crack;

	// mineral tones: each scoop a little its own, with slow stains across
	c = rk_pick(a.rnd.x, rk_rgb(0xA69A80), rk_rgb(0x9A8F7A), rk_rgb(0xB3A484),
		rk_rgb(0x98917F), rk_rgb(0xAC9674));
	c = mix(c, rk_rgb(0xB88F60), 0.42 * smoothstep(0.02, 0.40, rk_f(uv, ivec2(5), 5, 61)));
	c = mix(c, rk_rgb(0x8A8C88), 0.45 * smoothstep(0.05, 0.42, rk_f(uv, ivec2(4, 5), 5, 63)));
	c *= 0.80 + 0.30 * a.rnd.y + 0.24 * (b.rnd.y - 0.45) * (0.35 + 0.65 * struck) + 0.05 * s1 +
			0.04 * s2;
	c *= 1.0 + 0.20 * crumb + 0.13 * grain;
	float fleck = rk_n(uv, ivec2(330), 65) * rk_n(uv, ivec2(190), 66);
	c = mix(c, rk_rgb(0xD9CCB0), smoothstep(0.22, 0.5, fleck) * 0.6);
	c = mix(c, rk_rgb(0x5E5348), smoothstep(0.22, 0.5, -fleck) * 0.5);
	// deep parts hold soil, crests and brinks are worn pale
	c = mix(c, rk_rgb(0x6A5844), 0.60 * (1.0 - smoothstep(0.14, 0.40, h)));
	c = mix(c, rk_rgb(0x64543F), 0.55 * foot * (0.7 + 0.6 * crumb));
	float worn = (1.0 - smoothstep(0.01, 0.10, a.ridge)) * smoothstep(-0.35, 0.25, crumb + 0.4 *
			broad);
	worn = max(worn, 0.7 * struck * (1.0 - smoothstep(0.02, 0.13, b.ridge)));
	worn = max(worn, 0.9 * brink);
	c = mix(c, rk_rgb(0xDACBA8), 0.62 * clamp(worn, 0.0, 1.0));
	c = mix(c, rk_rgb(0x4C4036), 0.70 * crack);
	c *= 1.0 - 0.36 * pit;
	// lichen: crusts with a pale rim, few and in company; a film of moss at the foot of the steps
	rk_cell l = rk_vor(rk_warp(uv, ivec2(34), 4, 0.008, 71), ivec2(15), 1.0, 73);
	float size = 0.20 + 0.26 * l.rnd.x;
	float company = smoothstep(0.02, 0.22, rk_f(uv, ivec2(4), 3, 75));
	float ed = size * (1.0 + 0.7 * crumb) - l.f1;
	float crust = smoothstep(0.0, 0.03, ed) * company * step(0.35, l.rnd.y);
	float eaten = 1.0 - smoothstep(-0.15, 0.25, rk_f(uv, ivec2(95), 3, 77));
	vec3 lc = l.rnd.z > 0.72 ? rk_rgb(0xC09A48) : (l.rnd.z > 0.35 ? rk_rgb(0xBFC2A6) :
			rk_rgb(0xA3AA8E));
	lc *= 0.86 + 0.24 * (1.0 - smoothstep(0.02, 0.09, ed)) + 0.22 * crumb;
	c = mix(c, lc, crust * (0.45 + 0.45 * eaten));
	h += crust * (0.016 + 0.022 * eaten);
	float moss = smoothstep(0.10, 0.34, foot * 0.35 + 0.5 * rk_f(uv, ivec2(6), 4, 81) + 0.25 *
			crumb - 0.10);
	c = mix(c, mix(rk_rgb(0x5C6236), rk_rgb(0x8B8C4C), 0.5 + 0.8 * grain), 0.55 * moss);
	h += 0.03 * moss * (0.6 + grain);
	r = 0.86 + 0.08 * grain;
}
"""

_ICE_ROCK = _SHARED + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = rk_warp(uv, ivec2(6), 4, 0.010, 3);
	float grain = rk_f(uv, ivec2(190), 3, 7);
	float crumb = rk_f(uv, ivec2(64), 4, 8);
	// angular blocks split by frost: straight joints, long side along the cleavage
	rk_cell a = rk_slab(rk_warp(q, ivec2(24), 2, 0.0022, 9), ivec2(5, 8), 1, 0.9, 11);
	float ea = a.edge / 6.5 * PX;                         // px from the joint
	float chip = 20.0 * rk_f(uv, ivec2(30), 4, 13) + 9.0 * smoothstep(0.1, 0.5, rk_f(uv,
			ivec2(17), 2, 14));
	float gape = smoothstep(-0.30, 0.45, rk_f(uv, ivec2(6), 3, 15));
	float wide = 6.0 * gape - 1.0;                        // some joints are shut
	float inside = mix(1.0, smoothstep(wide * 0.5, wide + 5.0, ea - chip * 0.6),
			smoothstep(0.10, 0.35, gape));
	float arris = clamp((ea - wide - chip * 0.6) / (8.0 + 34.0 * gape), 0.0, 1.0);
	ff_split b = ff_facets(rk_warp(q, ivec2(20), 3, 0.005, 25), ivec2(9, 17), 1.0, 1.2, 27);
	// slate leaves broken at different depths: terraces of a stretched field, tilted per block
	vec2 lean = (a.rnd.xy - 0.5);
	float field = 1.3 * rk_f(q, ivec2(6, 13), 5, 21) + 1.1 * b.h + a.rnd.z * 3.0
		+ dot(a.to, normalize(lean * vec2(0.6, 1.0) + 0.02)) * (2.0 + 3.0 * a.rnd.y);
	float leaf = floor(field), t = field - leaf;
	float riser = smoothstep(0.0, 0.10, t);              // short steep riser, then a flat leaf
	float brink = smoothstep(0.03, 0.10, t) * (1.0 - smoothstep(0.12, 0.30, t));
	float foot = smoothstep(0.80, 0.99, t);
	vec3 lr = rk_h3(ivec2(int(leaf) + 40, int(a.rnd.z * 97.0)), 23);
	float leaves = leaf + riser;
	float struck = smoothstep(-0.05, 0.25, rk_f(uv, ivec2(5, 7), 3, 29));
	float body = 0.50 + 0.26 * (a.rnd.y - 0.5) + 0.080 * (leaves - a.rnd.z * 3.0)
		+ 0.30 * (b.h - 0.15) * (0.3 + 0.7 * struck)
		+ 0.03 * crumb + 0.014 * grain;
	body -= 0.14 * (1.0 - sqrt(arris));
	h = mix(body - 0.25 + 0.05 * crumb, body, inside);

	c = rk_pick(a.rnd.z, rk_rgb(0x7C8391), rk_rgb(0x8C909A), rk_rgb(0x6F7889),
		rk_rgb(0x918F94), rk_rgb(0x808B99));
	c *= 0.84 + 0.16 * lr.x + 0.14 * b.rnd.x;
	c = mix(c, rk_rgb(0x8F8580), 0.40 * smoothstep(0.05, 0.45, rk_f(uv, ivec2(5, 6), 5, 41)));
	c = mix(c, rk_rgb(0x6A7C98), 0.40 * smoothstep(0.05, 0.45, rk_f(uv, ivec2(4, 7), 5, 43)));
	// the leaves show as fine streaks
	c *= 1.0 + 0.13 * rk_f(q, ivec2(12, 110), 3, 45) + 0.14 * crumb + 0.10 * grain;
	c = mix(c, rk_rgb(0x4C5160), 0.40 * foot * inside);
	c = mix(c, rk_rgb(0xC3C8D0), 0.48 * brink * smoothstep(-0.4, 0.2, crumb));
	float edge = smoothstep(wide, wide + 5.0, ea) * (1.0 - smoothstep(wide + 8.0, wide + 24.0,
			ea)) * gape;
	edge = max(edge, 0.8 * struck * (1.0 - smoothstep(0.02, 0.12, b.ridge)));
	c = mix(c, rk_rgb(0xBFC5CE), 0.42 * edge * smoothstep(-0.3, 0.25, crumb));
	c = mix(rk_rgb(0x555866), c, inside);
	// rime: grows out of the joints and settles on the ledges
	float cold = rk_f(uv, ivec2(4), 4, 51) + 0.35 * rk_f(uv, ivec2(48), 3, 53);
	float rime = smoothstep(0.06, 0.30, cold + 0.30 * (1.0 - smoothstep(0.0, 26.0, ea)) + 0.20 *
			foot - 0.14);
	rime *= smoothstep(-0.30, 0.25, crumb + 0.5 * grain + 0.9 * (rime - 0.5));
	c = mix(c, rk_rgb(0xDDE6EE) * (0.95 + 0.08 * grain), 0.72 * rime);
	h += rime * (0.030 + 0.03 * crumb);
	// small grey lichen
	rk_cell l = rk_vor(rk_warp(uv, ivec2(40), 4, 0.007, 61), ivec2(20), 1.0, 63);
	float crust = smoothstep(0.0, 0.05, (0.16 + 0.24 * l.rnd.x) * (1.0 + 0.8 * crumb) - l.f1);
	crust *= step(0.5, l.rnd.y) * smoothstep(0.05, 0.25, rk_f(uv, ivec2(4), 3, 65)) * inside;
	c = mix(c, l.rnd.z > 0.75 ? rk_rgb(0xB59A5E) : rk_rgb(0xAEB3A4), 0.6 * crust);
	h += 0.016 * crust;
	r = 0.80 + 0.10 * grain - 0.12 * rime;
}
"""

# Coordinates: s = uv with y running once every 512 px, so noise needs 4 times more cells along x.
_PEELED = _SHARED + """
// how far the paint has aged at a point: 0 sound, over 0.53 the top coat is gone, over 0.6 bare
float pp_age(vec2 s, float rnd) {
	float slow = rk_f(s, ivec2(7, 3), 3, 11) + 0.45 * rk_f(s, ivec2(26, 7), 2, 13);
	float v = fract(s.y * 2.0);
	float e = min(v, 1.0 - v) * 256.0;                    // px from the gap between the boards
	return 0.255 + 0.64 * slow + 0.20 * exp(-e / 13.0) + 0.17 * (rnd - 0.5);
}
int pp_state(float age) { return age > 0.60 ? 2 : (age > 0.535 ? 1 : 0); }
struct pp_chip { float lower; float edge; int state; vec3 rnd; float age; };
// chips of paint, longer along the grain. edge: px from the nearest craze line,
// lower: px from the nearest chip that has lost more coats than this one
pp_chip pp_chips(vec2 s, ivec2 n) {
	vec2 cell = vec2(PX, 512.0) / vec2(n);
	vec2 p = s * vec2(n);
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	float best = 1e9; vec2 br = vec2(0.0); ivec2 bg = ivec2(0); vec3 rnd = vec3(0.0); float age
			= 0.0;
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 c = rk_wrap(i + ivec2(x, y), n);
		vec3 q = rk_h3(c, 21);
		vec2 d = vec2(float(x), float(y)) + 0.1 + 0.8 * q.xy - f;
		if (dot(d, d) < best) { best = dot(d, d); br = d; bg = ivec2(x, y); rnd = q; }
	}
	age = pp_age(fract((p + br) / vec2(n)), rnd.z);
	int mine = pp_state(age);
	float edge = 1e9, lower = 1e9;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 c = rk_wrap(i + bg + ivec2(x, y), n);
		vec3 q = rk_h3(c, 21);
		vec2 d = vec2(bg + ivec2(x, y)) + 0.1 + 0.8 * q.xy - f;
		if (dot(d - br, d - br) < 1e-5) continue;
		vec2 m = normalize(d - br);
		float e = dot(0.5 * (br + d), m) / length(m / cell);
		edge = min(edge, e);
		if (pp_state(pp_age(fract((p + d) / vec2(n)), q.z)) > mine) lower = min(lower, e);
	}
	return pp_chip(lower, edge, mine, rnd, age);
}
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 s = vec2(uv.x, fract(uv.y * 4.0));
	float board = floor(s.y * 2.0);
	float v = fract(s.y * 2.0);
	// the two sides of the gap wander a little, each on its own
	float up = v * 256.0 - 4.5 - 2.5 * rk_f(s, ivec2(13, 2), 3, 31);
	float down = (1.0 - v) * 256.0 - 3.5 - 2.5 * rk_f(s, ivec2(11, 2), 3, 33);
	float e = min(up, down);
	float inside = smoothstep(-1.5, 2.5, e);
	float bevel = sqrt(clamp(e / 20.0, 0.0, 1.0));
	// weathered wood: soft bands eaten between hard ones, bending together
	vec2 g = s + vec2(0.0, 0.020 * rk_f(s, ivec2(9, 3), 3, 35));
	float band = rk_f(g, ivec2(7, 38), 3, 37);
	float fibre = rk_f(g, ivec2(26, 150), 2, 39);
	float split = abs(rk_f(g, ivec2(6, 15), 2, 41));
	split = (1.0 - smoothstep(0.006, 0.045, split)) * smoothstep(0.02, 0.30, rk_f(s, ivec2(14,
			5), 2, 43));
	float wood = 0.44 + 0.13 * band + 0.05 * fibre - 0.20 * split;
	float cup = 0.05 * (1.0 - 4.0 * (v - 0.5) * (v - 0.5)) + 0.04 * rk_f(s, ivec2(6, 2), 2, 45);

	vec2 q = s + vec2(0.020, 0.060) * vec2(rk_f(s, ivec2(26, 8), 3, 51), rk_f(s, ivec2(26, 8),
			3, 52));
	q += vec2(0.0050, 0.0170) * vec2(rk_f(s, ivec2(110, 32), 3, 53), rk_f(s, ivec2(110, 32), 3,
			54));
	pp_chip k = pp_chips(q, ivec2(42, 19));
	float brush = rk_f(g, ivec2(16, 90), 3, 57);          // hairs of the brush in the thick coat
	float drag = rk_f(s, ivec2(10, 8), 4, 59);
	float old = smoothstep(0.22, 0.48, k.age);            // where the coat is about to go
	float shut = rk_f(s, ivec2(34, 11), 2, 58);            // many craze lines are still closed
	float craze = (1.0 - smoothstep(0.3, 1.0 + 2.2 * old, k.edge))
		* smoothstep(0.30, 0.46, k.age + 0.42 * shut);
	float curl = exp(-k.lower / 9.0);                     // chips lift along the border of the loss
	float cupped = old * exp(-k.edge / 7.0) * (0.4 + 0.6 * k.rnd.x);
	float drop = 1.0 - smoothstep(0.0, 1.8, k.lower);
	float under = wood * 0.45 + 0.335;                    // undercoat follows the wood, softer
	float coat = 0.70 + 0.10 * (wood - 0.44) + 0.020 * brush + 0.022 * drag;
	vec3 paint = rk_rgb(0xEFEDE8) * (1.0 + 0.045 * brush + 0.06 * drag);
	paint = mix(paint, rk_rgb(0xDAD6CE), 0.55 * smoothstep(0.05, 0.45, rk_f(s, ivec2(11, 3), 4,
			61)));
	paint = mix(paint, rk_rgb(0xF8F6F1), 0.6 * curl);
	paint *= 0.96 + 0.06 * k.rnd.y * old;
	vec3 grey = mix(rk_rgb(0x7D7469), rk_rgb(0xA79C8D), clamp(0.5 + 0.9 * band + 0.5 * fibre,
			0.0, 1.0));
	grey = mix(grey, rk_rgb(0x8C7660), 0.5 * smoothstep(0.0, 0.4, rk_f(s, ivec2(9, 4), 3, 63)));
	grey = mix(grey, rk_rgb(0x4C443E), 0.75 * split);
	vec3 prime = mix(rk_rgb(0xC6C0B5), rk_rgb(0xB4ADA0), 0.5 + 0.8 * band);
	// a coat that is thin in places lets the hard grain show
	if (k.state == 0) {
		h = coat + 0.075 * curl + 0.045 * cupped - 0.09 * craze;
		c = mix(paint, rk_rgb(0x8E877E), 0.62 * craze);
		c = mix(c, rk_rgb(0xA9A196), 0.55 * drop);
		r = 0.55 + 0.1 * brush;
	} else if (k.state == 1) {
		h = under + 0.03 * curl - 0.05 * craze;
		c = mix(prime, rk_rgb(0x857B70), 0.5 * craze);
		r = 0.75;
	} else {
		h = wood;
		// crumbs of paint left in the grain
		float crumbs = smoothstep(0.20, 0.36, rk_f(g, ivec2(70, 60), 3, 65) - 0.25 * band);
		h += 0.05 * crumbs;
		c = mix(grey, rk_rgb(0xDDD8CE), 0.75 * crumbs);
		r = 0.90;
	}
	h += cup;
	// nails: a pair across the board, three times along it
	float along = uv.x * 3.0 + 0.31 + board * 0.47;
	float pick = mod(floor(along), 3.0);
	for (int j = 0; j < 2; j++) {
		vec3 nr = rk_h3(ivec2(int(pick) + 3 * j, int(board)), 71);
		vec2 d = vec2((fract(along) - 0.5) / 3.0 * PX + (nr.x - 0.5) * 34.0,
			(v - (j == 0 ? 0.22 : 0.77)) * 256.0 + (nr.y - 0.5) * 16.0);
		float n = length(d) + 1.2 * rk_n(uv, ivec2(200), 73);
		float head = 1.0 - smoothstep(8.0, 10.0, n);
		float ring = smoothstep(9.0, 11.0, n) * (1.0 - smoothstep(11.0, 19.0, n));
		float bleed = exp(-abs(d.y) / 7.0) * exp(-abs(d.x) / 60.0) * (0.6 + 0.8 * brush + 0.5 * fibre);
		c = mix(c, c * rk_rgb(0xB9977A), 0.55 * clamp(bleed, 0.0, 1.0) * (1.0 - head));
		float dome = sqrt(clamp(1.0 - n * n / 130.0, 0.0, 1.0));
		h = mix(h - 0.09 * ring, 0.60 + 0.22 * dome, head);
		vec3 iron = mix(rk_rgb(0x5C4A40), rk_rgb(0x8A7768), dome);
		c = mix(c * (1.0 - 0.30 * ring), nr.z > 0.5 ? rk_rgb(0xD5CFC5) : iron, head);
	}
	// the arris wears first, the gap holds dirt
	h = mix(0.06, h - 0.24 * (1.0 - bevel), inside);
	c = mix(c, c * rk_rgb(0xC9BFB2), 0.7 * (1.0 - smoothstep(0.0, 16.0, e)));
	c = mix(rk_rgb(0x4A4038), c, inside);
}
"""


def _recipe(code, normal_strength=0.8):
    return lambda g: _custom(g, code, normal_strength)


MATERIALS = {
    "face_field_stone": Material(
        _recipe(_FIELD_STONE), 1.86, 0.024, "face", ("hollow_plains", "stillmere"),
        "Faccia di pietra di campo spaccata: scaglie, gradini, buchi, licheni; senza giunti",
        cavity=0.40),
    "face_ice_rock": Material(
        _recipe(_ICE_ROCK), 1.86, 0.024, "face", ("floe",),
        "Ardesia spaccata dal gelo: blocchi angolosi, sfoglie, brina nelle fessure",
        cavity=0.40),
    "face_peeled_paint": Material(
        _recipe(_PEELED), 1.86, 0.012, "face", ("scrivenhold", "stillmere", "eight_vales",
        "narrows"),
        "Assi verniciate che si scrostano sul legno grigio; si ripete ogni 512 px in verticale",
        cavity=0.35),
}
