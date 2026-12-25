"""Natural rock and covers of the 3D library.

Each material is one Material Maker custom shader node (it opens and edits in the GUI) with three
outputs: height, colour, roughness. All the patterns are periodic on the tile and hashed from
fixed integers, so the recipes are deterministic. Colours are written as sRGB.
"""
from common import Material

# Shared GLSL: periodic hash, noise, fbm and Voronoi with true distance to the border.
_LIB = """
vec3 rk_h3(ivec2 c, int s) {
	uvec3 v = uvec3(uint(c.x + 4096), uint(c.y + 4096), uint(s + 17));
	v = v * 1664525u + 1013904223u;
	v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
	v ^= v >> 16u;
	v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
	return vec3(v >> 8u) / 16777215.0;
}
ivec2 rk_wrap(ivec2 c, ivec2 n) { return c - n * ivec2(floor((vec2(c) + 0.5) / vec2(n))); }
// value noise in -1..1 with f cells across the tile
float rk_n(vec2 uv, ivec2 f, int s) {
	vec2 p = uv * vec2(f);
	ivec2 i = ivec2(floor(p));
	vec2 t = fract(p);
	t = t * t * (3.0 - 2.0 * t);
	float a = rk_h3(rk_wrap(i, f), s).x, b = rk_h3(rk_wrap(i + ivec2(1, 0), f), s).x;
	float c = rk_h3(rk_wrap(i + ivec2(0, 1), f), s).x, d = rk_h3(rk_wrap(i + ivec2(1, 1), f), s).x;
	return mix(mix(a, b, t.x), mix(c, d, t.x), t.y) * 2.0 - 1.0;
}
float rk_f(vec2 uv, ivec2 f, int oct, int s) {
	float sum = 0.0, a = 0.5, norm = 0.0;
	for (int i = 0; i < oct; i++) {
		sum += a * rk_n(uv, f, s + i * 31);
		norm += a; a *= 0.55; f *= 2;
	}
	return sum / norm;
}
vec2 rk_warp(vec2 uv, ivec2 f, int oct, float amp, int s) {
	return uv + amp * vec2(rk_f(uv, f, oct, s), rk_f(uv, f, oct, s + 101));
}
struct rk_cell { float edge; float f1; vec3 rnd; vec2 to; };
// edge: distance to the border, f1: to the seed, both in cell units; to: pixel minus seed
rk_cell rk_vor(vec2 uv, ivec2 n, float jitter, int s) {
	vec2 p = uv * vec2(n);
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	float best = 1e9; vec2 br = vec2(0.0); ivec2 bg = ivec2(0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 g = ivec2(x, y);
		vec2 o = 0.5 + (rk_h3(rk_wrap(i + g, n), s).xy - 0.5) * jitter;
		vec2 r = vec2(g) + o - f;
		float d = dot(r, r);
		if (d < best) { best = d; br = r; bg = g; }
	}
	float edge = 1e9;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 g = bg + ivec2(x, y);
		vec2 o = 0.5 + (rk_h3(rk_wrap(i + g, n), s).xy - 0.5) * jitter;
		vec2 r = vec2(g) + o - f;
		vec2 d = r - br;
		if (dot(d, d) > 1e-5) edge = min(edge, dot(0.5 * (br + r), normalize(d)));
	}
	return rk_cell(edge, sqrt(best), rk_h3(rk_wrap(i + bg, n), s + 7), -br);
}
// Voronoi with straight sides on slanted rows: the rows climb r rows over one tile
rk_cell rk_slab(vec2 uv, ivec2 n, int r, float jitter, int s) {
	vec2 p = vec2(uv.x * float(n.x), uv.y * float(n.y) + uv.x * float(r));
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	float best = 1e9; vec2 br = vec2(0.0); ivec2 bg = ivec2(0); ivec2 id = ivec2(0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 c = i + ivec2(x, y);
		c.y -= r * int(floor(float(c.x) / float(n.x)));
		c = rk_wrap(c, n);
		vec2 d = vec2(float(x), float(y)) + 0.5 + (rk_h3(c, s).xy - 0.5) * jitter - f;
		if (dot(d, d) < best) { best = dot(d, d); br = d; bg = ivec2(x, y); id = c; }
	}
	float edge = 1e9;
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 c = i + bg + ivec2(x, y);
		c.y -= r * int(floor(float(c.x) / float(n.x)));
		c = rk_wrap(c, n);
		vec2 d = vec2(bg + ivec2(x, y)) + 0.5 + (rk_h3(c, s).xy - 0.5) * jitter - f;
		if (dot(d - br, d - br) > 1e-5) edge = min(edge, dot(0.5 * (br + d), normalize(d - br)));
	}
	return rk_cell(edge, sqrt(best), rk_h3(id, s + 7), -br);
}
vec3 rk_pick(float t, vec3 a, vec3 b, vec3 c, vec3 d, vec3 e) {
	return t < 0.2 ? a : (t < 0.4 ? b : (t < 0.6 ? c : (t < 0.8 ? d : e)));
}
vec3 rk_rgb(int hex) { return vec3(float((hex >> 16) & 255), float((hex >> 8) & 255), float(hex & 255)) / 255.0; }
"""


