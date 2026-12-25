"""Eight Vales, the terraced mountains: grounds and rocks of the approved board
eight-vales-1-rocce-terreni.jpg (four ground swatches, inclined slate cliff, terrace wall).

Each material is one custom shader node inside a Material Maker graph, on the periodic noise and
Voronoi helpers of family_rock. Blades, leaves and stones are scattered with integer hashes and
drawn one by one, so no stamp repeats inside the tile. Texture top is "up" (v = 0).
"""
from common import Material
import family_rock
from family_ground_dry import _export_is_depth

# `%` of a negative integer is undefined in GLSL: on some drivers the warped noise of family_rock
# breaks at the left border of the tile. Same helpers here, with a wrap that is always positive.
_WRAP = """ivec2 rk_wrap(ivec2 c, ivec2 n) { return c - n * ivec2(floor((vec2(c) + 0.5) / vec2(n))); }"""
_NOISE = "\n".join(_WRAP if line.startswith("ivec2 rk_wrap(") else line
                   for line in family_rock._LIB.split("\n"))


def _custom(g, code, normal_strength):
    """family_rock's shader node (a function rk_mat(uv, h, c, r)) on the safe helpers above."""
    family_rock._custom(g, code, normal_strength)
    model = next(n["shader_model"] for n in g.nodes if "shader_model" in n)
    model["global"] = model["global"].replace(family_rock._LIB, _NOISE)
    if _export_is_depth():  # hand the height map over upside down, or the relief comes out sunk
        for link in g.connections:
            if link["to"] == "Material" and link["to_port"] == 6:
                link["from"] = g.remap(link["from"], [(0.0, 1.0), (1.0, 0.0)])


