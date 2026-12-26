"""Ground layers of the shore and of the ice: tide silt and sea cliff (Narrows), trodden snow (Floe).

Each material is one custom shader node (see family_rock.py). Lengths inside the shaders are in
metres. The marks people, birds and worms leave (prints, ruts, drags, casts, shells) are laid out
here in Python with fixed seeds and handed over as constant arrays: no stamp repeats in a tile.
"""
import math
import random

from common import Material
from family_land_narrows import _MORE
from family_rock import _LIB, _custom

_SHORE = _MORE[len(_LIB):] + """
float sh_sat(float x) { return clamp(x, 0.0, 1.0); }
// Along (x: 0..1) and across (y, same unit as d) an arc of length L that bends by `bend` radians.
vec2 sh_arc(vec2 d, float ang, float L, float bend) {
	vec2 q = nr_rot(d, ang);
	float t = q.x / L;
	return vec2(t + 0.5, q.y - bend * L * (t * t - 0.08));
}
"""


def _table(name, items):
    """Items of 8 numbers as two constant arrays, <name>A and <name>B."""
    def rows(part):
        return ",\n".join("vec4(%s)" % ", ".join("%.4f" % v for v in item[part:part + 4]) for item in items)
    n = len(items)
    return ("const int %sN = %d;\nconst vec4 %sA[%d] = vec4[%d](\n%s);\nconst vec4 %sB[%d] = vec4[%d](\n%s);\n"
            % (name, n, name, n, n, rows(0), name, n, n, rows(4)))


def _spread(rng, count, size, gap, taken=(), clump=0.0):
    """Points on the tile (metres) at least `gap` apart; `clump` keeps most of them in company."""
    out = []
    tries = 0
    while len(out) < count and tries < count * 500:
        tries += 1
        x, y = rng.random() * size, rng.random() * size
        near = 1e9
        for o in list(out) + list(taken):
            dx, dy = abs(x - o[0]), abs(y - o[1])
            near = min(near, math.hypot(min(dx, size - dx), min(dy, size - dy)))
        if near < gap or (out and near > gap * 3.0 and rng.random() < clump):
            continue
        out.append((x, y))
    return out


# 1. Tide silt: damp rippled sand, worm casts, shell bits, drag marks, films of water ------------
def _silt_items():
    rng = random.Random(41)
    T = 5.0
    casts = _spread(rng, 58, T, 0.16, clump=0.75)
    casts = [(x, y, 0.036 + 0.034 * rng.random() ** 1.6, rng.random() * math.tau,
              rng.random(), rng.random(), rng.choice((-1, 1)), 0) for x, y in casts]
    # shells and pebbles: x, y, radius, angle, kind (0 shell, 1 pebble), rnd, rnd, aspect
    bits = []
    for x, y in _spread(rng, 92, T, 0.07, casts, clump=0.6):
        kind = 0 if rng.random() < 0.55 else 1
        r = (0.012 + 0.030 * rng.random() ** 2.2) * (1.0 if kind else 1.15)
        bits.append((x, y, r, rng.random() * math.tau, kind, rng.random(), rng.random(), 0.62 + 0.3 * rng.random()))
    drags = [(x, y, 0.45 + 0.9 * rng.random(), rng.random() * math.tau, 0.016 + 0.016 * rng.random(),
              (rng.random() - 0.5) * 0.9, rng.random(), rng.random()) for x, y in _spread(rng, 9, T, 1.1)]
    birds = []  # three short walks of a wader: one toe print every 13 cm, left and right of the line
    for x, y, a in ((0.6, 1.1, 0.5), (3.3, 0.4, 1.9), (1.5, 3.6, 5.6), (4.4, 2.9, 3.3)):
        for i in range(rng.randint(6, 10)):
            a += (rng.random() - 0.5) * 0.35
            x, y = x + 0.13 * math.cos(a), y + 0.13 * math.sin(a)
            s = 0.018 * (1 if i % 2 else -1)
            birds.append(((x - s * math.sin(a)) % T, (y + s * math.cos(a)) % T, 0.030 + 0.006 * rng.random(),
                          a + (rng.random() - 0.5) * 0.3, rng.random(), 0, 0, 0))
    return (_table("CA", casts) + _table("BI", bits) + _table("DR", drags) + _table("BD", birds))