def _custom(g, code, normal_strength):
    """One shader node from a GLSL function rk_mat(uv, h, c, r) wired into the material output."""
    node = g.node("shader")
    glsl = _LIB + code + """
float rk_out_h(vec2 uv) { float h; vec3 c; float r; rk_mat(fract(uv), h, c, r); return clamp(h, 0.03, 1.0); }
vec3 rk_out_c(vec2 uv) { float h; vec3 c; float r; rk_mat(fract(uv), h, c, r); return clamp(c, 0.0, 1.0); }
float rk_out_r(vec2 uv) { float h; vec3 c; float r; rk_mat(fract(uv), h, c, r); return clamp(r, 0.0, 1.0); }
"""
    g.nodes[-1]["shader_model"] = {
        "name": "rock", "code": "", "global": glsl, "instance": "", "inputs": [], "parameters": [],
        "outputs": [{"f": "rk_out_h($uv)", "type": "f"},
                    {"rgb": "rk_out_c($uv)", "type": "rgb"},
                    {"f": "rk_out_r($uv)", "type": "f"}],
    }
    height = g.remap(node, [(0.0, 0.0), (1.0, 1.0)], 0)
    rough = g.remap(node, [(0.0, 0.0), (1.0, 1.0)], 2)
    g.material(node, height, roughness=rough, normal_strength=normal_strength, depth_scale=0.5)
    # the colour comes from port 1 of the shader node
    for link in g.connections:
        if link["from"] == node and link["to"] == "Material" and link["to_port"] == 0:
            link["from_port"] = 1