_VLIB = """
// One blade of grass from its root: returns (position along it 0..1 or -1 outside, side -1..1).
vec2 vl_blade(vec2 p, float ang, float len, float w, float bend) {
	vec2 d = vec2(sin(ang), -cos(ang));
	float t = dot(p, d) / len;
	if (t <= 0.0 || t >= 1.0) return vec2(-1.0, 0.0);
	float x = p.x * -d.y + p.y * d.x - bend * len * t * t;
	float half_w = w * min(1.0, 0.45 + 2.2 * t) * pow(1.0 - t, 0.65);
	float s = x / max(half_w, 1e-6);
	return abs(s) < 1.0 ? vec2(t, s) : vec2(-1.0, 0.0);
}
struct vl_hit { float z; float t; float s; vec3 rnd; vec2 root; };
// A sward: `per` blades in each of n x n cells, leaning with a slow wind field.
void vl_sward(inout vl_hit hit, vec2 uv, int n, int per, float len, float w, float lift, int seed) {
	vec2 p = uv * float(n); ivec2 i = ivec2(floor(p));
	for (int y = -1; y <= 2; y++) for (int x = -2; x <= 2; x++) for (int k = 0; k < per; k++) {
		ivec2 c = i + ivec2(x, y); ivec2 cw = rk_wrap(c, ivec2(n));
		vec3 a = rk_h3(cw, seed + k * 5), b = rk_h3(cw, seed + k * 5 + 1);
		vec2 root = vec2(c) + a.xy;
		float lean = 0.9 * rk_n(root / float(n), ivec2(4), seed + 90) + (a.z - 0.5) * 1.1;
		vec2 h = vl_blade(p - root, lean, len * (0.6 + 0.4 * b.x), w * (0.65 + 0.6 * b.y), (b.z - 0.5) * 0.9 + lean * 0.3);
		if (h.x < 0.0) continue;
		float z = lift + 0.09 * b.y + 0.11 * h.x;
		if (z > hit.z) hit = vl_hit(z, h.x, h.y, vec3(a.z, b.xy), root / float(n));
	}
}
// Fans of long arching blades from one foot, in a share `dens` of the cells.
void vl_fans(inout vl_hit hit, vec2 uv, int n, int blades, float len, float w, float spread, float jit,
		float dens, float lift, int seed) {
	vec2 p = uv * float(n); ivec2 i = ivec2(floor(p));
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 c = i + ivec2(x, y); ivec2 cw = rk_wrap(c, ivec2(n));
		vec3 a = rk_h3(cw, seed);
		if (a.z > dens) continue;
		vec2 root = vec2(c) + 0.5 + (a.xy - 0.5) * jit + vec2(0.0, 0.25);
		vec3 q = rk_h3(cw, seed + 1);
		float size = 0.7 + 0.3 * q.x;
		if (distance(p, root) > len * 1.35) continue;
		for (int k = 0; k < blades; k++) {
			vec3 b = rk_h3(cw, seed + 2 + k);
			float f = (float(k) + b.x) / float(blades) * 2.0 - 1.0;
			vec2 foot = root + vec2(f * 0.05, (b.y - 0.5) * 0.05);
			vec2 h = vl_blade(p - foot, f * spread + (q.y - 0.5) * 0.7, len * size * (0.62 + 0.38 * b.z) * (1.0 - 0.25 * abs(f)),
				w * (0.75 + 0.5 * b.y), f * 0.45 + (b.x - 0.5) * 0.3);
			if (h.x < 0.0) continue;
			float z = lift + 0.10 * b.z + 0.24 * sin(h.x * 2.4);
			if (z > hit.z) hit = vl_hit(z, h.x, h.y, vec3(b.y, b.z, q.z), root / float(n));
		}
	}
}
struct vl_st { float top; float z; float d; float lum; vec3 rnd; };
// Worn stones: rounded polygons with flat facets; each has its rank in the heap, and covers the lower ones whole.
void vl_stones(inout vl_st st, vec2 uv, int n, float rad, float lift, float amp, float cover, int seed) {
	vec2 p = uv * float(n) + vec2(0.37, 0.61) * float(seed % 7); ivec2 i = ivec2(floor(p));
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 c = i + ivec2(x, y); ivec2 cw = rk_wrap(c, ivec2(n));
		vec3 a = rk_h3(cw, seed), b = rk_h3(cw, seed + 1);
		vec2 o = vec2(c) + a.xy;
		float bare = rk_f((o - vec2(0.37, 0.61) * float(seed % 7)) / float(n), ivec2(7), 2, 778);
		if (a.z > cover - 1.1 * smoothstep(0.12, 0.44, bare)) continue;
		vec2 q = p - o;
		float an = b.x * 6.2832, r = rad * (0.62 + 0.38 * b.y);
		if (dot(q, q) > r * r * 1.7) continue;
		q = mat2(vec2(cos(an), sin(an)), vec2(-sin(an), cos(an))) * q;
		q.y *= 1.15 + 0.5 * b.z;
		q /= r;
		float e = length(q) * 0.96;
		for (int k = 0; k < 6; k++) {
			vec3 f = rk_h3(cw, seed + 3 + k);
			float g = (float(k) + 0.7 * f.x) * 1.0472;
			e = max(e, dot(q, vec2(cos(g), sin(g))) / (0.80 + 0.22 * f.y));
		}
		if (e >= 1.0) continue;
		vec3 t = rk_h3(cw, seed + 11);
		float top = sqrt(1.0 - pow(e, 3.2)) + 0.12 * dot(q, t.xy - 0.5);
		// a broken face: a plane cuts one shoulder
		float cut = 1.30 - 0.75 * dot(q, vec2(cos(t.z * 6.28), sin(t.z * 6.28)));
		float z = lift + amp * (0.7 + 0.3 * b.y) * min(top, cut);
		float rank = lift + 0.05 * a.x;
		if (rank > st.top) st = vl_st(rank, z + 0.12 * rank, 1.0 - e, cut < top ? 0.0 : 1.0, vec3(t.z, t.x, a.z / max(cover, 0.01)));
	}
}
// Small round leaves in threes (clover) or pointed leaves in rosettes; returns (z, id, rim).
vec3 vl_leaves(vec2 uv, int n, int petals, float size, float point, int seed) {
	vec2 p = uv * float(n); ivec2 i = ivec2(floor(p));
	vec3 best = vec3(0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 c = i + ivec2(x, y); ivec2 cw = rk_wrap(c, ivec2(n));
		vec3 a = rk_h3(cw, seed), b = rk_h3(cw, seed + 1);
		vec2 q = p - vec2(c) - a.xy;
		for (int k = 0; k < petals; k++) {
			float an = (float(k) + b.x) * 6.2832 / float(petals) + 0.5 * (rk_h3(cw, seed + 2 + k).x - 0.5);
			vec2 d = vec2(cos(an), sin(an));
			float s = size * (0.7 + 0.3 * b.y);
			vec2 l = vec2(dot(q, d) / s - 1.0, dot(q, vec2(-d.y, d.x)) / s * point);
			l.y *= 1.0 + (point - 1.0) * 0.6 * max(l.x, 0.0);
			float e = length(l);
			if (e < 1.0) {
				float z = 0.35 * a.z + 0.65 * (1.0 - e * e * 0.7) - 0.20 * exp(-pow(l.y * 7.0, 2.0));
				if (z > best.x) best = vec3(z, b.z, e);
			}
		}
	}
	return best;
}
struct vl_bk { float dx; float dy; float u; float v; vec3 rnd; vec3 lane; ivec2 id; };
// Lanes of uneven width along x, each cut into uneven blocks; distances in tile units.
vl_bk vl_blocks(vec2 p, int rows, int nmin, int nvar, float jr, float jc, int seed) {
	float yy = p.y * float(rows); int k = int(floor(yy));
	#define VL_R(j) (float(j) + jr * (rk_h3(ivec2(rk_wrap(ivec2(j, 0), ivec2(rows)).x, 0), seed).x - 0.5))
	if (yy < VL_R(k)) k -= 1; else if (yy >= VL_R(k + 1)) k += 1;
	float lo = VL_R(k), hi = VL_R(k + 1);
	int L = rk_wrap(ivec2(k, 0), ivec2(rows)).x;
	vec3 lr = rk_h3(ivec2(L, 3), seed + 1);
	int nb = nmin + int(lr.x * (float(nvar) + 0.99));
	float xx = (p.x + lr.y) * float(nb); int b = int(floor(xx));
	#define VL_C(j) (float(j) + jc * (rk_h3(ivec2(rk_wrap(ivec2(j, 0), ivec2(nb)).x, L), seed + 2).x - 0.5))
	if (xx < VL_C(b)) b -= 1; else if (xx >= VL_C(b + 1)) b += 1;
	float l = VL_C(b), r = VL_C(b + 1);
	ivec2 id = ivec2(rk_wrap(ivec2(b, 0), ivec2(nb)).x, L);
	return vl_bk(min(xx - l, r - xx) / float(nb), min(yy - lo, hi - yy) / float(rows),
		(xx - l) / (r - l), (yy - lo) / (hi - lo), rk_h3(id, seed + 4), lr, id);
}
struct vl_sh { float edge; float edge2; vec3 rnd; vec2 to; };
// Voronoi plates with n cells per tile (stretch them with uneven n); edge = distance to the nearest
// joint, edge2 to the second one, to = pixel minus seed, all in tile units.
vl_sh vl_shards(vec2 uv, ivec2 n, float jitter, int s) {
	vec2 nf = vec2(n), p = uv * nf; ivec2 i = ivec2(floor(p)); vec2 f = fract(p);
	float best = 1e9; vec2 br = vec2(0.0); ivec2 bg = ivec2(0);
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 g = ivec2(x, y);
		vec2 q = vec2(g) + 0.5 + (rk_h3(rk_wrap(i + g, n), s).xy - 0.5) * jitter - f;
		if (dot(q, q) < best) { best = dot(q, q); br = q; bg = g; }
	}
	float e1 = 1e9, e2 = 1e9;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 g = bg + ivec2(x, y);
		vec2 q = vec2(g) + 0.5 + (rk_h3(rk_wrap(i + g, n), s).xy - 0.5) * jitter - f;
		vec2 d = q - br;
		if (dot(d, d) < 1e-5) continue;
		float e = dot(0.5 * (br + q), d) / length(d * nf);
		if (e < e1) { e2 = e1; e1 = e; } else if (e < e2) e2 = e;
	}
	return vl_sh(e1, e2, rk_h3(rk_wrap(i + bg, n), s + 7), -br / nf);
}
float vl_round(vec2 d, float r) { return r - length(max(r - d, 0.0)); }
"""

