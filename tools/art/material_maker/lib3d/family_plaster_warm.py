"""Plaster faces for the building atlases: hollow_plains, cedar_deep, stillmere.

Each face is one shader node of Material Maker (built on the helpers of family_rock.py): a wall
without joints, 1.86 m to the tile, that atlas_volume.py lays in the "plaster" zone of a land.
Lengths in the code are pixels of the 2048 face (1100 px = 1 m), written as `n * PX`.
Texture top is world up.
"""
from common import Material
from family_rock import _recipe

_PLASTER = """
const float PX = 1.0 / 2048.0;
// gradient noise, about -1..1, f cells across the tile
float pw_g(vec2 uv, ivec2 f, int s) {
	vec2 p = uv * vec2(f);
	ivec2 i = ivec2(floor(p));
	vec2 t = fract(p), w = t * t * t * (t * (t * 6.0 - 15.0) + 10.0);
	float v[4];
	for (int k = 0; k < 4; k++) {
		ivec2 o = ivec2(k & 1, k >> 1);
		float a = rk_h3(rk_wrap(i + o, f), s).x * 6.2832;
		v[k] = dot(vec2(cos(a), sin(a)), t - vec2(o));
	}
	return mix(mix(v[0], v[1], w.x), mix(v[2], v[3], w.x), w.y) * 1.5;
}
float pw_f(vec2 uv, ivec2 f, int oct, int s) {
	float sum = 0.0, a = 1.0, norm = 0.0;
	for (int k = 0; k < oct; k++) {
		sum += a * pw_g(uv, f, s + k * 31);
		norm += a; a *= 0.5; f *= 2;
	}
	return sum / norm * 1.35;
}
vec2 pw_warp(vec2 uv, ivec2 f, int oct, float amp, int s) {
	return uv + amp * vec2(pw_f(uv, f, oct, s), pw_f(uv, f, oct, s + 101));
}
// value noise in the free frame of one stroke (no need to repeat), 0..1
float pw_l(vec2 p, int s) {
	ivec2 i = ivec2(floor(p));
	vec2 t = fract(p);
	t = t * t * (3.0 - 2.0 * t);
	return mix(mix(rk_h3(i, s).x, rk_h3(i + ivec2(1, 0), s).x, t.x),
		mix(rk_h3(i + ivec2(0, 1), s).x, rk_h3(i + ivec2(1, 1), s).x, t.x), t.y);
}
float pw_sq(float x) { return x * x; }

struct pw_tool {
	vec2 half_px;   // half length, half width of a stroke
	float angle;    // main direction
	float spread;   // how far a stroke may turn from it
	float bend;     // curvature
	float share;    // share of the cells that hold a stroke
	float press;    // how much it wipes what lies below
	float lip;      // ridge pushed to its side and to its end
	float lines;    // number of grooves across (0: only fine drag marks)
	float groove;   // their depth
};
// One coat of n x n strokes, each laid over the ones before. h: height, tone: -1..1 per stroke.
void pw_coat(vec2 uv, int n, pw_tool k, float bed, int s, inout float h, inout float tone) {
	ivec2 m = ivec2(n), i = ivec2(floor(uv * float(n)));
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 c = i + ivec2(x, y);
		vec3 a = rk_h3(rk_wrap(c, m), s), b = rk_h3(rk_wrap(c, m), s + 1);
		if (b.x > k.share) continue;
		vec2 d = (uv - (vec2(c) + a.xy) / float(n)) / PX;
		float t = k.angle + (a.z - 0.5) * k.spread, cs = cos(t), sn = sin(t);
		d = vec2(d.x * cs + d.y * sn, d.y * cs - d.x * sn);
		vec2 half_px = k.half_px * (0.7 + 0.6 * b.yz);
		float u = d.x / half_px.x;
		d.y += (b.y - 0.5) * k.bend * (u * u - 0.4) * half_px.x;
		int own = s + int(a.x * 9000.0);
		// ragged outline: the ends break into the drag marks
		vec2 q = abs(d) - half_px + 16.0;
		bool hand = k.lines > 0.0;
		q.x += hand ? 45.0 * (pw_l(vec2(d.y / 34.0, 3.0), own) - 0.2) + 0.35 * d.y * d.y / half_px.y
			: 50.0 * (pw_l(vec2(d.y / 24.0, 3.0), own) - 0.4);
		q.y += 22.0 * (pw_l(vec2(d.x / 55.0, 7.0), own) - 0.4);
		float sd = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 16.0;
		if (sd > 24.0) continue;
		float in_ = hand ? smoothstep(6.0, -26.0, sd) : smoothstep(3.0, -7.0, sd),
			v = d.y / half_px.y;
		float drag = pw_l(vec2(d.x / 170.0, d.y / 5.0), own + 1) + pw_l(vec2(d.x / 90.0,
			d.y / 15.0), own + 2) - 1.0;
		float level = bed + (b.z - 0.5) * 0.10 + v * (a.y - 0.5) * 0.12 + 0.030 * drag;
		if (hand && b.y > 0.30) {  // the others are wiped with the palm
			float w = v * k.lines * 0.5 + 0.35 * (pw_l(vec2(d.x / 80.0, 1.0), own + 3) - 0.5);
			float g = abs(fract(w) - 0.5) * 2.0;  // 0 in a groove, 1 on a ridge
			float deep = 0.15 + 0.95 * pw_l(vec2(d.x / 60.0, floor(w)), own + 4);
			level -= k.groove * deep * pw_sq(1.0 - g * 0.9) * smoothstep(1.0, 0.45, abs(u));
			level += k.groove * 0.30 * smoothstep(0.5, 1.0, g) * smoothstep(1.0, 0.6, abs(u));
		}
		h = mix(h, level, in_ * k.press);
		float side = smoothstep(0.1, 0.9, v * (a.x > 0.5 ? 1.0 : -1.0)) + 0.8 * smoothstep(0.55,
			1.0, u);
		h += k.lip * side * exp(-pw_sq((sd + 3.0) / 7.0)) * (0.35 + pw_l(vec2(d.x, d.y) / 40.0,
			own + 5));
		tone = mix(tone, b.z * 2.0 - 1.0 + 0.5 * drag, in_ * 0.7);
	}
}
// Broken coat: angular chips of a Voronoi fall together where a slow noise is high.
// Distance to the broken edge in pixels, positive inside the hole; n cells, noise of f cells.
bool pw_lost(ivec2 c, ivec2 n, ivec2 f, float limit, int s, out vec2 seat) {
	vec3 a = rk_h3(rk_wrap(c, n), s);
	seat = vec2(c) + 0.5 + (a.xy - 0.5) * 0.9;
	return pw_f(seat / vec2(n), f, 3, s + 9) + (a.z - 0.5) * 0.05 > limit;
}
float pw_flake(vec2 uv, ivec2 n, ivec2 f, float limit, int s) {
	vec2 p = uv * vec2(n), seat, br = vec2(0.0);
	ivec2 i = ivec2(floor(p)), bc = i;
	float best = 1e9;
	bool lost = false;
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 c = i + ivec2(x, y);
		vec3 a = rk_h3(rk_wrap(c, n), s);
		vec2 r = vec2(c) + 0.5 + (a.xy - 0.5) * 0.9 - p;
		if (dot(r, r) < best) { best = dot(r, r); br = r; bc = c; }
	}
	lost = pw_lost(bc, n, f, limit, s, seat);
	float edge = 0.9;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 c = bc + ivec2(x, y);
		if ((x == 0 && y == 0) || pw_lost(c, n, f, limit, s, seat) == lost) continue;
		vec2 r = seat - p;
		// smooth minimum: the corners of the chips are worn
		float e = dot(0.5 * (br + r), normalize(r - br)), w = clamp(0.5 + 0.5
			* (edge - e) / 0.12, 0.0, 1.0);
		edge = mix(edge, e, w) - 0.12 * w * (1.0 - w);
	}
	return max(edge, 0.0) / float(n.x) / PX * (lost ? 1.0 : -1.0);
}
// Cut straw lying in the coat. x: cover, y: round profile, z: tint of the piece.
vec3 pw_straw(vec2 uv, int n, float share, vec2 half_px, int s) {
	ivec2 m = ivec2(n), i = ivec2(floor(uv * float(n)));
	vec3 out_ = vec3(0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 c = i + ivec2(x, y);
		vec3 a = rk_h3(rk_wrap(c, m), s), b = rk_h3(rk_wrap(c, m), s + 1);
		if (b.x > share) continue;
		vec2 d = (uv - (vec2(c) + 0.2 + 0.6 * a.xy) / float(n)) / PX;
		float t = (a.z - 0.5) * 2.6, cs = cos(t), sn = sin(t);
		d = vec2(d.x * cs + d.y * sn, d.y * cs - d.x * sn);
		vec2 k = half_px * (0.6 + 0.8 * b.yz);
		d.y += (a.x - 0.5) * 0.5 * d.x * d.x / k.x;
		float r = abs(d.y) / k.y, on = smoothstep(1.15, 0.8, r) * smoothstep(k.x + 1.5,
			k.x - 1.5, abs(d.x));
		if (on > out_.x) out_ = vec3(on, sqrt(max(1.0 - r * r, 0.0)), a.y);
	}
	return out_;
}
// Round marks scattered on the wall: distance to the rim in radii, 0 at the centre; y: random,
// z: radius px
vec3 pw_dots(vec2 uv, int n, float share, vec2 radius, int s) {
	ivec2 m = ivec2(n), i = ivec2(floor(uv * float(n)));
	vec3 out_ = vec3(9.0, 0.0, 1.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 c = i + ivec2(x, y);
		vec3 a = rk_h3(rk_wrap(c, m), s), b = rk_h3(rk_wrap(c, m), s + 1);
		if (b.x > share) continue;
		vec2 d = (uv - (vec2(c) + 0.1 + 0.8 * a.xy) / float(n)) / PX;
		d = vec2(d.x * cos(a.z * 3.0) + d.y * sin(a.z * 3.0), d.y * cos(a.z * 3.0) - d.x
			* sin(a.z * 3.0));
		d.x *= 0.6 + 0.4 * b.y;
		float r = mix(radius.x, radius.y, b.z * b.z), e = length(d) / r;
		if (e < out_.x) out_ = vec3(e, b.y, r);
	}
	return out_;
}
// Shrinkage cracks: the borders of large plates, open only where `open` is positive.
// x: 0..1 bottom of the crack, y: soft shoulder, z: level of the plate -1..1
vec3 pw_crack(vec2 uv, ivec2 n, float width, float open, int s) {
	rk_cell c = rk_vor(uv, n, 0.95, s);
	float d = c.edge / float(n.x) / PX, w = width * clamp(open, 0.0, 1.0);
	float core = w > 0.3 ? smoothstep(w + 1.2, w * 0.25, d) * min(w, 1.0) : 0.0;
	float shoulder = exp(-d / (3.0 + 4.0 * width)) * clamp(open * 1.5, 0.0, 1.0);
	return vec3(core, shoulder, (c.rnd.x * 2.0 - 1.0) * smoothstep(0.0, 60.0, d));
}
"""