_SANDSTONE = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	// Beds: every bed top is its own wavy line and the later beds cut the earlier ones, so the
	// layers swell, thin out and end instead of running as parallel stripes.
	const int N = 9;
	vec2 q = rk_warp(uv, ivec2(5), 5, 0.012, 3);
	float y = q.y + 0.050 * rk_f(uv, ivec2(2, 2), 3, 9) + 0.010 * rk_f(uv, ivec2(24, 12), 3, 12);
	float yy = fract(y) * float(N);
	int k = int(floor(yy)) + 3;
	float lo = 0.0, hi = 1e9;
	for (int i = 0; i < 8; i++) {
		int l = (k + 2 * N) % N;
		float top = float(k) + 1.5 * (rk_h3(ivec2(l, 0), 21).x - 0.5) + 0.62 * rk_f(vec2(q.x, 0.13 * float(l)), ivec2(3, 8), 4, 22)
			+ 0.22 * (rk_h3(ivec2(int(floor(q.x * 7.0 + 0.6 * uv.y)) % 7, l), 23).x - 0.5);
		if (top <= yy) { lo = top; break; }
		hi = min(hi, top);
		k -= 1;
	}
	int L = (k + 2 * N) % N;
	vec3 lr = rk_h3(ivec2(L, 3), 33);
	float thick = max(hi - lo, 0.05);
	float a = (yy - lo) / thick;                       // 0 top of the ledge, 1 its foot
	// vertical joints that split the layer into blocks of different depth
	int nb = 2 + int(lr.x * 5.0);
	float x = fract(q.x + lr.y + (a - 0.5) * 0.09 * (lr.z - 0.5) + 0.030 * rk_f(uv, ivec2(14), 4, 40)) * float(nb);
	int b = int(floor(x));
	float jl = float(b) + 0.6 * (rk_h3(ivec2(b % nb, L), 51).x - 0.5);
	if (x < jl) { b -= 1; jl = float(b) + 0.6 * (rk_h3(ivec2((b + nb) % nb, L), 51).x - 0.5); }
	float jr = float(b + 1) + 0.6 * (rk_h3(ivec2((b + 1) % nb, L), 51).x - 0.5);
	if (x >= jr) { b += 1; jl = jr; jr = float(b + 1) + 0.6 * (rk_h3(ivec2((b + 1) % nb, L), 51).x - 0.5); }
	vec3 br = rk_h3(ivec2((b + nb) % nb, L), 61);
	float jopen = smoothstep(-0.10, 0.20, rk_f(uv, ivec2(6, 9), 3, 41));
	float dj = min(x - jl, jr - x) / float(nb);        // tile units
	float dt = a * thick / float(N), db = (1.0 - a) * thick / float(N);
	// a bed stands out in one place and is eaten back in another; buttresses cross all the beds
	float butt = rk_f(rk_warp(uv, ivec2(4), 3, 0.05, 63), ivec2(4, 2), 4, 64);
	float prot = 0.34 + 0.34 * lr.z + 0.42 * (br.x - 0.5) + 0.55 * butt;
	float bevel = sqrt(clamp(dt / 0.030, 0.0, 1.0)) * smoothstep(0.0, 0.008, db);
	float joint = mix(1.0, sqrt(clamp(dj / (0.012 + 0.04 * br.z), 0.0, 1.0)), jopen);
	float chunk = rk_f(q, ivec2(9, 14), 5, 70) - 0.5 * (1.0 - abs(rk_f(q, ivec2(6, 9), 4, 71)) * 2.0) * 0.4;
	rk_cell chip = rk_vor(rk_warp(uv, ivec2(12), 3, 0.02, 80), ivec2(14, 22), 0.9, 81);
	float facet = dot(chip.to, chip.rnd.xy - 0.5);
	// thin laminae only in some places, at an angle to the bed
	float lam = sin((a * thick * (2.0 + 4.0 * lr.y) + (lr.x - 0.5) * 2.0 * a + 0.6 * rk_f(uv, ivec2(5, 3), 4, 90)) * 6.2832)
		* smoothstep(-0.05, 0.30, rk_f(uv, ivec2(5, 6), 3, 91) + 0.3 * (lr.y - 0.5));
	float grain = rk_f(uv, ivec2(150), 3, 95);
	float pit = smoothstep(0.30, 0.05, rk_vor(rk_warp(uv, ivec2(30), 2, 0.008, 97), ivec2(46), 1.0, 98).f1)
		* smoothstep(0.1, 0.45, rk_f(uv, ivec2(6), 3, 99));
	h = 0.12 + (prot * (0.35 + 0.65 * bevel) * (0.45 + 0.55 * joint) - 0.1) * 0.95
		+ 0.17 * chunk + 0.14 * facet * bevel + 0.014 * lam + 0.02 * grain - 0.07 * pit
		+ 0.07 * (br.y - 0.5) * (x - jl - 0.5) * jopen - 0.05 * a;
	float tone = fract(lr.x * 7.13 + float(L) * 0.381);
	float along = smoothstep(-0.12, 0.18, rk_f(uv, ivec2(4, 5), 4, 105));
	c = rk_pick(tone, rk_rgb(0xC0905A), rk_rgb(0x9C5F40), rk_rgb(0xD1AE7C), rk_rgb(0x7E5B48), rk_rgb(0xB57A4C));
	c = mix(c, rk_pick(fract(tone + 0.4), rk_rgb(0xC0905A), rk_rgb(0xA8714A), rk_rgb(0xCDA468), rk_rgb(0x94664A), rk_rgb(0xC08A50)), along * 0.85);
	c *= (0.88 + 0.24 * br.z) * (1.0 + 0.30 * butt);
	c = mix(c, rk_rgb(0xDCC196), 0.35 * smoothstep(0.2, 0.7, lam) );
	c = mix(c, rk_rgb(0x70442F), 0.30 * smoothstep(0.35, 0.8, -lam));
	c *= 1.0 + 0.16 * rk_f(uv, ivec2(14, 30), 4, 110) + 0.10 * grain + 0.14 * facet;
	c = mix(c, rk_rgb(0xE6CDA0), 0.30 * (1.0 - smoothstep(0.0, 0.016, dt)) * step(0.012, dj + (1.0 - jopen)));   // worn lip
	c = mix(c, rk_rgb(0x4A2E28), 0.65 * (1.0 - smoothstep(0.0, 0.007, min(db, dj + (1.0 - jopen) * 0.02))));
	// dark water streaks running down
	c = mix(c, rk_rgb(0x6B4A40), 0.30 * smoothstep(0.15, 0.6, rk_f(uv, ivec2(22, 3), 4, 120)));
	c *= 1.0 - 0.3 * pit;
	r = 0.86 + 0.08 * grain - 0.06 * lr.y;
}
"""

_MOUNTAIN = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = rk_warp(uv, ivec2(4), 5, 0.045, 5);
	rk_cell a = rk_vor(q, ivec2(5, 3), 1.0, 11);
	rk_cell b = rk_vor(rk_warp(q, ivec2(9), 4, 0.025, 13), ivec2(13, 9), 1.0, 17);
	float grain = rk_f(uv, ivec2(130), 3, 19);
	float mid = rk_f(q, ivec2(14), 4, 23);
	float ea = a.edge / 4.0, eb = b.edge / 11.0;
	// tilted facets with a small bevel: angular, not domed
	float big = 0.55 + 0.55 * (a.rnd.x - 0.5) + dot(a.to, a.rnd.yz - 0.5) * 0.85 + 0.12 * rk_f(uv, ivec2(3), 3, 30);
	float open = smoothstep(-0.15, 0.25, rk_f(uv, ivec2(4), 3, 28));
	float crack = mix(1.0, sqrt(clamp(ea / 0.030, 0.0, 1.0)), 0.25 + 0.75 * open);
	float fine_on = smoothstep(-0.15, 0.25, rk_f(uv, ivec2(5), 3, 29));
	float small = (b.rnd.x - 0.5) * 0.24 + dot(b.to, b.rnd.yz - 0.5) * 0.40 - (1.0 - smoothstep(0.0, 0.006, eb)) * 0.08 * fine_on;
	float ridge = 1.0 - abs(rk_f(q, ivec2(7, 9), 4, 31));
	h = big * (0.35 + 0.65 * crack) + small + 0.20 * (ridge - 0.7) + 0.10 * mid + 0.02 * grain;
	c = rk_pick(a.rnd.z, rk_rgb(0x8A8B8C), rk_rgb(0x75787E), rk_rgb(0x9A958A), rk_rgb(0x6C6A6C), rk_rgb(0x8B8378));
	c *= 0.93 + 0.14 * b.rnd.x;
	c *= 1.0 + 0.18 * mid + 0.12 * grain + 0.10 * dot(a.to, a.rnd.yz - 0.5);
	float speck = rk_n(uv, ivec2(240), 41);
	c = mix(c, rk_rgb(0xC6C0B2), smoothstep(0.45, 0.75, speck) * 0.55);
	c = mix(c, rk_rgb(0x45434A), smoothstep(0.45, 0.75, -speck) * 0.55);
	// warm iron stains and pale lichen
	c = mix(c, rk_rgb(0x9A7452), 0.55 * smoothstep(0.15, 0.55, rk_f(uv, ivec2(5, 4), 5, 43)));
	rk_cell li = rk_vor(rk_warp(uv, ivec2(40), 3, 0.012, 47), ivec2(24), 1.0, 48);
	float patchy = smoothstep(0.05, 0.40, rk_f(uv, ivec2(4), 4, 49));
	float lichen = patchy * smoothstep(0.48, 0.36, li.f1 + 0.2 * grain) * step(0.3, li.rnd.x);
	c = mix(c, li.rnd.y > 0.7 ? rk_rgb(0xB9A45C) : rk_rgb(0xA9B094), lichen * 0.9);
	h += 0.012 * lichen;
	c *= 1.0 + 0.16 * rk_f(uv, ivec2(2, 3), 3, 50);
	c = mix(c, rk_rgb(0x413A40), 0.75 * open * (1.0 - smoothstep(0.0, 0.010, ea)));
	c = mix(c, rk_rgb(0xBDB6A8), 0.25 * open * smoothstep(0.008, 0.012, ea) * (1.0 - smoothstep(0.012, 0.026, ea)));
	c *= vec3(0.86, 0.87, 0.90);
	r = 0.82 + 0.12 * grain + 0.08 * lichen;
}
"""