_GRASS = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float low = rk_f(uv, ivec2(3), 3, 1);
	float brush = rk_f(rk_warp(uv, ivec2(5), 3, 0.03, 4), ivec2(22, 9), 4, 5);
	vec2 ruv = rk_warp(uv, ivec2(9), 2, 0.02, 8);
	vl_hit g = vl_hit(0.0, 0.0, 0.0, vec3(0.5), uv);
	vl_sward(g, uv, 26, 2, 1.55, 0.110, 0.16, 100);
	vl_sward(g, uv, 19, 2, 1.55, 0.100, 0.24, 140);
	vl_hit f = vl_hit(0.0, 0.0, 0.0, vec3(0.5), uv);
	vl_fans(f, uv, 6, 13, 0.92, 0.044, 1.25, 1.0, 0.55, 0.46, 200);
	vl_fans(f, uv, 9, 10, 0.95, 0.055, 1.05, 1.0, 0.50, 0.38, 260);
	bool fan = f.z > g.z;
	// soft painted ground under the blades, sunlit and shaded meadows
	vec3 deep = rk_rgb(0x4C8A32), mid = rk_rgb(0x74AC40), sun = rk_rgb(0xA6CB52);
	float tone = 0.5 + 0.55 * low + 0.25 * brush;
	c = mix(mix(deep, mid, smoothstep(0.1, 0.55, tone)), sun, smoothstep(0.55, 1.05, tone));
	h = 0.12 + 0.07 * brush + 0.05 * low;
	float vio = smoothstep(0.38, 0.50, rk_f(g.root + vec2(0.31, 0.17), ivec2(6, 9), 2, 62) + 0.16 * (g.rnd.x - 0.5));
	vec3 violet = rk_rgb(0x6A58B0);
	if (g.z > 0.0) {
		float lt = 0.5 + 0.55 * rk_f(g.root, ivec2(3), 3, 1) + 0.55 * (g.rnd.y - 0.5);
		vec3 b = mix(mix(deep, mid, smoothstep(0.1, 0.55, lt)), sun, smoothstep(0.5, 1.0, lt));
		b *= 0.88 + 0.20 * g.t;
		b = mix(b, violet * (0.75 + 0.45 * g.rnd.z), vio * 0.92);
		c = mix(c, b, 0.85) * (1.0 - 0.10 * abs(g.s));
		h = g.z + 0.03 * (1.0 - g.s * g.s);
	} else c = mix(c, violet * 0.8, vio);
	// clover and leafy patches, close to the ground
	float cm = rk_f(ruv, ivec2(4), 3, 70);
	if (cm > 0.30) {
		vec3 lf = vl_leaves(uv, 17, 3, 0.28, 1.0, 300);
		c = mix(c, rk_rgb(0x2F6A2C), 0.55 * smoothstep(0.30, 0.36, cm));
		if (lf.x > 0.0) {
			c = mix(rk_rgb(0x3B8436), rk_rgb(0x67AC4A), lf.y) * (0.72 + 0.40 * lf.x);
			h = 0.42 + 0.20 * lf.x;
		}
	}
	if (fan) {
		vec3 b = mix(rk_rgb(0x5E9C36), rk_rgb(0xB6CE5C), clamp(0.15 + 0.55 * f.rnd.z + 0.4 * (f.rnd.x - 0.3), 0.0, 1.0));
		b *= 0.80 + 0.30 * smoothstep(0.0, 0.7, f.t);
		b *= 1.0 - 0.13 * step(0.0, f.s);
		c = b; h = f.z + 0.06 * (1.0 - f.s * f.s);
	}
	// flowers in loose drifts: yellow strokes, a few white daisies
	float fm = rk_f(ruv, ivec2(5), 2, 80);
	vec2 q = uv * 40.0; ivec2 i = ivec2(floor(q));
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 cw = rk_wrap(i + ivec2(x, y), ivec2(40));
		vec3 a = rk_h3(cw, 400), b = rk_h3(cw, 401);
		if (a.z > 0.50 * smoothstep(0.02, 0.35, fm) + 0.015) continue;
		vec2 d = q - vec2(i + ivec2(x, y)) - a.xy;
		bool white = b.x > 0.80;
		float an = atan(d.y, d.x);
		float e = length(d * vec2(1.0, 1.35)) / ((white ? 0.52 : 0.36) * (0.8 + 0.2 * cos(an * 5.0 + b.y * 6.0)));
		if (e < 1.0) {
			c = white ? (e < 0.35 ? rk_rgb(0xE8B83C) : rk_rgb(0xF4F0DC)) : mix(rk_rgb(0xF0CE50), rk_rgb(0xE0A838), e * b.z);
			h = max(h, 0.68) + 0.10 * (1.0 - e * e);
		}
	}
	c *= GAIN;
	r = 0.86 + 0.08 * brush;
}
"""

_PADDY = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 w = rk_warp(uv, ivec2(3), 4, 0.05, 1);
	float land = rk_f(w * vec2(1.0, 1.0), ivec2(3, 6), 3, 14) + 0.16 * rk_f(uv, ivec2(14, 22), 3, 12) - 0.045;
	float mud = smoothstep(-0.02, 0.03, land);
	float grain = rk_f(uv, ivec2(60), 3, 20);
	float smear = rk_f(rk_warp(uv, ivec2(4), 3, 0.05, 21), ivec2(7, 26), 4, 22);
	// water: teal glaze with pale curling streaks along the flow
	float flow = rk_f(rk_warp(uv, ivec2(3), 3, 0.10, 30), ivec2(2, 6), 3, 31);
	float line = 1.0 - smoothstep(0.0, 0.16, abs(fract(flow * 6.0) - 0.5));
	line *= smoothstep(-0.10, 0.35, rk_f(uv, ivec2(5, 8), 3, 33));
	vec3 water = mix(rk_rgb(0x4A94A4), rk_rgb(0x68ACB4), smoothstep(-0.45, 0.45, flow));
	water = mix(water, rk_rgb(0x4A8478), 0.55 * smoothstep(-0.14, 0.0, land));
	water = mix(water, rk_rgb(0xACCFCC), 0.62 * line);
	float shore = smoothstep(-0.05, -0.025, land) * (1.0 - smoothstep(-0.02, 0.0, land));
	water = mix(water, rk_rgb(0xBFD6CC), 0.35 * shore * smoothstep(-0.1, 0.3, smear));
	// silt: brown strokes, dark wet edge, algae and young moss
	vec3 silt = mix(rk_rgb(0x84704A), rk_rgb(0xA99468), smoothstep(-0.5, 0.5, smear));
	silt = mix(silt, rk_rgb(0x59412C), 0.6 * (1.0 - smoothstep(0.02, 0.10, land)));
	silt *= 1.0 + 0.10 * grain;
	float moss = smoothstep(-0.05, 0.12, rk_f(w + 0.37, ivec2(5, 9), 3, 40) + 0.12 * grain);
	silt = mix(silt, mix(rk_rgb(0x5E7C32), rk_rgb(0x86A044), 0.5 + 0.5 * smear), 0.75 * moss);
	c = mix(water, silt, mud);
	float hw = 0.22, hm = 0.25 + 0.30 * smoothstep(0.0, 0.5, land) + 0.05 * smear + 0.03 * grain + 0.05 * moss;
	h = mix(hw, hm, mud);
	r = mix(0.10, mix(0.45, 0.88, smoothstep(0.0, 0.16, land)), mud);
	// seedlings planted by hand: loose rows, one clump per hole
	vec2 p = uv * vec2(6.0, 7.0); ivec2 i = ivec2(floor(p));
	vl_hit f = vl_hit(0.0, 0.0, 0.0, vec3(0.5), uv);
	for (int y = -1; y <= 1; y++) for (int x = -2; x <= 1; x++) {
		ivec2 g = i + ivec2(x, y); ivec2 cw = rk_wrap(g, ivec2(6, 7));
		vec3 a = rk_h3(cw, 500), q = rk_h3(cw, 501);
		if (a.z > 0.93) continue;
		vec2 root = vec2(g) + vec2(0.5 + 0.5 * float(cw.y & 1) * 0.6, 0.72) + (a.xy - 0.5) * vec2(0.40, 0.40);
		vec2 d = (p - root) * vec2(1.0, 1.7);
		float e = length(d);
		float foot = smoothstep(0.20, 0.05, e + 0.03 * smear);
		vec3 wet = mix(rk_rgb(0x2F6A66), rk_rgb(0x5A4028), max(mud, step(0.6, q.z)));
		c = mix(c, wet, 0.75 * foot);
		h = max(h, mix(h, 0.34, foot * step(0.6, q.z)));
		float ring = (1.0 - smoothstep(0.0, 0.028, abs(e - 0.21 - 0.05 * q.x))) * smoothstep(-0.1, 0.4, d.y / max(e, 0.01) + smear);
		c = mix(c, rk_rgb(0xD4E4DC), 0.7 * ring * (1.0 - mud));
		for (int k = 0; k < 9; k++) {
			vec3 b = rk_h3(cw, 510 + k);
			float s = (float(k) + b.x) / 9.0 * 2.0 - 1.0;
			vec2 b1 = vl_blade(p - root - vec2(s * 0.085, 0.05 * (b.y - 0.5)), s * 0.27 + (q.y - 0.5) * 0.40,
				(0.66 + 0.22 * q.x) * (0.62 + 0.38 * b.z) * (1.0 - 0.25 * abs(s)), 0.050, s * 0.16);
			if (b1.x < 0.0) continue;
			float z = 0.46 + 0.10 * b.z + 0.26 * b1.x;
			if (z > f.z) f = vl_hit(z, b1.x, b1.y, b, root);
		}
	}
	if (f.z > 0.0) {
		c = mix(rk_rgb(0x4E9A2E), rk_rgb(0x9CD04A), clamp(f.rnd.z * 0.6 + 0.4 * f.t, 0.0, 1.0));
		c *= (0.74 + 0.34 * smoothstep(0.0, 0.5, f.t)) * (1.0 - 0.16 * step(0.0, f.s));
		h = f.z + 0.07 * (1.0 - f.s * f.s);
		r = 0.6;
	}
	c *= GAIN;
}
"""