_SILT = _silt_items() + """
const float T = 5.0;
float si_wave(float p) {                    // long back, rounded crest, short lee side
	float t = fract(p);
	return t < 0.68 ? smoothstep(0.0, 0.72, t) : 1.0 - smoothstep(0.66, 1.0, t);
}
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 m = uv * T;
	float low = rk_f(rk_warp(uv, ivec2(5), 2, 0.05, 2), ivec2(6, 7), 3, 3), mid = rk_f(uv, ivec2(15), 3, 5);
	float fine = rk_n(uv, ivec2(520), 7), grain = rk_f(uv, ivec2(120), 2, 9);
	// two trains of ripples that cross and take over from each other
	float wob = 2.3 * rk_f(uv, ivec2(4, 5), 2, 11) + 0.80 * rk_f(uv, ivec2(12, 14), 2, 13) + 0.12 * rk_n(uv, ivec2(40), 14);
	float wa = si_wave(uv.y * 59.0 + uv.x * 9.0 + wob), wb = si_wave(uv.y * 48.0 - uv.x * 17.0 - wob * 0.8 + 0.3);
	float turn = smoothstep(-0.10, 0.10, rk_f(uv, ivec2(5, 4), 3, 17));
	float rip = mix(wa, wb, turn);
	float force = smoothstep(-0.22, 0.26, rk_f(rk_warp(uv, ivec2(6), 2, 0.03, 18), ivec2(5, 7), 3, 19)) * (0.72 + 0.4 * mid + 0.2);
	force = mix(0.08, 1.0, sh_sat(force)) * smoothstep(-0.75, -0.05, rk_f(uv, ivec2(22, 16), 2, 21));

	// heights in metres
	float z = 0.024 + 0.016 * low + 0.0035 * mid;
	float dark = 0.0, pale = 0.0, wetmark = 0.0, keep = 1.0;

	// drag marks: a shallow groove between two soft levees
	float groove = 0.0, levee = 0.0;
	for (int i = 0; i < DRN; i++) {
		vec2 d = nr_near(uv, DRA[i].xy / T) * T;
		if (length(d) > DRA[i].z * 0.7) continue;
		vec2 a = sh_arc(d, DRA[i].w, DRA[i].z, DRB[i].y);
		float w = DRB[i].x * (0.7 + 0.5 * rk_n(uv, ivec2(30), 23)), live = smoothstep(0.0, 0.22, a.x) * smoothstep(1.0, 0.6, a.x);
		float x = abs(a.y + 0.022 * sin(a.x * 11.0 + DRB[i].z * 9.0) + 0.012 * rk_n(uv, ivec2(24), 22)) / w;
		groove = max(groove, live * (1.0 - smoothstep(0.0, 1.05, x)));
		levee = max(levee, live * smoothstep(0.6, 1.3, x) * (1.0 - smoothstep(1.3, 2.8, x)) * (0.7 + 0.8 * mid));
	}
	keep = 1.0 - 0.9 * sh_sat(groove + 0.7 * levee);

	// worm casts smooth the sand round them
	float worm = 0.0; float coil = 0.0; float castz = 0.0; float hole = 0.0;
	for (int i = 0; i < CAN; i++) {
		vec2 d = nr_near(uv, CAA[i].xy / T) * T;
		float R = CAA[i].z, l = length(d) / R;
		if (l > 4.0) continue;
		keep = min(keep, smoothstep(0.7, 2.3, l));
		vec2 q = nr_rot(d, CAA[i].w) / R;
		q += 0.34 * vec2(rk_n(uv, ivec2(120), 24), rk_n(uv, ivec2(120), 25));
		vec2 bend = q + 0.10 * vec2(sin(q.y * 3.0 + CAB[i].x * 9.0), sin(q.x * 3.4 + CAB[i].y * 9.0));
		float s = length(bend * vec2(1.0, 1.18)), an = atan(bend.y, bend.x) / 6.2831853 * CAB[i].z;
		float turns = 1.6 + 0.5 * CAB[i].x;
		float f = fract(s * turns - an), tube = sqrt(max(0.0, 1.0 - pow(2.0 * f - 1.0, 2.0)));
		float beads = 0.93 + 0.07 * sin(an * 44.0 + s * 9.0);
		float in_ = 1.0 - smoothstep(0.88, 1.10, s + 0.07 * (1.0 - tube));
		float zz = in_ * R * (0.30 * (1.0 - 0.8 * s * s) + 0.17 * tube * beads);
		if (zz > castz) { castz = zz; coil = tube; worm = in_; }
		vec2 hp = q - vec2(1.75 + 0.5 * CAB[i].y, 0.2);
		hole = max(hole, 1.0 - smoothstep(0.10, 0.42, length(hp)));
		z -= 0.0035 * exp(-pow(length(hp) * 1.4, 2.0));
	}

	float amp = force * keep;
	z += 0.0100 * (rip - 0.35) * amp - 0.0045 * groove + 0.0024 * levee - 0.008 * hole + 0.0006 * grain;

	// waders' prints: three toes and a heel
	float print_ = 0.0;
	for (int i = 0; i < BDN; i++) {
		vec2 d = nr_near(uv, BDA[i].xy / T) * T / BDA[i].z;
		if (length(d) > 1.5) continue;
		vec2 q = nr_rot(d, BDA[i].w);
		float e = 9.0;
		for (int k = -1; k <= 1; k++) {
			vec2 u = nr_rot(q + vec2(0.35, 0.0), float(k) * 0.62);
			float len = k == 0 ? 1.15 : 0.95;
			e = min(e, length(vec2(u.x - clamp(u.x, 0.0, len), u.y)) / (0.17 - 0.06 * clamp(u.x / len, 0.0, 1.0)));
		}
		print_ = max(print_, 1.0 - smoothstep(0.5, 1.15, e));
	}
	z -= 0.0045 * print_;

	// colour of the sand: warm lit backs, damp troughs
	vec3 dry = nr_ramp(0.52 + 0.24 * low + 0.45 * mid, rk_rgb(0xB48E78), rk_rgb(0xC6A084), rk_rgb(0xD3AE8E), rk_rgb(0xE2C19D));
	c = dry * (1.0 + 0.085 * fine + 0.085 * grain + 0.06 * nr_brush(uv, ivec2(12, 60), 27));
	float trough = (1.0 - smoothstep(0.05, 0.50, rip)) * amp;
	c = mix(c, rk_rgb(0x9C7666), 0.62 * trough);
	c = mix(c, rk_rgb(0xEED1AC), 0.42 * smoothstep(0.70, 1.0, rip) * amp);
	c = mix(c, rk_rgb(0x8E6C5E), 0.45 * groove + 0.55 * print_ + 0.7 * hole);
	c = mix(c, rk_rgb(0xE6C8A4), 0.30 * levee);
	// heavy dark grains and crushed shell gather in the troughs
	rk_cell g1 = rk_vor(uv, ivec2(190), 1.0, 31);
	float where = smoothstep(0.0, 0.35, rk_f(uv, ivec2(9), 3, 32) + 0.35 * trough);
	c = mix(c, rk_rgb(0x6A5048), 0.5 * (1.0 - smoothstep(0.10, 0.26, g1.f1)) * step(0.80, g1.rnd.x) * where);
	rk_cell g2 = rk_vor(uv + 0.37, ivec2(120), 1.0, 33);
	float crumb = step(0.80, g2.rnd.x) * (1.0 - smoothstep(0.16, 0.24, g2.f1)) * smoothstep(-0.05, 0.25, rk_f(uv, ivec2(7), 3, 34));
	c = mix(c, mix(rk_rgb(0xF2E2CC), rk_rgb(0xD59C84), g2.rnd.y * g2.rnd.y), 0.85 * crumb);
	z += 0.0022 * crumb;
	r = 0.74 - 0.10 * trough + 0.05 * grain - 0.14 * smoothstep(0.1, -0.5, low);

	// films of water in the troughs of the low ground
	float level = 0.0146 + 0.0022 * rk_f(uv, ivec2(8), 2, 36);
	float film = smoothstep(0.0009, -0.0007, z - level);
	float shore = smoothstep(0.0065, 0.0, z - level);
	c = mix(c, c * vec3(0.80, 0.76, 0.77), shore * 0.42);
	r = mix(r, 0.42, shore);
	vec3 sky = mix(rk_rgb(0x9A8486), rk_rgb(0xB9A7A6), sh_sat(0.5 + 1.1 * nr_brush(uv, ivec2(6, 22), 37)));
	c = mix(c, mix(c, sky, 0.62), film);
	float lip = smoothstep(0.0016, 0.0006, abs(z - level)) * smoothstep(-0.2, 0.3, mid);
	c = mix(c, rk_rgb(0xE8D8CC), 0.30 * lip);
	r = mix(r, 0.10, film);
	z = max(z, level - 0.0007);

	// casts stand over everything, darker and damp
	if (castz > 0.0) {
		vec3 cc = mix(rk_rgb(0x7E6054), rk_rgb(0xC9A488), sh_sat(0.15 + 0.85 * coil)) * (1.0 + 0.06 * grain);
		c = mix(c, cc, worm); z += castz; r = mix(r, 0.6, worm);
	}
	for (int i = 0; i < BIN; i++) {
		vec2 d = nr_near(uv, BIA[i].xy / T) * T;
		float R = BIA[i].z, l0 = length(d) / R;
		if (l0 > 1.9) continue;
		vec4 b = BIB[i];
		c = mix(c, c * vec3(0.66, 0.60, 0.60), 0.8 * (1.0 - smoothstep(0.85, 1.6, l0)));
		vec2 q = nr_rot(d, BIA[i].w) / R;
		if (b.x < 0.5) {                      // a fan of shell, some of them broken
			vec2 e = vec2(q.x + 0.75, q.y * 1.1);
			float fa = atan(e.y, e.x), rib = sin(fa * 15.0);
			float l = length(e) / (1.6 * (1.0 - 0.16 * fa * fa) * (1.0 + 0.04 * rib));
			if (l > 1.0 || abs(fa) > 1.35 || (b.y > 0.6 && q.y > 0.15 + 0.2 * sin(q.x * 6.0))) continue;
			float body = pow(max(0.0, 1.0 - pow(abs(l * 2.0 - 1.0), 2.6)), 0.5);
			vec3 k = mix(rk_rgb(0xF6EADA), b.z < 0.4 ? rk_rgb(0xE4B49C) : (b.z < 0.7 ? rk_rgb(0xC9A6A0) : rk_rgb(0xE9D2B4)), 1.0 - 0.75 * l);
			k *= 0.90 + 0.10 * rib; k = mix(k, rk_rgb(0xAA7F74), 0.45 * step(0.62, fract(l * 3.4 + b.y)));
			c = mix(rk_rgb(0x8A6860), k, smoothstep(0.0, 0.22, body)); z = max(z, level) + R * 0.34 * body * (0.92 + 0.08 * rib); r = 0.38;
		} else {                              // a wet pebble
			float a = atan(q.y, q.x), l = length(vec2(q.x, q.y / b.w)) * (1.0 + 0.06 * sin(2.0 * a + b.y * 30.0) + 0.04 * sin(3.0 * a + b.z * 30.0));
			if (l > 1.0) continue;
			float dome = pow(1.0 - l * l, 0.55);
			vec3 k = b.y < 0.35 ? rk_rgb(0x6F868A) : (b.y < 0.55 ? rk_rgb(0x85998E) : (b.y < 0.8 ? rk_rgb(0x8E7264) : rk_rgb(0xC9B49A)));
			c = mix(k * 0.62, k * (1.05 + 0.18 * nr_brush(uv + b.yz, ivec2(40, 110), 39)), smoothstep(0.0, 0.5, dome)); z += R * 0.55 * dome; r = 0.30;
		}
	}
	c *= SILT_GAIN;
	h = 0.05 + 0.90 * z / 0.060;
}
"""