_BOULDER = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = rk_warp(uv, ivec2(4), 4, 0.035, 2);
	rk_cell a = rk_vor(q, ivec2(4, 4), 0.9, 4);
	float grain = rk_f(uv, ivec2(120), 3, 6);
	float lump = rk_f(q, ivec2(11), 5, 8);
	// rounded boulders of different height, with smaller stones wedged in the joints
	float dome = sqrt(clamp(a.edge / 0.30, 0.0, 1.0)) * sqrt(clamp(1.0 - a.f1 * a.f1 * (1.0 + 0.5 * a.rnd.y), 0.08, 1.0));
	float stone = (0.62 + 0.30 * a.rnd.x) * dome + 0.16 * dot(a.to, a.rnd.yz - 0.5) * dome
		+ 0.12 * lump * dome + 0.015 * grain;
	rk_cell p = rk_vor(rk_warp(uv, ivec2(20), 2, 0.01, 9), ivec2(17), 0.9, 10);
	float pebble = (0.22 + 0.16 * p.rnd.x) * sqrt(clamp(p.edge / 0.35, 0.0, 1.0)) * sqrt(clamp(1.0 - p.f1 * p.f1, 0.1, 1.0));
	bool is_pebble = pebble > stone;
	h = max(stone, pebble) + 0.04;
	c = rk_pick(a.rnd.z, rk_rgb(0x8E8676), rk_rgb(0x777C78), rk_rgb(0xA0927A), rk_rgb(0x6F6C68), rk_rgb(0x93877C));
	if (is_pebble) c = mix(rk_rgb(0x5E544A), rk_rgb(0x8B7F6C), p.rnd.y);
	c *= 1.0 + 0.30 * lump + 0.14 * grain;
	c *= 0.82 + 0.26 * dome;
	float fleck = rk_f(uv, ivec2(150), 2, 14) * 1.5;
	c = mix(c, rk_rgb(0xC4BBA6), smoothstep(0.5, 0.8, fleck) * 0.5);
	c = mix(c, rk_rgb(0x4E4844), smoothstep(0.5, 0.8, -fleck) * 0.45);
	float crackline = 1.0 - smoothstep(0.0, 0.035, abs(rk_f(q, ivec2(5), 4, 15)));
	crackline *= smoothstep(0.1, 0.35, rk_f(uv, ivec2(6), 2, 16));
	h -= 0.05 * crackline;
	c = mix(c, rk_rgb(0x4A403C), 0.6 * crackline);
	c = mix(c, rk_rgb(0xAFB39A), 0.6 * smoothstep(0.30, 0.45, rk_f(uv, ivec2(9), 5, 18)) * dome);
	// moss: cushions that climb out of the joints in broad patches
	float spread = rk_f(uv, ivec2(3), 5, 25);
	float want = smoothstep(0.0, 0.12, spread * 0.8 + (0.36 - stone) * 0.80 + 0.08 * rk_f(uv, ivec2(40), 3, 26));
	rk_cell m = rk_vor(rk_warp(uv, ivec2(60), 2, 0.006, 27), ivec2(48), 1.0, 28);
	float tuft = sqrt(clamp(1.0 - m.f1 * m.f1 * 1.5, 0.0, 1.0));
	float fur = rk_f(uv, ivec2(200), 2, 30);
	h += want * (0.06 + 0.07 * tuft + 0.02 * fur);
	vec3 moss = mix(rk_rgb(0x34462A), rk_rgb(0x6E7C36), clamp(tuft * 0.8 + 0.5 * rk_f(uv, ivec2(14), 3, 31) + 0.2 * m.rnd.x - 0.15, 0.0, 1.0));
	moss = mix(moss, rk_rgb(0x8F8A40), 0.45 * smoothstep(0.1, 0.5, rk_f(uv, ivec2(7), 3, 32)) * tuft);
	c = mix(c, moss * (1.0 + 0.25 * fur), want);
	r = mix(0.84 + 0.1 * grain, 0.97, want);
}
"""

_SEA = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = rk_warp(uv, ivec2(5), 5, 0.040, 7);
	rk_cell a = rk_vor(q, ivec2(4, 6), 0.9, 9);
	rk_cell b = rk_vor(rk_warp(uv, ivec2(12), 3, 0.02, 11), ivec2(11, 15), 0.95, 12);
	float grain = rk_f(uv, ivec2(110), 3, 13);
	float lump = rk_f(q, ivec2(12), 5, 14);
	float body = sqrt(clamp(a.edge / 0.22, 0.0, 1.0));
	h = 0.10 + (0.34 + 0.34 * a.rnd.x) * body + dot(a.to, a.rnd.yz - 0.5) * 0.30 * body
		+ 0.09 * sqrt(clamp(b.edge / 0.2, 0.0, 1.0)) + 0.10 * lump + 0.02 * grain;
	rk_cell pc = rk_vor(rk_warp(uv, ivec2(40), 2, 0.006, 15), ivec2(38), 1.0, 16);
	float pit = smoothstep(0.34, 0.08, pc.f1) * step(0.45, pc.rnd.x);
	h -= 0.055 * pit;
	c = rk_pick(a.rnd.z, rk_rgb(0x4C5058), rk_rgb(0x58534F), rk_rgb(0x424A54), rk_rgb(0x665C52), rk_rgb(0x50545A));
	c *= 1.0 + 0.30 * lump + 0.18 * grain + 0.10 * (b.rnd.x - 0.5);
	c = mix(c, rk_rgb(0x8B877C), 0.35 * smoothstep(0.1, 0.5, rk_f(uv, ivec2(20), 4, 17)) * body);
	c *= 1.0 - 0.3 * pit;
	float wet = smoothstep(0.0, 0.28, rk_f(uv, ivec2(3, 4), 4, 18) + (0.45 - h) * 0.7);
	c *= mix(1.0, 0.72, wet);
	float weed = smoothstep(0.08, 0.26, rk_f(uv, ivec2(4), 5, 19) + (0.4 - h) * 0.5);
	float frond = rk_f(rk_warp(uv, ivec2(9), 3, 0.05, 20), ivec2(90, 30), 3, 21);
	c = mix(c, mix(rk_rgb(0x36492F), rk_rgb(0x75803A), clamp(0.5 + frond * 1.6, 0.0, 1.0)), weed * 0.9);
	h += weed * (0.015 + 0.02 * frond);
	r = mix(0.78 + 0.1 * grain, 0.30, wet);
	// barnacles: crowded ribbed cones with a dark mouth, in colonies
	float colony = -0.05 + rk_f(uv, ivec2(4), 4, 24) + 0.25 * rk_f(uv, ivec2(14), 2, 25);
	float top = h;
	for (int layer = 0; layer < 2; layer++) {
		int n = layer == 0 ? 30 : 54;
		rk_cell k = rk_vor(uv, ivec2(n), 0.85, 30 + layer);
		float live = step(k.rnd.x, smoothstep(0.02, 0.30, colony) * 0.95 + 0.012);
		float rad = (layer == 0 ? 0.36 : 0.30) + 0.18 * k.rnd.y;
		float ang = atan(k.to.y, k.to.x);
		float d = k.f1 / (rad * (1.0 + 0.07 * sin(ang * 9.0 + k.rnd.z * 6.0)));
		if (live < 0.5 || d >= 1.0) continue;
		float cone = d > 0.34 ? smoothstep(1.0, 0.34, d) * 0.6 + 0.4 * sqrt(1.0 - d) : 0.35 + 1.2 * d;
		float bh = h + (layer == 0 ? 0.17 : 0.10) * cone * (0.7 + 0.6 * k.rnd.z);
		if (bh < top) continue;
		top = bh;
		c = mix(rk_rgb(0x9D978A), rk_rgb(0xD8CFB8), k.rnd.z);
		if (k.rnd.y > 0.75) c = rk_rgb(0xB59C88);
		c *= 0.82 + 0.18 * sin(ang * 9.0 + k.rnd.z * 6.0) * smoothstep(0.3, 0.9, d) + 0.18 * cone;
		c = mix(c, rk_rgb(0x6C6458), smoothstep(0.7, 1.0, d));
		if (d < 0.34) c = mix(rk_rgb(0x2E2A2C), rk_rgb(0x6E6258), smoothstep(0.1, 0.34, d));
		r = 0.72;
	}
	h = top;
}
"""