_GRAVEL = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(120), 3, 1), low = rk_f(uv, ivec2(4), 3, 2);
	float mid = rk_f(uv, ivec2(18), 4, 3);
	c = mix(rk_rgb(0xCCA878), rk_rgb(0xEACBA0), smoothstep(-0.5, 0.5, low * 0.7 + mid * 0.6));
	c *= 1.0 + 0.16 * grain;
	h = 0.10 + 0.05 * low + 0.03 * mid + 0.012 * grain;
	vl_st s = vl_st(0.0, 0.0, 0.0, 1.0, vec3(0.0));
	vl_stones(s, uv, 34, 0.46, 0.10, 0.12, 0.62, 100);
	vl_stones(s, uv, 23, 0.66, 0.12, 0.20, 1.0, 120);
	vl_stones(s, uv, 23, 0.62, 0.13, 0.22, 1.0, 131);
	vl_stones(s, uv, 17, 0.66, 0.14, 0.28, 1.0, 141);
	vl_stones(s, uv, 13, 0.64, 0.16, 0.38, 0.70, 163);
	vl_stones(s, uv, 7, 0.50, 0.18, 0.58, 0.50, 187);
	if (s.z > h) {
		vec3 k = rk_pick(s.rnd.x, rk_rgb(0x74868E), rk_rgb(0x8F9B96), rk_rgb(0x7F9096), rk_rgb(0xA2A496), rk_rgb(0x647A88));
		if (s.rnd.y > 0.86) k = rk_rgb(0xA3947E);
		k *= 0.86 + 0.28 * s.rnd.z;
		k = mix(k, rk_rgb(0xA79E8C), 0.35 * smoothstep(0.1, 0.5, mid + 0.4 * low));
		k *= mix(0.80, 1.0, s.lum);                    // the broken shoulder is a darker facet
		k *= mix(0.74, 1.0, smoothstep(0.0, 0.12, s.d));
		k += 0.05 * smoothstep(0.25, 0.6, s.d) * s.lum;
		c = k * (1.0 + 0.09 * grain + 0.10 * mid);
		h = s.z + 0.012 * grain + 0.02 * mid;
	} else {
		// sand darkens where it runs under the stones
		c *= 0.94;
	}
	float gm = rk_f(rk_warp(uv, ivec2(8), 2, 0.02, 50), ivec2(6), 2, 51);
	if (gm > 0.44) {
		vec3 lf = vl_leaves(uv, 21, 5, 0.33, 2.3, 300);
		if (lf.x > 0.0) {
			c = mix(rk_rgb(0x5E9238), rk_rgb(0x9CBE50), lf.y) * (0.66 + 0.45 * lf.x);
			h = max(h, 0.50) + 0.20 * lf.x;
		}
	}
	c *= GAIN;
	r = 0.80 + 0.10 * grain;
}
"""

_SLAB = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 w = rk_warp(uv, ivec2(4), 3, 0.040, 1);
	w = rk_warp(w, ivec2(19), 4, 0.006, 2);
	vl_sh a = vl_shards(w, ivec2(3, 4), 1.0, 11);
	vl_sh b = vl_shards(w + 0.13, ivec2(5, 6), 1.0, 23);
	float grain = rk_f(uv, ivec2(110), 3, 5), mid = rk_f(uv, ivec2(9), 5, 6);
	// broad brush strokes, their direction changes from slab to slab
	vec2 bs = a.rnd.x < 0.5 ? vec2(uv.x + uv.y, uv.y) : vec2(uv.x, uv.y + uv.x);
	bs = rk_warp(bs, ivec2(3), 2, 0.03, 7);
	float brush = rk_f(bs, ivec2(4, 22), 4, 8);
	float wide = rk_f(uv, ivec2(5), 3, 9);
	float wd = 0.0008 + 0.010 * smoothstep(-0.05, 0.50, wide);
	float junction = smoothstep(0.050, 0.010, a.edge2) * smoothstep(-0.25, 0.3, wide);
	wd += 0.010 * junction;
	float gap = 1.0 - smoothstep(wd * 0.5, wd, a.edge);
	// secondary fractures run in from a joint and die out inside the slab
	float fade = smoothstep(0.20, 0.02, a.edge) * smoothstep(0.02, 0.20, rk_f(uv, ivec2(6), 2, 12));
	float hair = 1.0 - smoothstep(0.0006, 0.0010 + 0.0050 * fade, b.edge); hair *= step(0.05, fade);
	float hair_b = (1.0 - smoothstep(0.0, 0.022, b.edge)) * fade;
	// a flaked layer: one shallow step with a soft painted lip on some slabs
	float fl = rk_f(rk_warp(uv, ivec2(5), 3, 0.05, 13), ivec2(3, 4), 2, 14) + 0.25 * (a.rnd.y - 0.6);
	float flake = smoothstep(0.10, 0.17, fl);
	h = 0.60 + 0.24 * (a.rnd.x - 0.5) + 1.5 * dot(a.to, a.rnd.yz - 0.5) + 0.05 * flake;
	h += 0.035 * brush + 0.05 * mid + 0.008 * grain + 0.10 * wide;
	h -= 0.13 * (1.0 - smoothstep(0.0, 0.030, a.edge)) + 0.06 * hair + 0.05 * hair_b;
	h = mix(h, 0.22 + 0.05 * mid, gap);
	c = mix(rk_rgb(0x7C909E), rk_rgb(0x91A0A6), a.rnd.z);
	c *= 1.0 + 0.10 * brush + 0.06 * mid + 0.04 * grain + 0.05 * (flake - 0.5) + 0.10 * wide;
	float tan_m = smoothstep(-0.02, 0.26, rk_f(uv + 0.21, ivec2(2, 3), 3, 15) + 0.34 * brush + 0.10 * (a.rnd.y - 0.5));
	c = mix(c, rk_rgb(0xBFAD94) * (1.0 + 0.10 * brush), 0.75 * tan_m);
	// worn pale rim beside the crack, sepia-violet inside
	c = mix(c, rk_rgb(0xBCC6C6), 0.40 * smoothstep(wd, wd + 0.003, a.edge) * (1.0 - smoothstep(wd + 0.003, wd + 0.012, a.edge)) * smoothstep(-0.2, 0.3, mid));
	c = mix(c, c * vec3(0.80, 0.80, 0.86), 0.7 * hair_b);
	c = mix(c, rk_rgb(0x55586A), 0.8 * hair);
	c = mix(c, rk_rgb(0x514A54), gap);
	r = 0.74 + 0.10 * brush + 0.06 * grain;
	// moss and grass creeping out of the junctions
	float mn = rk_f(uv, ivec2(6), 2, 16);
	float mm = smoothstep(0.05, 0.35, mn + 0.35 * junction);
	float md = 0.018 * mm - a.edge + 0.050 * rk_f(uv, ivec2(22, 30), 4, 17) * smoothstep(0.0, 0.2, mm);
	float ms = smoothstep(0.0, 0.005, md) * step(0.03, mm);
	if (ms > 0.0) {
		float t = rk_f(uv, ivec2(60, 44), 3, 18);
		c = mix(c, mix(rk_rgb(0x6E7A34), rk_rgb(0xB4B84A), 0.5 + 0.8 * t), 0.9 * ms);
		h = mix(h, max(h, 0.42) + 0.10 * smoothstep(0.0, 0.03, md) + 0.05 * t, ms);
		r = mix(r, 0.95, ms);
	}
	c *= GAIN;
}
"""