# Hollow Plains: one coat of lime over clay and straw, swept with a trowel, baked by the sun.
_CLAY_PLASTER = _PLASTER + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float broad = pw_f(uv, ivec2(3), 2, 11), mid = pw_f(uv, ivec2(9), 3, 12);
	float bed = 0.64 + 0.16 * broad + 0.09 * mid, tone = 0.0;
	h = bed;
	pw_tool k = pw_tool(vec2(230.0, 62.0), 0.35, 2.2, 0.55, 0.85, 0.75, 0.075, 0.0, 0.0);
	pw_coat(uv, 8, k, bed, 100, h, tone);
	k.angle = -0.5; k.half_px = vec2(190.0, 48.0); k.share = 0.6;
	pw_coat(uv, 8, k, bed, 140, h, tone);
	float fine = pw_f(uv, ivec2(70), 4, 13);
	vec3 dot_ = pw_dots(uv, 30, 0.30, vec2(3.0, 9.0), 20);
	float pit = smoothstep(1.0, 0.45, dot_.x);
	// cracks
	vec2 q = pw_warp(uv, ivec2(7), 5, 0.030, 31);
	float where_ = pw_f(uv, ivec2(4), 3, 33);
	float gap = 0.45 + 1.3 * smoothstep(-0.6, 0.6, pw_f(uv, ivec2(22), 2, 37));
	vec3 big = pw_crack(q, ivec2(4), 3.4 * gap, 0.15 + 2.2 * where_, 34);
	vec3 thin = pw_crack(pw_warp(uv, ivec2(16), 4, 0.012, 35), ivec2(13), 1.7, 3.0 * pw_f(uv,
		ivec2(5), 3, 38) - 0.75, 36);
	h += 0.045 * big.z + 0.03 * thin.z * smoothstep(0.0, 0.3, where_);
	h -= 0.055 * big.y + 0.035 * thin.y + 0.10 * pit;
	float crack = max(big.x, thin.x * 0.75);
	h -= 0.24 * big.x + 0.12 * thin.x;
	h += 0.020 * fine;
	// colour of the lime
	c = mix(rk_rgb(0xDCC7A0), rk_rgb(0xF0E2C4), smoothstep(-0.7, 0.8, tone + 0.5 * mid));
	c = mix(c, rk_rgb(0xD6B27E), 0.62 * smoothstep(0.05, 0.75, -broad + 0.6 * pw_f(uv,
		ivec2(6), 4, 41)));
	c = mix(c, rk_rgb(0xE0C2A0), 0.5 * smoothstep(0.1, 0.7, pw_f(uv, ivec2(5), 4, 42)));
	c *= 1.0 + 0.05 * fine;
	c = mix(c, rk_rgb(0xB08A5C), 0.45 * big.y + 0.35 * thin.y + 0.5 * pit);
	c = mix(c, rk_rgb(0x7E5D3E), 0.8 * crack);
	// the last skin of limewash, thin as a shell, gone in wide irregular scabs
	float skin = pw_flake(pw_warp(uv, ivec2(20), 5, 0.013, 45), ivec2(22), ivec2(5), 0.22, 46);
	float bare = smoothstep(-2.0, 2.5, skin);
	h += 0.030 * exp(-pw_sq((skin + 7.0) / 6.0)) - 0.075 * bare;
	c = mix(c, c * vec3(0.95, 0.89, 0.79), bare);
	c = mix(c, rk_rgb(0xF6EBD2), 0.40 * exp(-pw_sq((skin + 5.0) / 5.0)));
	r = 0.84 + 0.08 * fine;
	// flakes: a lip of lime, then the brown coat with its straw
	vec2 e = pw_warp(uv, ivec2(20), 5, 0.012, 51);
	float hole = pw_flake(e, ivec2(30), ivec2(4), 0.42 - 0.10 * big.y, 52);
	float lime = h;
	float under = 0.30 + 0.10 * pw_f(uv, ivec2(14), 4, 53) + 0.035 * pw_f(uv, ivec2(60), 3, 54);
	vec3 s1 = pw_straw(uv, 26, 0.75, vec2(40.0, 3.6), 55), s2 = pw_straw(uv, 34, 0.7,
		vec2(26.0, 2.8), 57);
	vec3 st = s1.x > 0.3 ? s1 : s2;
	vec3 clay = mix(rk_rgb(0xA47A4C), rk_rgb(0xCBA06A), 0.5 + 0.6 * pw_f(uv, ivec2(18), 4, 59));
	clay = mix(clay, rk_rgb(0x7C5834), 0.5 * smoothstep(0.32, 0.2, under));
	clay = mix(clay, mix(rk_rgb(0xC9A25E), rk_rgb(0xE8CE92), st.z), 0.85 * st.x);
	under += 0.075 * st.x * st.y;
	// a worn margin where the lime thins before it breaks
	lime += 0.045 * exp(-pw_sq((hole + 13.0) / 12.0)) - 0.07 * exp(hole / 5.0) * step(hole, 0.0);
	c = mix(c, rk_rgb(0xF6EBD2), 0.6 * exp(-pw_sq((hole + 7.0) / 7.0)));
	float gone = smoothstep(-2.5, 3.5, hole);
	h = mix(lime, under, gone);
	c = mix(c, clay, gone);
	c = mix(c, rk_rgb(0x6E4E32), 0.55 * gone * exp(-hole / 7.0));
	r = mix(r, 0.95, gone);
}
"""

# Cedar Deep: earth daub thrown and spread by hand, straw, a little moss where water sits.
_OCHRE_DAUB = _PLASTER + """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float broad = pw_f(uv, ivec2(4), 2, 11), mid = pw_f(uv, ivec2(11), 3, 12);
	float bed = 0.56 + 0.20 * broad + 0.18 * mid, tone = 0.0;
	h = bed;
	pw_tool k = pw_tool(vec2(190.0, 72.0), 0.5, 2.6, 0.9, 0.85, 0.72, 0.10, 4.0, 0.21);
	pw_coat(uv, 8, k, bed, 100, h, tone);
	k.angle = -0.7; k.half_px = vec2(160.0, 70.0); k.share = 0.6;
	pw_coat(uv, 8, k, bed + 0.03, 140, h, tone);
	float fine = pw_f(uv, ivec2(64), 4, 13), grit = pw_f(uv, ivec2(26), 3, 14);
	h += 0.045 * grit + 0.030 * fine;
	vec3 dot_ = pw_dots(uv, 26, 0.4, vec2(4.0, 13.0), 20);
	float pit = smoothstep(1.0, 0.4, dot_.x) * step(dot_.y, 0.65);
	float stone = sqrt(max(1.0 - dot_.x * dot_.x, 0.0)) * step(0.65, dot_.y);
	h += 0.13 * stone - 0.13 * pit;
	float where_ = pw_f(uv, ivec2(4), 3, 33);
	vec3 crack = pw_crack(pw_warp(uv, ivec2(10), 5, 0.022, 31), ivec2(7), 2.6, 2.2
		* where_ - 0.35, 34);
	h -= 0.05 * crack.y + 0.22 * crack.x;
	vec3 s1 = pw_straw(uv, 20, 0.62, vec2(46.0, 3.8), 55), s2 = pw_straw(uv, 27, 0.5,
		vec2(28.0, 3.0), 57);
	vec3 st = s1.x > 0.3 ? s1 : s2;
	float seen = st.x * smoothstep(-0.45, 0.1, pw_f(uv, ivec2(16), 2, 58));  // half sunk in the daub
	h += 0.085 * seen * st.y;
	c = mix(rk_rgb(0xB98C50), rk_rgb(0xE2BE80), smoothstep(-0.9, 0.9, tone + 0.5 * mid));
	c = mix(c, rk_rgb(0xA9713E), 0.45 * smoothstep(0.05, 0.7, pw_f(uv, ivec2(5), 4, 42)));
	c = mix(c, rk_rgb(0xEBD3A0), 0.40 * smoothstep(0.03, 0.20, h - bed));
	c = mix(c, rk_rgb(0x8A6238), 0.45 * smoothstep(0.03, 0.22, bed - h));
	c *= 1.0 + 0.09 * fine;
	c = mix(c, rk_rgb(0xA08A6C), 0.8 * smoothstep(0.2, 0.6, stone));
	c = mix(c, rk_rgb(0x60422A), 0.8 * crack.x + 0.4 * pit);
	c = mix(c, mix(rk_rgb(0xC8A052), rk_rgb(0xF0DA9A), st.z), 0.85 * seen);
	r = 0.90 + 0.06 * fine;
	// moss: small cushions, only in the low places
	float low = smoothstep(0.60, 0.40, h) + 0.55 * smoothstep(0.0, 0.5, -broad);
	float m = pw_f(uv, ivec2(13), 5, 71) + 0.45 * low + 0.10 * grit - 0.76;
	float tuft = rk_vor(pw_warp(uv, ivec2(60), 2, 0.004, 72), ivec2(90), 0.9, 73).f1;
	float cushion = smoothstep(-0.02, 0.12, m + 0.26 * (0.5 - tuft));  // loose tufts at the rim
	float leaf = 0.5 + 0.5 * pw_f(uv, ivec2(190), 2, 74);
	h += cushion * (0.02 + 0.13 * (1.0 - tuft * tuft) + 0.05 * leaf) + 0.09 * smoothstep(0.0,
		0.35, m);
	vec3 green = mix(rk_rgb(0x555028), rk_rgb(0xA29A54), clamp(1.10 - tuft + 0.4
		* (leaf - 0.5), 0.0, 1.0));
	c = mix(c, rk_rgb(0x8E8444), 0.55 * smoothstep(-0.20, 0.03, m));
	c = mix(c, green, cushion * 0.92);
}
"""

# Stillmere: many coats of limewash on a damp wall; they swell, burst and peel one by one.
_MARSH_LIME = _PLASTER + """
// one coat laid over `h`: thick, curled and swollen towards its broken edge. Returns its cover.
float pw_peel(vec2 uv, int n, int f, float limit, float thick, float curl, int s,
	inout float h, out float hole) {
	hole = pw_flake(uv, ivec2(n), ivec2(f), limit, s);
	float on = smoothstep(3.0, -2.5, hole), away = max(-hole, 0.0);
	float lift = 0.5 + 0.5 * pw_f(uv, ivec2(9), 2, s + 40);
	h += on * (thick + curl * lift * exp(-away / 15.0) - 0.4 * curl
		* exp(-pw_sq((away - 34.0) / 15.0)));
	return on;
}
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float broad = pw_f(uv, ivec2(3), 2, 11), mid = pw_f(uv, ivec2(8), 3, 12);
	float fine = pw_f(uv, ivec2(80), 4, 13), grit = pw_f(uv, ivec2(24), 4, 14);
	float base = 0.16 + 0.11 * broad + 0.05 * mid;
	h = base + 0.05 * grit + 0.03 * fine;
	c = mix(rk_rgb(0xA58E68), rk_rgb(0xC4B08A), 0.5 + 0.6 * grit);
	// first coat: old, yellowed
	float hole, tone = 0.0, none = 0.0, brushed = 0.0;
	vec2 q = pw_warp(uv, ivec2(18), 4, 0.011, 51);
	float on = pw_peel(q, 23, 4, 0.70, 0.15, 0.08, 62, h, hole);
	vec3 old = mix(rk_rgb(0xC2B590), rk_rgb(0xD5CAA6), 0.5 + 0.6 * pw_f(uv, ivec2(10), 4, 43));
	c = mix(c, rk_rgb(0x6F6146), 0.5 * exp(-max(hole, 0.0) / 8.0) * (1.0 - on));
	c = mix(c, old, on);
	// second coat, brushed on with a wide brush
	pw_tool k = pw_tool(vec2(210.0, 85.0), 1.2, 1.5, 0.35, 0.85, 0.7, 0.05, 0.0, 0.0);
	pw_coat(uv, 7, k, 0.0, 100, brushed, tone);
	q = pw_warp(uv, ivec2(14), 5, 0.014, 61);
	on = pw_peel(q, 17, 4, 0.44, 0.15, 0.13, 62, h, hole);
	h += on * 0.9 * brushed;
	vec3 lime = mix(rk_rgb(0xD2C8AC), rk_rgb(0xEAE3CD), smoothstep(-0.8, 0.8, tone + 0.6 * mid));
	c = mix(c, rk_rgb(0x857656), 0.55 * exp(-max(hole, 0.0) / 9.0) * (1.0 - on));
	c = mix(c, lime, on);
	c = mix(c, rk_rgb(0xF4EEDC), 0.55 * on * exp(-pw_sq((hole + 5.0) / 6.0)));
	// last coat, thinner and whiter, the first to go
	float top = pw_peel(pw_warp(uv, ivec2(16), 5, 0.018, 65), 14, 4, 0.13, 0.08, 0.09, 62, h, hole);
	c = mix(c, c * vec3(0.90, 0.88, 0.82), 1.0 - top);
	c = mix(c, rk_rgb(0xF4EEDC), 0.5 * top * exp(-pw_sq((hole + 5.0) / 6.0)));
	// blisters, and burst ones
	vec2 w = pw_warp(uv, ivec2(20), 3, 0.010, 81);
	float damp = smoothstep(-0.60, 0.10, pw_f(uv, ivec2(4), 3, 82));
	vec3 b = pw_dots(w, 9, 0.75, vec2(24.0, 95.0), 83);
	float dome = (1.0 - smoothstep(0.0, 1.0, b.x)) * damp;
	h += on * dome * (0.10 + 0.0022 * b.z);
	float burst = smoothstep(0.44, 0.38, b.x) * step(0.80, b.y) * step(0.5, damp) * on;
	h -= burst * 0.24;
	c = mix(c, old * 0.90, burst * 0.9);
	vec3 crack = pw_crack(pw_warp(uv, ivec2(18), 4, 0.014, 35), ivec2(12), 1.6, 2.6 * pw_f(uv,
		ivec2(5), 3, 33) - 0.25, 36);
	h += on * (0.03 * crack.z * crack.y - 0.03 * crack.y - 0.12 * crack.x);
	c = mix(c, rk_rgb(0x7D7054), on * (0.65 * crack.x + 0.2 * crack.y));
	vec3 dot_ = pw_dots(uv, 34, 0.3, vec2(3.0, 8.0), 20);
	h -= 0.07 * smoothstep(1.0, 0.4, dot_.x);
	h += 0.018 * fine + 0.012 * grit;
	c *= 1.0 + 0.05 * fine + 0.04 * grit;
	// damp and algae: low contrast, in runs, stronger in the hollows
	float run = pw_f(pw_warp(uv, ivec2(6), 3, 0.02, 90), ivec2(9, 2), 5, 91);
	float wet = smoothstep(-0.05, 0.75, run + 0.55 * pw_f(uv, ivec2(5), 4, 92) - 0.25 * broad);
	c = mix(c, c * vec3(0.82, 0.83, 0.72), 0.75 * wet);
	float alga = smoothstep(0.25, 0.75, pw_f(uv, ivec2(12), 5, 93) + 0.7 * wet - 0.35 * on);
	c = mix(c, rk_rgb(0x8F8E66), 0.36 * alga);
	r = mix(0.88, 0.62, wet) + 0.05 * fine;
}
"""

MATERIALS = {
    "face_clay_plaster": Material(
        _recipe(_CLAY_PLASTER, 1.0), 1.86, 0.015, "face", ("hollow_plains",),
        "Intonaco di calce e argilla cotto dal sole, passate di cazzuola e scaglie sulla "
        "paglia", 0.3),
    "face_ochre_daub": Material(
        _recipe(_OCHRE_DAUB, 1.0), 1.86, 0.015, "face", ("cedar_deep",),
        "Terra ocra stesa a mano, segni delle dita, paglia e poco muschio negli incavi", 0.3),
    "face_marsh_lime": Material(
        _recipe(_MARSH_LIME, 1.0), 1.86, 0.015, "face", ("stillmere",),
        "Calce umida a più mani, gonfia e sfogliata, con aloni di alghe", 0.3),
}