_ICE = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	// flat broken slabs lying on slanted beds, all with straight edges
	vec2 q = uv + 0.0035 * vec2(rk_f(uv, ivec2(16), 3, 41), rk_f(uv, ivec2(16), 3, 42));
	rk_cell a = rk_slab(q, ivec2(2, 7), 3, 0.95, 43);
	rk_cell b = rk_slab(q, ivec2(8, 11), 4, 1.0, 45);
	rk_cell d = rk_slab(q + 0.21, ivec2(5, 4), -2, 1.0, 47);
	float grain = rk_f(uv, ivec2(110), 3, 46);
	float ea = a.edge / 6.0, eb = b.edge / 10.0, ed = d.edge / 4.5;
	// each slab leans its own way; chips break its face into smaller planes
	float lean = dot(a.to, vec2(0.55, 0.9) * (a.rnd.yz - vec2(0.5, 0.15)));
	float chipped = smoothstep(0.35, 0.65, d.rnd.x);
	float chip = (b.rnd.x - 0.5) * 0.20 + dot(b.to, b.rnd.yz - 0.5) * 0.42;
	float plane = 0.46 + 0.50 * (a.rnd.x - 0.5) + 0.42 * lean + chip * (0.35 + 0.65 * chipped);
	float open = smoothstep(0.16, 0.42, rk_f(uv, ivec2(4), 3, 49));
	float width = 0.0016 + 0.011 * open;
	float fis = clamp(ea / width, 0.0, 1.0);
	h = plane * mix(1.0, 0.35 + 0.65 * fis, 0.10 + 0.90 * open) + 0.008 * grain;
	// colour goes with the slab: pale where it is thin and high, ink blue to violet where it is deep
	float t = 0.50 + 0.62 * (a.rnd.x - 0.5) + 0.55 * lean + (0.22 * (b.rnd.x - 0.5) + 0.40 * dot(b.to, b.rnd.yz - 0.5)) * (0.4 + 0.6 * chipped)
		+ 0.32 * rk_f(uv, ivec2(3), 3, 51);
	t = clamp(t, 0.0, 1.0);
	vec3 violet = rk_rgb(0x3C46A0), ink = rk_rgb(0x2C6DB2), sky = rk_rgb(0x4C9FD0), pale = rk_rgb(0x96CBE2), white = rk_rgb(0xDCEBF0);
	c = t < 0.22 ? mix(violet, ink, t / 0.22) : (t < 0.5 ? mix(ink, sky, (t - 0.22) / 0.28)
		: (t < 0.78 ? mix(sky, pale, (t - 0.5) / 0.28) : mix(pale, white, (t - 0.78) / 0.22)));
	// brushed streaks inside the ice, straight, in a direction of their own in every slab
	float ang = 0.5 + 1.3 * b.rnd.z;
	vec2 m = mat2(vec2(cos(ang), -sin(ang)), vec2(sin(ang), cos(ang))) * b.to;
	float brush = rk_n((m + b.rnd.xy * 9.0) * vec2(1.6, 11.0) / 256.0 + 0.5, ivec2(256), 52);
	float hair = rk_n((m + b.rnd.yx * 9.0) * vec2(0.9, 34.0) / 256.0 + 0.5, ivec2(256), 53);
	c *= 1.0 + 0.10 * brush + 0.04 * grain;
	c = mix(c, white, 0.50 * smoothstep(0.62, 0.92, hair) * smoothstep(0.0, 0.5, brush + 0.2));
	// healed cracks seen through the ice, and strings of bubbles
	float seen = (1.0 - smoothstep(0.0, 0.0030, ed)) * smoothstep(-0.2, 0.2, rk_f(uv, ivec2(6), 2, 54));
	c = mix(c, rk_rgb(0xC9E6F0), 0.60 * seen);
	rk_cell bu = rk_vor(uv, ivec2(64), 1.0, 55);
	float br = 0.10 + 0.16 * bu.rnd.y;
	float bubble = (1.0 - smoothstep(br * 0.8, br, bu.f1)) * step(0.62, bu.rnd.x) * smoothstep(0.12, 0.35, rk_f(uv, ivec2(7), 3, 56));
	c = mix(c, rk_rgb(0xD5EDF4), bubble * mix(0.35, 0.85, smoothstep(br * 0.4, br * 0.9, bu.f1)));
	// bright broken edges, dark open joints
	float rim = (1.0 - smoothstep(0.002, 0.010, eb)) * (0.25 + 0.75 * chipped) * smoothstep(-0.25, 0.25, rk_f(uv, ivec2(9), 3, 57));
	c = mix(c, white, 0.34 * rim);
	// only the upper edge of a slab catches the light, as a melting white ledge
	float upper = smoothstep(0.05, 0.45, -a.to.y);
	float ledge = (1.0 - smoothstep(0.0, 0.026 + 0.018 * rk_f(uv, ivec2(12), 4, 59), ea)) * upper;
	c = mix(c, white, 0.72 * ledge);
	h += 0.05 * ledge;
	c = mix(c, c * vec3(0.70, 0.76, 0.90), (1.0 - smoothstep(0.0, 0.05, ea)) * smoothstep(0.05, 0.45, a.to.y));
	c = mix(c, rk_rgb(0x223F86), (1.0 - smoothstep(0.2, 1.0, fis)) * (0.25 + 0.75 * open));
	// wind snow caught on the high slabs, with a crisp edge
	float frost = smoothstep(0.02, 0.10, rk_f(uv, ivec2(5, 7), 5, 58) - 0.40 + (h - 0.45) * 0.75);
	c = mix(c, rk_rgb(0xE6ECEF) * (1.0 + 0.05 * grain), frost * 0.92);
	h += 0.045 * frost;
	c *= vec3(0.90, 0.92, 0.94);
	r = mix(0.13 + 0.10 * abs(grain) + 0.10 * rim, 0.80, frost);
}
"""

_MOSS = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 q = rk_warp(uv, ivec2(7), 4, 0.035, 61);
	rk_cell a = rk_vor(rk_warp(q, ivec2(16), 3, 0.022, 72), ivec2(6), 1.0, 62);                       // cushions, about 17 cm
	rk_cell b = rk_vor(rk_warp(uv, ivec2(24), 2, 0.012, 63), ivec2(19), 1.0, 64);   // clumps
	rk_cell s = rk_vor(rk_warp(uv, ivec2(90), 2, 0.004, 65), ivec2(62), 1.0, 66);   // sprigs
	float big = sqrt(clamp(1.0 - a.f1 * a.f1 * 1.15, 0.0, 1.0)) * (0.60 + 0.40 * a.rnd.x) * (0.55 + 0.45 * sqrt(clamp(a.edge / 0.30, 0.0, 1.0)));
	float clump = sqrt(clamp(1.0 - b.f1 * b.f1 * 1.3, 0.0, 1.0));
	// each sprig is a tiny star of leaves
	float ang = atan(s.to.y, s.to.x) + s.rnd.x * 6.28;
	float star = clamp(1.0 - s.f1 * (1.45 + 0.55 * sin(ang * 6.0)), 0.0, 1.0);
	float fur = rk_f(uv, ivec2(220), 2, 67);
	h = 0.04 + 0.62 * big + 0.20 * clump + 0.11 * star + 0.025 * fur;
	float t = clamp(0.55 * big + 0.25 * clump + 0.30 * star - 0.12 + 0.35 * rk_f(uv, ivec2(5), 3, 68), 0.0, 1.0);
	vec3 deep = rk_rgb(0x2F3D22), mid = rk_rgb(0x5C7030), tip = a.rnd.y > 0.6 ? rk_rgb(0xAAA646) : rk_rgb(0x8CA03E);
	c = t < 0.5 ? mix(deep, mid, t * 2.0) : mix(mid, tip, t * 2.0 - 1.0);
	c = mix(c, c * rk_rgb(0xE8C890) * 1.15, 0.55 * smoothstep(0.1, 0.45, rk_f(uv, ivec2(6), 4, 69)));
	c *= 0.94 + 0.12 * b.rnd.z + 0.12 * fur;
	// little dry stalks and pale spore heads
	rk_cell d = rk_vor(uv, ivec2(34), 1.0, 70);
	float head = smoothstep(0.17, 0.10, d.f1) * step(0.86, d.rnd.x) * smoothstep(-0.1, 0.3, rk_f(uv, ivec2(5), 3, 71));
	c = mix(c, d.rnd.y > 0.5 ? rk_rgb(0xD2BE72) : rk_rgb(0x9C6A38), head);
	h += 0.05 * head;
	c *= 0.86;
	r = 0.95;
}
"""