_CLIFF = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 w = rk_warp(uv, ivec2(3), 2, 0.018, 1);
	w = rk_warp(w, ivec2(16), 4, 0.004, 2);
	// beds dip to the lower left: plates stretch along x + y = const (and the tile still repeats)
	vec2 p = vec2(w.y, w.x + w.y);
	vl_sh a = vl_shards(p, ivec2(2, 6), 0.95, 13);
	vl_sh b = vl_shards(p + vec2(0.17, 0.05), ivec2(4, 13), 0.95, 31);
	float split = step(0.45, a.rnd.y);                   // half of the plates part into splinters
	float grain = rk_f(uv, ivec2(120), 3, 5), mid = rk_f(uv, ivec2(8), 5, 6);
	float brush = rk_f(rk_warp(p, ivec2(4), 2, 0.012, 7), ivec2(5, 30), 4, 8);
	// every plate is folded once: a lit face and a darker flank
	vec2 dir = normalize(vec2((a.rnd.x - 0.5) * 0.6, 1.0));
	float fa = dot(a.to, dir) - 0.030 * (a.rnd.z - 0.2) + 0.004 * mid;
	float flank = smoothstep(0.0, 0.004, fa);
	vec2 dirb = normalize(vec2((b.rnd.x - 0.5) * 0.9, 1.0));
	float fb = dot(b.to, dirb) - 0.016 * (b.rnd.z - 0.1);
	float flankb = smoothstep(0.0, 0.003, fb) * split;
	float depth = 0.50 + 0.62 * (a.rnd.z - 0.5) + 0.34 * (b.rnd.x - 0.5) * split;
	h = depth - 3.2 * max(fa, 0.0) - 4.0 * max(fb, 0.0) * split + 0.9 * dot(a.to, a.rnd.yx - 0.5);
	h += 0.045 * brush + 0.045 * mid + 0.01 * grain;
	h -= 0.13 * (1.0 - smoothstep(0.0, 0.014, a.edge)) + 0.08 * split * (1.0 - smoothstep(0.0, 0.008, b.edge));
	float gap = 1.0 - smoothstep(0.0012, 0.0050, a.edge);
	float gapb = split * (1.0 - smoothstep(0.0006, 0.0028, b.edge));
	h = mix(h, 0.05, 0.8 * gap); h -= 0.10 * gapb;
	h = 0.04 + 0.96 * smoothstep(-0.25, 1.15, h);
	float t = split > 0.5 ? fract(b.rnd.z * 0.7 + a.rnd.z * 0.5) : a.rnd.x;
	c = rk_pick(t, rk_rgb(0x5E6D78), rk_rgb(0x84908F), rk_rgb(0x6A7880), rk_rgb(0x9A9E92), rk_rgb(0x74827F));
	float shade = max(flank, 0.8 * flankb);
	c *= mix(vec3(1.0), vec3(0.68, 0.70, 0.76), shade);
	c *= 0.86 + 0.30 * smoothstep(0.2, 0.8, depth);
	c *= 1.0 + 0.22 * brush + 0.12 * mid + 0.05 * grain;
	// violet shadow on some flanks, ochre stain on the proud faces
	float pick = split > 0.5 ? b.rnd.y : a.rnd.y * 2.0;
	float back = shade * step(0.66, pick) * smoothstep(-0.5, 0.0, brush + 0.4 * mid + 0.2);
	c = mix(c, rk_rgb(0x4A4690) * (1.0 + 0.25 * brush), 0.70 * back);
	float och = smoothstep(0.06, 0.42, rk_f(uv + 0.4, ivec2(3), 3, 15) + 0.40 * brush);
	c = mix(c, rk_rgb(0xA8947A), 0.50 * och * (1.0 - shade));
	float rim = smoothstep(0.004, 0.007, a.edge) * (1.0 - smoothstep(0.007, 0.016, a.edge));
	rim = max(rim, (1.0 - smoothstep(0.0, 0.005, abs(fa))) * 0.8) * smoothstep(-0.3, 0.2, mid);
	c = mix(c, rk_rgb(0xBEBCAC), 0.45 * rim * (1.0 - 0.7 * back));
	c = mix(c, rk_rgb(0x2E2A34), max(gap, 0.8 * gapb));
	r = 0.76 + 0.10 * brush + 0.05 * grain;
	c *= GAIN;
}
"""

_WALL = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 w = rk_warp(uv, ivec2(4, 5), 3, 0.030, 1);
	w = rk_warp(w, ivec2(20), 3, 0.004, 2);
	vl_bk a = vl_blocks(w, 8, 4, 3, 0.75, 0.70, 11);
	vec2 d = vec2(a.dx, a.dy);
	vec3 id = a.rnd;
	// some stones are pairs of thin ones, some courses hold a pair side by side
	float hgt = a.dy / max(min(a.v, 1.0 - a.v), 1e-4), len = a.dx / max(min(a.u, 1.0 - a.u), 1e-4);
	if (a.rnd.y > 0.62) {
		float cut = 0.36 + 0.28 * a.rnd.x + 0.10 * (a.u - 0.5) * (a.rnd.z - 0.5);
		d.y = min(d.y, abs(a.v - cut) * hgt);
		id = rk_h3(a.id, a.v < cut ? 71 : 72);
	} else if (a.rnd.y < 0.12) {
		float cut = 0.40 + 0.2 * a.rnd.x + 0.16 * (a.v - 0.5);
		d.x = min(d.x, abs(a.u - cut) * len);
		id = rk_h3(a.id, a.u < cut ? 73 : 74);
	}
	float e = vl_round(d, 0.020 + 0.016 * id.x);
	float grain = rk_f(uv, ivec2(110), 3, 5), mid = rk_f(uv, ivec2(12), 5, 6);
	float brush = rk_f(rk_warp(uv, ivec2(6), 2, 0.02, 7), ivec2(10, 26), 4, 8);
	// one broken shoulder per stone
	vec2 fd = normalize(id.zx - 0.5 + 0.01);
	float facet = max(0.0, dot(vec2(a.u, a.v) - 0.5, fd) - 0.10 - 0.25 * id.y + 0.05 * mid);
	float gap = 1.0 - smoothstep(0.0015, 0.0055, e + 0.002 * mid);
	float body = sqrt(clamp((e - 0.002) / 0.022, 0.0, 1.0));
	h = 0.20 + (0.38 + 0.34 * id.z) * body + 0.18 * (a.u - 0.5) * (id.x - 0.5) - 0.55 * facet * body + 0.035 * mid + 0.03 * brush + 0.01 * grain;
	h = mix(h, 0.07 + 0.04 * mid, gap);
	c = rk_pick(id.x, rk_rgb(0x586872), rk_rgb(0x64757C), rk_rgb(0x5A6B78), rk_rgb(0x6F7A78), rk_rgb(0x516270));
	if (id.y > 0.88) c = rk_rgb(0x7D6C5C);
	if (id.y < 0.09) c = rk_rgb(0x565684);
	c *= 0.86 + 0.30 * id.z;
	c *= 1.0 + 0.18 * brush + 0.12 * mid + 0.06 * grain - 0.22 * smoothstep(0.0, 0.03, facet);
	c = mix(c, rk_rgb(0x8E8874), 0.40 * smoothstep(0.14, 0.45, mid * 0.6 + rk_f(uv, ivec2(4), 3, 15)));
	c = mix(c, rk_rgb(0xA4AAA6), 0.35 * smoothstep(0.012, 0.02, e) * (1.0 - smoothstep(0.02, 0.034, e)) * smoothstep(-0.2, 0.3, brush));
	c = mix(c, rk_rgb(0x2E2A36), gap);
	r = 0.78 + 0.10 * brush;
	float mm = smoothstep(0.05, 0.40, rk_f(uv, ivec2(6, 7), 3, 16) + 0.10 * mid);
	float ms = smoothstep(0.0, 0.006, mm * 0.008 - e + 0.016 * rk_f(uv, ivec2(30), 4, 17) * mm) * step(0.02, mm);
	if (ms > 0.0) {
		float t = rk_f(uv, ivec2(70), 3, 18);
		c = mix(c, mix(rk_rgb(0x4C6A2C), rk_rgb(0x8CA244), 0.5 + 0.8 * t), ms);
		h = mix(h, max(h, 0.40) + 0.08 * t, ms);
		r = mix(r, 0.95, ms);
	}
	c *= GAIN;
}
"""