# 2. Sea cliff: tall blocks broken one over the other, ledges, violet clefts ---------------------
_CLIFF = """
const float T = 9.0;
// Chiselled planes: heights on a warped lattice joined by flat triangles, so the pieces meet on creases.
// Returns the height (-1..1) and a random tint of the triangle.
vec2 cl_chisel(vec2 uv, ivec2 n, int s) {
	vec2 p = uv * vec2(n);
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	bool flip = rk_h3(rk_wrap(i, n), s + 5).x < 0.5;
	if (flip) f.x = 1.0 - f.x;
	int l = flip ? 1 : 0, m = 1 - l;
	float a = rk_h3(rk_wrap(i + ivec2(l, 0), n), s).x, b = rk_h3(rk_wrap(i + ivec2(m, 0), n), s).x;
	float c = rk_h3(rk_wrap(i + ivec2(l, 1), n), s).x, d = rk_h3(rk_wrap(i + ivec2(m, 1), n), s).x;
	bool right = f.x > f.y;
	float v = right ? a + (b - a) * f.x + (d - b) * f.y : a + (c - a) * f.y + (d - c) * f.x;
	vec3 t = rk_h3(rk_wrap(i, n), s + 9);
	return vec2(v * 2.0 - 1.0, (right ? t.x : t.y) - 0.5);
}
struct cl_hit { float z; float edge; vec3 rnd; vec3 rnd2; vec2 q; vec2 hs; float under; };
// Tall broken blocks, one per cell, that overlap at different depths. n: cells, half_: mean half size
// in metres, z: lowest and highest front. Every front is two planes that meet on a ridge.
void cl_blocks(vec2 uv, ivec2 n, vec2 half_, vec2 zr, float share, int s, inout cl_hit best) {
	vec2 p = uv * vec2(n);
	ivec2 i = ivec2(floor(p));
	vec2 cell = vec2(T) / vec2(n);
	for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
		ivec2 w = rk_wrap(i + ivec2(x, y), n);
		vec3 a = rk_h3(w, s), b = rk_h3(w, s + 1), d = rk_h3(w, s + 2), e = rk_h3(w, s + 3);
		if (e.z > share) continue;
		vec2 q = (p - vec2(i + ivec2(x, y)) - 0.5 - (a.xy - 0.5) * 0.95) * cell;
		q = nr_rot(q, (a.z - 0.5) * 0.62);
		vec2 hs = half_ * (0.62 + 0.76 * b.xy);
		// a box with leaning sides and two corners knocked off
		float ex = hs.x - abs(q.x + (d.x - 0.5) * 0.75 * q.y);
		float ey = hs.y - abs(q.y + (d.y - 0.5) * 1.30 * q.x);
		vec2 k1 = vec2(cos(0.5 + d.z * 0.8), sin(0.5 + d.z * 0.8)) * (e.x < 0.5 ? vec2(1, 1) : vec2(-1, 1));
		vec2 k2 = vec2(cos(0.4 + e.y * 0.9), -sin(0.4 + e.y * 0.9)) * (e.y < 0.5 ? vec2(1, 1) : vec2(-1, 1));
		float ed = min(min(ex, ey), min(dot(hs, abs(k1)) * 0.70 - dot(q, k1), dot(hs, abs(k2)) * 0.74 - dot(q, k2)));
		if (ed < -0.30) continue;
		float front = zr.x + (zr.y - zr.x) * b.z;
		vec2 g1 = (vec2(d.x, e.x) - 0.5) * vec2(0.42, 0.26), g2 = g1 + (vec2(e.y, d.z) - 0.5) * vec2(0.85, 0.40);
		float f1 = dot(q, g1), f2 = dot(q - (vec2(d.y, a.x) - 0.5) * hs, g2);
		float z = front + min(f1, f2 + 0.04) - 1.1 * max(0.0, 0.10 + 0.07 * e.x - ed) - 0.10 * max(0.0, 0.40 - ed);
		if (ed > 0.0) {
			if (z > best.z) { best.z = z; best.edge = ed; best.rnd = b; best.rnd2 = d; best.q = q; best.hs = hs; }
		} else {
			best.under = max(best.under, (front - 0.05) * smoothstep(-0.26, 0.0, ed));
		}
	}
}
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	vec2 w = rk_warp(uv, ivec2(9), 4, 0.0065, 3) + 0.0011 * vec2(rk_f(uv, ivec2(70), 2, 4), rk_f(uv, ivec2(70), 2, 6));
	float low = rk_f(uv, ivec2(4), 3, 7), mid = rk_f(uv, ivec2(12), 4, 8), grit = rk_f(uv, ivec2(110), 3, 9);
	float streak = rk_f(rk_warp(uv, ivec2(6), 3, 0.012, 10), ivec2(46, 11), 4, 11);
	cl_hit b = cl_hit(0.06 + 0.05 * mid, 0.0, vec3(0.3), vec3(0.5), vec2(0.0), vec2(1.0), 0.0);
	cl_blocks(w, ivec2(9, 6), vec2(0.62, 0.85), vec2(0.20, 0.42), 1.0, 41, b);
	cl_blocks(w + 0.13, ivec2(6, 4), vec2(0.85, 1.25), vec2(0.24, 0.54), 0.95, 21, b);
	cl_blocks(w + 0.41, ivec2(5, 3), vec2(0.95, 1.70), vec2(0.32, 0.66), 0.72, 61, b);

	// each block is split by its own beds and joints: neighbouring pieces stand a little in or out
	float tone = b.rnd.z * 53.0;
	vec2 bq = b.q + 0.11 * vec2(rk_f(uv, ivec2(13), 4, 12), rk_f(uv, ivec2(13), 4, 13));
	float by = bq.y / (0.66 + 0.50 * b.rnd2.x) + tone + 0.18 * bq.x, ky = floor(by), fy = fract(by);
	vec3 hb = rk_h3(ivec2(int(ky), int(b.rnd.x * 4000.0)), 71);
	float bx = bq.x / (0.55 + 0.75 * hb.x) + hb.y * 7.0 + 0.10 * bq.y, kx = floor(bx), fx = fract(bx);
	vec3 hc = rk_h3(ivec2(int(kx), int(ky) + int(b.rnd.y * 4000.0)), 73);
	float ly = min(fy, 1.0 - fy) * 0.55, lx = min(fx, 1.0 - fx) * 0.55;
	float bedline = (1.0 - smoothstep(0.002, 0.018, ly)) * step(0.74, hb.z), jointline = (1.0 - smoothstep(0.002, 0.014, lx)) * step(0.84, hc.z);
	float z = b.z + 0.110 * (hb.x - 0.5) + 0.085 * (hc.y - 0.5) * step(0.45, hc.z) + dot(vec2(fx, fy) - 0.5, hc.xz - 0.5) * 0.10;
	// long ledges right across the wall: under each the rock stands out, then leans back
	float sy = uv.y * 4.0 + 0.55 * rk_f(uv, ivec2(3, 2), 2, 31) + 0.10 * rk_f(uv, ivec2(16, 9), 3, 32) + 0.22 * (b.rnd.x - 0.5);
	float st = fract(sy), sh = rk_h3(ivec2(int(mod(floor(sy), 4.0)), 3), 33).x;
	float broken = smoothstep(-0.30, 0.05, rk_f(uv, ivec2(5, 4), 2, 34));
	z += broken * (0.12 + 0.08 * sh) * (smoothstep(0.0, 0.018, st) * (1.0 - 0.9 * smoothstep(0.0, 1.0, st)) - 0.35);
	float shelf = broken * smoothstep(0.93, 1.0, st);
	// chisel facets, flakes, fractures
	vec2 fw = rk_warp(uv, ivec2(7), 3, 0.030, 15) + vec2(0.21 * b.rnd.x, 0.17 * b.rnd.y);
	vec2 f1 = cl_chisel(fw, ivec2(13, 9), 17), f2 = cl_chisel(fw + 0.4, ivec2(34, 21), 18);
	float facet = 0.66 * f1.x + 0.34 * f2.x, tint = 0.6 * f1.y + 0.4 * f2.y;
	z += 0.135 * facet + 0.011 * grit + 0.020 * mid + 0.024 * streak;
	float seam = max(bedline, jointline * 0.8);
	z -= 0.026 * seam;

	float cleft = max(smoothstep(0.02, 0.28, b.under - z), 0.75 * shelf);            // foot of a block that stands in front
	float deep = smoothstep(0.27, 0.08, z);
	float hollow = max(cleft, deep * 0.8);

	vec3 col = nr_ramp(0.06 + 0.72 * b.rnd.y + 0.20 * hc.x + 0.16 * tint + 0.25 * low,
			rk_rgb(0x7E6652), rk_rgb(0x977C62), rk_rgb(0xAC9172), rk_rgb(0xC2A786));
	col = mix(col, rk_rgb(0x937D70), 0.55 * step(0.76, b.rnd.x));
	col *= 1.0 + 0.26 * streak + 0.10 * grit + 0.22 * facet + 0.20 * tint + 0.14 * (hb.x - 0.5) - 0.16 * (st - 0.5) * broken;
	col = mix(col, rk_rgb(0xB87C46), 0.30 * smoothstep(0.08, 0.45, rk_f(uv, ivec2(7, 4), 4, 23) + 0.2 * streak));   // rust of the sea wind
	float rim = smoothstep(0.20, 0.05, b.edge) * (1.0 - hollow);
	col = mix(col, rk_rgb(0xDCC29A), 0.40 * rim * smoothstep(-0.35, 0.25, mid + 0.5 * grit));          // worn edges
	float wear = (1.0 - smoothstep(0.02, 0.06, abs(ly - 0.045))) * step(0.62, hb.z) * step(0.5, fy);
	col = mix(col, rk_rgb(0xD2B68E), 0.20 * wear * (1.0 - hollow));
	col = mix(col, rk_rgb(0x4E4568), 0.50 * seam);
	col = mix(col, mix(rk_rgb(0x655680), rk_rgb(0x4A427A), deep), 0.82 * hollow);
	col = mix(col, rk_rgb(0xD8BE96), 0.35 * broken * (1.0 - smoothstep(0.015, 0.07, st)) * smoothstep(-0.3, 0.3, mid));
	// moss only on a few tops, hanging over the edge
	float fray = 0.5 * rk_f(uv, ivec2(34), 3, 27) + 0.35 * mid;
	float top = b.hs.y + b.q.y;                                    // metres under the top of the block (v grows downwards)
	float moss = smoothstep(0.02, 0.10, 0.22 + 0.30 * fray - top) * step(0.80, b.rnd2.z) * step(0.5, b.hs.x);
	float tuft = rk_f(uv, ivec2(90, 60), 3, 29);
	vec3 green = nr_ramp(0.5 + 0.9 * tuft + 0.4 * mid, rk_rgb(0x4E5A2C), rk_rgb(0x74803A), rk_rgb(0x98A048), rk_rgb(0xB6B85E));
	col = mix(col, green, moss * (1.0 - 0.6 * hollow));
	z += moss * (0.035 + 0.030 * tuft);
	c = col * CLIFF_GAIN;
	h = 0.04 + 0.94 * z / 0.92;
	r = 0.82 + 0.08 * grit - 0.16 * hollow + 0.06 * moss;
}
"""