_LEAVES = """
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float grain = rk_f(uv, ivec2(150), 3, 80);
	float soil = rk_f(uv, ivec2(24), 4, 81);
	h = 0.10 + 0.08 * soil + 0.02 * grain;
	c = mix(rk_rgb(0x3A2A20), rk_rgb(0x6B4B30), clamp(0.5 + soil + 0.5 * grain, 0.0, 1.0));
	r = 0.95;
	const int N = 9;
	// four falls of leaves, each above the one before
	for (int layer = 0; layer < 4; layer++) {
		vec2 p = uv * float(N) + vec2(0.27, 0.61) * float(layer);
		ivec2 i = ivec2(floor(p));
		for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
			ivec2 g = i + ivec2(x, y);
			vec3 a = rk_h3(rk_wrap(g, ivec2(N)), 82 + layer);
			vec3 b = rk_h3(rk_wrap(g, ivec2(N)), 92 + layer);
			vec2 d = p - (vec2(g) + 0.2 + 0.6 * a.xy);
			float ang = a.z * 6.2832;
			d = mat2(vec2(cos(ang), -sin(ang)), vec2(sin(ang), cos(ang))) * d;
			float len = 0.66 + 0.24 * b.x;
			float u = d.x / len;                          // along the midrib, -1..1
			if (abs(u) >= 1.0) continue;
			float v = d.y / len - 0.10 * (b.y - 0.5) * (u * u - 0.3) * 4.0;
			// outline: a pointed blade, lobed like an oak or toothed like a beech
			float lobes = b.z < 0.4 ? 0.20 * abs(sin(u * 7.5 + 0.8)) - 0.10 : 0.028 * abs(sin(u * 22.0)) - 0.014;
			float half_w = (0.34 + 0.20 * a.x) * pow(max(1.0 - u * u, 0.0), 0.75) * (1.0 - 0.18 * u) * (1.0 + lobes * 2.2);
			float inside = half_w - abs(v);
			if (inside <= 0.0) continue;
			float curl = (b.y - 0.35) * (v * v) * 1.1 + (b.x - 0.5) * u * 0.14 + (a.y - 0.5) * v * 0.22;
			float rib = 1.0 - smoothstep(0.008, 0.028, abs(v));
			float side = abs(fract((u - abs(v) * 0.95) * 4.2) - 0.5) / 4.2;
			float vein = (1.0 - smoothstep(0.004, 0.018, side)) * (1.0 - rib);
			float edge = smoothstep(0.0, 0.045, inside);
			float lh = 0.20 + 0.15 * float(layer) + 0.10 * a.z + curl + 0.035 * edge + 0.028 * rib + 0.010 * vein
				+ 0.012 * grain;
			if (lh <= h) continue;
			h = lh;
			float t = fract(b.z * 9.7 + a.x * 3.1);
			vec3 base = rk_pick(t, rk_rgb(0xC9702A), rk_rgb(0xA04426), rk_rgb(0xD6A038), rk_rgb(0x8A5A32), rk_rgb(0xB0582A));
			vec3 other = a.y > 0.5 ? rk_rgb(0xE0B54A) : rk_rgb(0x74402A);
			c = mix(base, other, 0.65 * smoothstep(-0.2, 0.55, rk_f(uv, ivec2(17), 4, 83 + layer)));
			c *= 0.66 + 0.09 * float(layer) + 0.20 * clamp(v * sign(b.x - 0.5) * 3.0 + 0.5, 0.0, 1.0);
			c *= 1.0 + 0.10 * grain;
			c = mix(c, rk_rgb(0xD8AE6A), 0.45 * max(rib, vein * 0.8));
			c = mix(c, rk_rgb(0x6A3A22), 0.55 * (1.0 - edge));
			c = mix(c, rk_rgb(0x4A2E20), 0.8 * smoothstep(0.62, 0.72, rk_f(uv, ivec2(48), 2, 87)));
			c *= vec3(0.83, 0.80, 0.80);
			r = 0.70 + 0.2 * a.y;
		}
	}
}
"""