def _recipe(code, strength, gain=(1.0, 1.0, 1.0)):
    """`gain` brings the mean colour of the lit sheet onto the board swatch."""
    def recipe(g):
        _custom(g, _VLIB + code.replace("GAIN", "vec3(%.3f, %.3f, %.3f)" % gain), strength)
    return recipe


MATERIALS = {
    "vales_meadow": Material(
        _recipe(_GRASS, 0.25, (1.13, 1.2, 1.17)), 3.0, 0.10, "land_vales", ("eight_vales",),
        "Prato alto delle terrazze: ciuffi arcuati, trifoglio, fiori gialli e bianchi, chiazze viola", 0.22),
    "vales_paddy": Material(
        _recipe(_PADDY, 0.40, (1.0, 1.06, 0.97)), 3.0, 0.12, "land_vales", ("eight_vales",),
        "Risaia allagata: acqua turchese, lingue di limo, piantine di riso in file irregolari", 0.35),
    "vales_gravel": Material(
        _recipe(_GRAVEL, 0.75, (1.03, 1.12, 1.0)), 3.0, 0.16, "land_vales", ("eight_vales",),
        "Ghiaia di torrente grigio-azzurra su sabbia ocra, con germogli", 0.45),
    "vales_slab": Material(
        _recipe(_SLAB, 0.6, (1, 1.04, 0.96)), 4.0, 0.12, "land_vales", ("eight_vales",),
        "Lastrone di roccia grigio-azzurra a grandi placche, muschio nelle fessure", 0.45),
    "vales_cliff": Material(
        _recipe(_CLIFF, 0.7, (1, 1.06, 0.97)), 4.0, 0.30, "land_vales", ("eight_vales",),
        "Parete di ardesia a lastre inclinate, con ombre viola e macchie ocra", 0.50),
    "vales_terrace_wall": Material(
        _recipe(_WALL, 0.6, (0.85, 0.92, 0.93)), 2.4, 0.14, "land_vales", ("eight_vales",),
        "Muro di terrazza a secco in blocchi squadrati grigio-azzurri", 0.50),
}