# 3. Trodden snow: prints over prints, sled ruts, crumbs, blue hollows ---------------------------
def _snow_items():
    rng = random.Random(77)
    T = 6.0
    prints = []

    def walk(x, y, a, steps, size, soft):
        side = 1
        for _ in range(steps):
            a += (rng.random() - 0.5) * 0.30
            x, y = x + 0.60 * math.cos(a), y + 0.60 * math.sin(a)
            side = -side
            off = side * (0.10 + 0.03 * rng.random())
            prints.append(((x - off * math.sin(a)) % T, (y + off * math.cos(a)) % T, size * (0.95 + 0.1 * rng.random()),
                           a + side * 0.12 + (rng.random() - 0.5) * 0.2, side, soft * (0.8 + 0.4 * rng.random()), rng.random(), rng.random()))

    for i in range(40):  # old walks first: wide and soft; the last ones are crisp
        age = 1.0 - i / 39.0
        walk(rng.random() * T, rng.random() * T, rng.random() * math.tau, rng.randint(3, 7),
             0.140 + 0.050 * rng.random(), 0.38 + 0.60 * age ** 0.7)
    ruts = []
    for x, y, a, L, bend in ((1.2, 1.7, 0.35, 3.6, 0.16), (4.3, 4.4, 0.75, 3.2, -0.20), (4.2, 0.9, 2.5, 2.6, 0.12), (1.3, 4.7, 5.6, 2.4, -0.14)):
        ruts.append((x, y, L, a, bend, rng.random(), rng.random(), 0))
    return _table("FT", prints) + _table("SL", ruts)