def _recipe(code, strength):
    def recipe(g):
        _custom(g, code, strength)
    return recipe


MATERIALS = {
    "cliff_sandstone": Material(
        _recipe(_SANDSTONE, 1.8), 4.0, 0.22, "rock", ("hollow_plains", "eight_vales", "narrows"),
        "Parete di arenaria a strati orizzontali, con cenge e giunti verticali"),
    "rock_mountain": Material(
        _recipe(_MOUNTAIN, 1.5), 3.0, 0.20, "rock", ("stillmere", "eight_vales", "narrows", "scrivenhold"),
        "Roccia grigia di montagna fratturata a spigoli, con licheni"),
    "boulder_mossy": Material(
        _recipe(_BOULDER, 1.8), 2.4, 0.22, "rock", ("stillmere", "cedar_deep", "eight_vales"),
        "Massi tondeggianti con muschio nelle fughe"),
    "rock_sea_barnacles": Material(
        _recipe(_SEA, 1.0), 2.4, 0.14, "rock", ("narrows", "floe"),
        "Scoglio scuro e bagnato con colonie di balani e alghe"),
    "ice_glacier": Material(
        _recipe(_ICE, 1.1), 4.0, 0.22, "rock", ("floe",),
        "Ghiaccio di ghiacciaio con crepacci, venature e brina", 0.35),
    "moss_thick": Material(
        _recipe(_MOSS, 1.6), 1.0, 0.05, "rock", ("stillmere", "cedar_deep", "eight_vales", "scrivenhold"),
        "Muschio folto a cuscini, usabile come copertura", 0.6),
    "leaves_autumn": Material(
        _recipe(_LEAVES, 0.8), 1.2, 0.05, "rock", ("cedar_deep", "eight_vales", "scrivenhold"),
        "Tappeto di foglie cadute d'autunno, usabile come copertura", 0.55),
}