_TROD = _snow_items() + """
const float T = 6.0;
// Distance outside a boot sole (heel, waist, ball), in units of half its length; x is forward.
float sn_sole(vec2 q, float side) {
	q.y -= 0.07 * side * (1.0 - q.x * q.x);
	float w = mix(0.31, 0.40, smoothstep(-0.55, 0.45, q.x)) - 0.055 * exp(-pow((q.x + 0.12) * 4.0, 2.0));
	float x = q.x - clamp(q.x, -0.70, 0.56);
	return length(vec2(x, q.y * (0.36 / w))) - 0.36;
}
void rk_mat(vec2 uv, out float h, out vec3 c, out float r) {
	float low = rk_f(uv, ivec2(4), 3, 3), mid = rk_f(rk_warp(uv, ivec2(8), 2, 0.02, 4), ivec2(14), 3, 5);
	float lump = rk_f(uv, ivec2(38), 3, 7), grain = rk_f(uv, ivec2(170), 2, 9), fine = rk_n(uv, ivec2(460), 8);
	vec2 wuv = rk_warp(uv, ivec2(26), 3, 0.0032, 11);
	float dent = smoothstep(0.55, 0.0, rk_vor(rk_warp(uv, ivec2(9), 2, 0.02, 14), ivec2(17), 1.0, 12).f1);
	float z = 0.078 + 0.018 * low + 0.012 * mid + 0.0060 * lump - 0.014 * dent;
	float blue = 0.0, crisp = 0.0, packed_ = 0.0;

	// runners of the sleds: two pressed grooves with a crumbled lip, worn away in places
	for (int i = 0; i < SLN; i++) {
		vec2 d = nr_near(wuv, SLA[i].xy / T) * T;
		if (length(d) > SLA[i].z * 0.62) continue;
		vec2 a = sh_arc(d, SLA[i].w, SLA[i].z, SLB[i].x);
		float live = smoothstep(0.0, 0.18, a.x) * smoothstep(1.0, 0.82, a.x) * smoothstep(-0.55, 0.0, rk_f(uv, ivec2(6), 2, 13));
		float x = abs(abs(a.y) - 0.30);
		float flat_ = live * (1.0 - smoothstep(0.016, 0.060, x));
		z = mix(z, 0.052 + 0.014 * low + 0.004 * lump, 0.85 * flat_);
		z += live * 0.008 * smoothstep(0.036, 0.060, x) * (1.0 - smoothstep(0.062, 0.125, x)) * (1.0 + 0.9 * lump);
		blue = max(blue * (1.0 - flat_), 0.55 * flat_);
		packed_ = max(packed_, flat_);
	}
	for (int i = 0; i < FTN; i++) {
		vec2 d = nr_near(wuv, FTA[i].xy / T) * T;
		float R = FTA[i].z;
		if (length(d) > R * 2.1) continue;
		vec4 b = FTB[i];
		vec2 q = nr_rot(d, FTA[i].w) / R;
		float e = sn_sole(q, b.x) + (0.04 + 0.16 * b.y) * lump;
		float wall = mix(0.05, 0.55, b.y);
		float in_ = 1.0 - smoothstep(-wall, wall * 0.35, e);
		float floor_ = mix(0.026, 0.058, b.y) + 0.012 * low + 0.006 * b.z - 0.006 * smoothstep(-0.2, -0.9, q.x) + 0.004 * lump;
		floor_ += (1.0 - b.y) * 0.0030 * smoothstep(-0.3, 0.6, sin(q.x * 27.0)) * smoothstep(-0.05, -0.16, e) * step(0.55, b.w);     // cleats
		z = mix(z, min(z, floor_ + 0.004), in_);
		float rim = smoothstep(0.0, wall * 0.5, e) * (1.0 - smoothstep(wall * 0.5, 0.26 + wall, e));
		z += rim * mix(0.013, 0.005, b.y) * (1.0 + 1.1 * lump);
		blue = mix(blue, mix(1.0, 0.6, b.y), in_);
		blue *= 1.0 - 0.7 * rim;
		crisp = mix(crisp, 1.0 - b.y, in_);
	}
	// crumbs thrown up by the feet: loose bits in company
	rk_cell k1 = rk_vor(rk_warp(uv, ivec2(110), 2, 0.0035, 15), ivec2(74), 1.0, 17), k2 = rk_vor(rk_warp(uv, ivec2(130), 2, 0.0014, 16) + 0.3, ivec2(150), 1.0, 19);
	float herd = smoothstep(0.02, 0.40, rk_f(uv, ivec2(9), 3, 21));
	float s1 = 0.20 + 0.18 * k1.rnd.y, s2 = 0.20 + 0.15 * k2.rnd.y;
	float bit1 = step(1.0 - 0.22 * herd, k1.rnd.x) * sqrt(max(0.0, 1.0 - pow(k1.f1 / s1, 2.0)));
	float bit2 = step(1.0 - 0.26 * herd, k2.rnd.x) * sqrt(max(0.0, 1.0 - pow(k2.f1 / s2, 2.0)));
	float under = max(step(1.0 - 0.22 * herd, k1.rnd.x) * (1.0 - smoothstep(s1, s1 + 0.16, k1.f1)), step(1.0 - 0.26 * herd, k2.rnd.x) * (1.0 - smoothstep(s2, s2 + 0.14, k2.f1)) * 0.7);

	vec3 snow = nr_ramp(0.58 + 0.26 * low + 0.60 * mid + 0.40 * lump, rk_rgb(0xAEC6DE), rk_rgb(0xC6D9E8), rk_rgb(0xDBE6EC), rk_rgb(0xF0EEE6));
	float deep = smoothstep(0.075, 0.034, z);
	snow = mix(snow, mix(rk_rgb(0x9DBBDA), rk_rgb(0x7D9FCB), deep), 0.70 * blue);
	snow = mix(snow, rk_rgb(0x8E9FD0), 0.30 * deep * smoothstep(0.0, 0.4, mid));
	snow = mix(snow, rk_rgb(0xF6F0E4), 0.65 * smoothstep(0.086, 0.112, z));
	snow *= 1.0 + 0.035 * grain + 0.030 * fine + 0.05 * nr_brush(uv, ivec2(20, 60), 23);
	// a little trodden dirt and straw in the freshest prints
	rk_cell g = rk_vor(uv + 0.6, ivec2(210), 1.0, 25);
	snow = mix(snow, rk_rgb(0x8A7E7C), 0.55 * step(g.f1, 0.22) * step(0.93, g.rnd.x + 0.05 * crisp) );
	snow = mix(snow, snow * vec3(0.80, 0.86, 0.94), 0.8 * under);
	float bit = max(bit1, bit2);
	snow = mix(snow, rk_rgb(0xEEF1F0), 0.75 * bit);
	z += max(0.011 * bit1 * (0.6 + k1.rnd.z), 0.006 * bit2) + 0.0009 * grain;
	c = snow * SNOW_GAIN;
	h = 0.03 + 0.94 * z / 0.135;
	r = 0.86 - 0.26 * packed_ - 0.12 * blue * crisp + 0.05 * grain;
}
"""

# Final balance on the mean colour the light of each land was tuned to.
_GAIN = {"SILT_GAIN": (0.98, 0.98, 1.01), "CLIFF_GAIN": (0.94, 0.945, 0.945), "SNOW_GAIN": (0.90, 0.93, 0.96)}


def _recipe(code, strength):
    for key, rgb in _GAIN.items():
        code = code.replace(key, "vec3(%.3f, %.3f, %.3f)" % rgb)

    def recipe(g):
        _custom(g, _SHORE + code, strength)
    return recipe


MATERIALS = {
    "shore_silt": Material(
        _recipe(_SILT, 0.45), 5.0, 0.06, "ground", ("narrows",),
        "Sabbia umida di marea: increspature, cumuletti di arenicola, conchiglie rotte, solchi e veli d'acqua", 0.35),
    "shore_cliff": Material(
        _recipe(_CLIFF, 1.0), 9.0, 0.60, "ground", ("narrows",),
        "Falesia ocra bruna a blocchi alti spezzati e cenge, viola nelle fenditure, muschio su poche cenge", 0.40),
    "trod_snow": Material(
        _recipe(_TROD, 0.6), 6.0, 0.13, "ground", ("floe",),
        "Neve battuta: impronte sovrapposte, solchi di slitta, grumi e conche azzurre", 0.30),
}
