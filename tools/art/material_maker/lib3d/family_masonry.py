"""Masonry of the 3D library: walls and built floors.

The stone layouts are small GLSL "shader" nodes inside the Material Maker graph (periodic, so the
tile repeats; editable in the GUI): the stock brick nodes only give straight courses. Everything
else (grain, colour, moss, lichen, roughness) is made of stock nodes.
"""
from common import Material

# Periodic helpers shared by the layout nodes. uv: tile coordinates, distances in tile units.
LIB = r"""
float msn_h(vec2 p, float s) {
	p = mod(p, 997.0);
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973) + s * 0.1373);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
float msn_n(vec2 uv, vec2 per, float s) {
	vec2 p = uv * per, i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(msn_h(mod(i, per), s), msn_h(mod(i + vec2(1.0, 0.0), per), s), f.x),
		mix(msn_h(mod(i + vec2(0.0, 1.0), per), s), msn_h(mod(i + vec2(1.0), per), s), f.x), f.y);
}
float msn_f(vec2 uv, float per, float s) {
	return (msn_n(uv, vec2(per), s) * 4.0 + msn_n(uv, vec2(per * 2.0), s + 1.0) * 2.0
		+ msn_n(uv, vec2(per * 4.0), s + 2.0)) / 7.0;
}
vec2 msn_warp(vec2 uv, float per, float amount, float s) {
	return uv + amount * (vec2(msn_f(uv, per, s), msn_f(uv, per, s + 7.0)) - 0.5);
}
float msn_row(float i, float x, float rows, float hvar, float wave, float s) {
	float k = mod(i, rows);
	return (i + hvar * (msn_h(vec2(k, 3.0), s) - 0.5)
		+ wave * (msn_n(vec2(x, 0.5), vec2(7.0, 1.0), s + k * 1.7) - 0.5)) / rows;
}
/* Coursed stones. Returns (distance to the joint, id, u, v), u and v in -0.5..0.5 inside the stone.
   bond: 0 random row offset, 0.5 running bond. split: share of stones cut in two thin ones. */
vec4 msn_course(vec2 uv, float rows, float cols, float hvar, float wvar, float wave, float slant,
		float corner, float bond, float split, float s) {
	float i = floor(uv.y * rows);
	if (uv.y < msn_row(i, uv.x, rows, hvar, wave, s)) i -= 1.0;
	else if (uv.y >= msn_row(i + 1.0, uv.x, rows, hvar, wave, s)) i += 1.0;
	float y0 = msn_row(i, uv.x, rows, hvar, wave, s), y1 = msn_row(i + 1.0, uv.x, rows, hvar, wave, s);
	float row = mod(i, rows);
	float n = cols;
	float off = bond > 0.0 ? bond * mod(row, 2.0) : msn_h(vec2(row, 11.0), s);
	float lean = slant * (uv.y - (y0 + y1) * 0.5) * n;
	float x = uv.x * n + off;
	float k = floor(x);
	float x0 = 0.0, x1 = 0.0;
	for (int t = 0; t < 3; t++) {
		x0 = k + wvar * (msn_h(vec2(mod(k, n), row), s) - 0.5) + lean * (msn_h(vec2(mod(k, n), row + 40.0), s) - 0.5);
		x1 = k + 1.0 + wvar * (msn_h(vec2(mod(k + 1.0, n), row), s) - 0.5) + lean * (msn_h(vec2(mod(k + 1.0, n), row + 40.0), s) - 0.5);
		if (x < x0) k -= 1.0; else if (x >= x1) k += 1.0; else break;
	}
	vec2 key = vec2(mod(k, n), row);
	float u = (x - x0) / (x1 - x0);
	if (msn_h(key + 80.0, s) < split) {
		float m = y0 + (y1 - y0) * (0.38 + 0.24 * msn_h(key + 90.0, s)
			+ 0.18 * (u - 0.5) * (msn_h(key + 91.0, s) - 0.5));
		if (uv.y < m) { y1 = m; key.y += 200.0; } else { y0 = m; key.y += 300.0; }
	}
	float dx = min(x - x0, x1 - x) / n, dy = min(uv.y - y0, y1 - uv.y);
	float r = corner * (0.5 + msn_h(key + 5.0, s));
	vec2 q = max(vec2(r - dx, r - dy), 0.0);
	float d = (q.x > 0.0 && q.y > 0.0) ? r - length(q) : min(dx, dy);
	return vec4(d, msn_h(key, s + 2.0), u - 0.5, (uv.y - y0) / max(y1 - y0, 0.001) - 0.5);
}
/* Polygonal stones (periodic voronoi, flattened by squash > 1), rounded corners. Same returns,
   u and v are the offset from the stone's centre in cells. */
vec4 msn_cells(vec2 uv, vec2 size, float squash, float jitter, float roundness, float s) {
	vec2 m = vec2(1.0, squash);
	vec2 n = floor(uv * size);
	vec2 best = vec2(0.0), bc = vec2(0.0);
	float md = 1e9;
	for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
		vec2 c = n + vec2(float(i), float(j)), w = mod(c, size);
		vec2 r = ((c + 0.5 + jitter * (vec2(msn_h(w, s), msn_h(w + 17.0, s)) - 0.5)) / size - uv) * m;
		if (dot(r, r) < md) { md = dot(r, r); best = r; bc = c; }
	}
	float d = 1e9;
	for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
		vec2 c = bc + vec2(float(i), float(j)), w = mod(c, size);
		if (i == 0 && j == 0) continue;
		vec2 r = ((c + 0.5 + jitter * (vec2(msn_h(w, s), msn_h(w + 17.0, s)) - 0.5)) / size - uv) * m;
		float e = dot(0.5 * (best + r), normalize(r - best));
		float h = clamp(0.5 + 0.5 * (e - d) / roundness, 0.0, 1.0);
		d = mix(e, d, h) - roundness * h * (1.0 - h);
	}
	vec2 local = -best / m * size;
	return vec4(d, msn_h(mod(bc, size), s + 2.0), local.x, local.y);
}
"""


def layout(g, body, outputs=("x", "y", "z"), more=None):
    """A shader node whose GLSL function returns a vec4; each listed component is a grey output.
    `more` is a second (body, outputs) pair in the same node: its ports follow the first ones."""
    name = g.node("shader")
    code, ports = LIB, []
    for n, (text, comps) in enumerate([(body, outputs)] + ([more] if more else [])):
        fn = "msn_%s_%s_%d" % (g.name, name, n)
        code += "\nvec4 %s(vec2 uv) {\n\tuv = fract(uv);\n%s\n}\n" % (fn, text)
        ports += [{"type": "f", "f": "%s($uv).%s" % (fn, c)} for c in comps]
    g.nodes[-1]["shader_model"] = {"name": name, "code": "", "instance": "", "inputs": [],
                                   "parameters": [], "global": code, "outputs": ports}
    return name


def noise(g, seed, scale, iterations=4, persistence=0.55, kind=1, scale_y=None):
    return g.node("fbm2", seed=seed, noise=kind, scale_x=scale, scale_y=scale_y or scale,
                  folds=0, iterations=iterations, persistence=persistence, offset=0)


def add(g, height, grain, amount):
    """height + (grain - 0.5) * amount."""
    g_ = g.remap(grain, [(0.0, 0.0), (1.0, amount)])
    up = g.math(height, g_, op=0)
    return g.math(up, None, op=1, default_b=amount * 0.5)


def mottle(g, colour, seed, scale, dark, light, amount=0.8):
    tone = g.colorize(noise(g, seed, scale, 5, 0.6), [(0.25, dark), (0.5, "#808080"), (0.75, light)])
    return g.blend(tone, colour, mode=6, amount=amount)


def patches(g, colour, paint, seed, scale, low, high, amount=1.0, within=None):
    """Paints `paint` over `colour` where a noise passes `low`..`high` (lichen, stains, moss)."""
    mask = g.remap(noise(g, seed, scale, 6, 0.68), [(0.0, 0.0), (low, 0.0), (high, 1.0), (1.0, 1.0)])
    if within is not None:
        mask = g.math(mask, within, op=2)
    return g.blend(paint, colour, mask, amount=amount)


def flat(g, stops, seed=90, scale=24):
    return g.colorize(noise(g, seed, scale, 5, 0.65), stops)


# --- 1. dry stone ----------------------------------------------------------------------------
def drystone_wall(g):
    st = layout(g, r"""
	vec2 p = msn_warp(uv, 9.0, 0.022, 3.0);
	vec4 c = msn_course(p, 10.0, 6.0, 0.85, 0.95, 0.40, 0.8, 0.026, 0.0, 0.34, 5.0);
	float id = c.y, i2 = fract(id * 7.31), i3 = fract(id * 13.77);
	float d = c.x - 0.0075 * msn_f(uv, 28.0, 9.0) * 1.2 + 0.0035;
	float m = smoothstep(0.0015, 0.0042, d);
	float t = clamp(d / 0.020, 0.0, 1.0);
	float dome = 1.0 - (1.0 - t) * (1.0 - t);
	float h = 0.30 + 0.32 * dome + 0.30 * i2 + 0.30 * (i3 - 0.5) * c.z + 0.22 * (i2 - 0.5) * c.w;
	float lump = msn_f(uv + id, 14.0, 21.0);
	h += (abs(lump - 0.5) * -0.30 + 0.05) * dome;
	h = mix(0.04 + 0.14 * msn_f(uv, 40.0, 30.0), h, m);
	return vec4(clamp(h, 0.0, 1.0), id, m, c.w + 0.5);
""", ("x", "y", "z"))
    grain = noise(g, 11, 60, 4, 0.65)
    height = add(g, st, grain, 0.05)
    stone = g.colorize(st, [
        (0.0, "#B49A70"), (0.14, "#D8B884"), (0.28, "#948470"), (0.42, "#C9A56E"),
        (0.56, "#AA9C7E"), (0.70, "#B58A5C"), (0.84, "#DEC492"), (1.0, "#8A8474")],
        src_port=1, interpolation=0)
    stone = mottle(g, stone, 12, 7, "#5E5048", "#D0B88C", 0.5)
    stone = mottle(g, stone, 13, 30, "#5C5048", "#B8AC98", 0.35)
    stone = patches(g, stone, flat(g, [(0.3, "#B0A888"), (0.7, "#CEC29C")]), 14, 9, 0.60, 0.68, 0.7)
    stone = patches(g, stone, flat(g, [(0.3, "#9C7E42"), (0.7, "#B8964E")], 91), 15, 13, 0.67, 0.73, 0.6)
    gap = flat(g, [(0.3, "#2A2119"), (0.7, "#544330")])
    albedo = g.blend(stone, gap, g.link(st, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 2, 0))
    moss = flat(g, [(0.3, "#46501F"), (0.55, "#6B7328"), (0.75, "#98963C")], 92, 60)
    low = g.remap(height, [(0.0, 1.0), (0.3, 1.0), (0.62, 0.0), (1.0, 0.0)])
    albedo = patches(g, albedo, moss, 16, 4, 0.60, 0.69, 0.95, within=low)
    rough = g.remap(grain, [(0.0, 0.78), (1.0, 0.96)])
    g.material(albedo, height, roughness=rough, normal_strength=1.0)


# --- 2. city ashlar --------------------------------------------------------------------------
def ashlar_city(g):
    st = layout(g, r"""
	vec2 p = msn_warp(uv, 24.0, 0.006, 3.0);
	vec4 c = msn_course(p, 6.0, 3.0, 0.45, 0.55, 0.05, 0.02, 0.006, 0.0, 0.0, 41.0);
	float id = c.y, i2 = fract(id * 7.31), i3 = fract(id * 13.77);
	float chip = max(msn_f(uv, 18.0, 9.0) - 0.56, 0.0) * 0.075;
	float d = c.x - chip - 0.0012 * msn_f(uv, 60.0, 4.0);
	float m = smoothstep(0.0016, 0.0032, d);
	float edge = smoothstep(0.002, 0.012, d);
	float margin = smoothstep(0.019, 0.023, d);
	float h = 0.50 + 0.22 * edge + 0.10 * margin + 0.10 * (i2 - 0.5) + 0.10 * (i3 - 0.5) * c.z;
	float face = msn_f(uv + id, 9.0, 21.0);
	h += (face - 0.5) * (i3 > 0.55 ? 0.50 : 0.16) * margin;
	h -= chip * 3.0;
	h = mix(0.28 + 0.14 * msn_f(uv, 50.0, 30.0), h, m);
	return vec4(clamp(h, 0.0, 1.0), id, m, margin);
""", ("x", "y", "z", "w"))
    grain = noise(g, 21, 72, 4, 0.65)
    tool = g.node("fbm2", seed=22, noise=1, scale_x=90, scale_y=14, folds=0, iterations=3,
                  persistence=0.6, offset=0)
    height = add(g, add(g, st, grain, 0.07), tool, 0.05)
    stone = g.colorize(st, [
        (0.0, "#B3A181"), (0.16, "#D2BF98"), (0.32, "#8A8172"), (0.48, "#C2A67C"),
        (0.64, "#999A90"), (0.80, "#D8C9A6"), (1.0, "#7C6E60")], src_port=1, interpolation=0)
    stone = mottle(g, stone, 23, 5, "#66564C", "#D2C09C", 0.65)
    stone = mottle(g, stone, 24, 36, "#5E544E", "#BCB4A4", 0.4)
    stone = mottle(g, stone, 25, 110, "#3E3834", "#E0D8C8", 0.45)
    streak = g.node("fbm2", seed=26, noise=1, scale_x=28, scale_y=3, folds=0, iterations=4,
                    persistence=0.6, offset=0)
    stain = g.remap(streak, [(0.0, 0.0), (0.52, 0.0), (0.72, 0.55), (1.0, 0.7)])
    stone = g.blend(flat(g, [(0.0, "#5F5448"), (1.0, "#726452")]), stone, stain, amount=0.7)
    mortar = flat(g, [(0.3, "#6E6152"), (0.7, "#8C7E69")])
    albedo = g.blend(stone, mortar, g.link(st, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 2, 0))
    moss = flat(g, [(0.3, "#565C2E"), (0.7, "#8A8640")], 92, 70)
    low = g.remap(height, [(0.0, 1.0), (0.5, 1.0), (0.66, 0.0), (1.0, 0.0)])
    albedo = patches(g, albedo, moss, 27, 3, 0.58, 0.68, 0.9, within=low)
    rough = g.remap(grain, [(0.0, 0.7), (1.0, 0.92)])
    g.material(albedo, height, roughness=rough, normal_strength=1.0)


# --- 3. fieldstone and mortar ----------------------------------------------------------------
def fieldstone_mortar(g):
    st = layout(g, r"""
	vec2 p = msn_warp(uv, 8.0, 0.045, 3.0);
	vec4 c = msn_cells(p, vec2(6.0, 7.0), 1.25, 0.95, 0.022, 13.0);
	float id = c.y, i2 = fract(id * 7.31), i3 = fract(id * 13.77);
	float d = c.x - 0.011 - 0.012 * i3 * i3 - 0.006 * (msn_f(uv, 30.0, 9.0) - 0.5);
	float m = smoothstep(0.0, 0.004, d);
	float t = clamp(d / 0.05, 0.0, 1.0);
	float dome = sqrt(t * (2.0 - t));
	float h = 0.38 + 0.40 * dome + 0.18 * i2 + 0.20 * (i3 - 0.5) * c.z + 0.15 * (i2 - 0.5) * c.w;
	h += (0.08 - abs(msn_f(uv + id, 11.0, 21.0) - 0.5) * 0.55) * dome;
	float mortar = 0.24 + 0.26 * msn_f(uv, 22.0, 30.0);
	h = mix(mortar, h, m);
	return vec4(clamp(h, 0.0, 1.0), id, m, t);
""")
    grain = noise(g, 31, 56, 4, 0.65)
    sand = noise(g, 32, 90, 3, 0.7, kind=0)
    height = add(g, add(g, st, grain, 0.08), sand, 0.06)
    stone = g.colorize(st, [
        (0.0, "#94724C"), (0.13, "#77787A"), (0.27, "#BC9C68"), (0.40, "#5E524C"),
        (0.53, "#A4603F"), (0.66, "#999484"), (0.80, "#C4AE84"), (1.0, "#6E6648")],
        src_port=1, interpolation=0)
    stone = mottle(g, stone, 33, 9, "#453830", "#D0B88C", 0.95)
    stone = mottle(g, stone, 34, 48, "#4A423E", "#BCB4A0", 0.5)
    stone = patches(g, stone, flat(g, [(0.3, "#A6A488"), (0.7, "#C2BC9A")]), 35, 11, 0.62, 0.68, 0.8)
    mortar = flat(g, [(0.3, "#85714F"), (0.5, "#978260"), (0.7, "#A6916C")], 93, 40)
    mortar = mottle(g, mortar, 36, 100, "#4A3E32", "#C8BCA0", 0.6)
    albedo = g.blend(stone, mortar, g.link(st, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 2, 0))
    damp = g.remap(noise(g, 37, 3, 5, 0.62), [(0.0, 0.0), (0.5, 0.0), (0.68, 1.0), (1.0, 1.0)])
    albedo = g.blend(flat(g, [(0.0, "#4E4232"), (1.0, "#6A5A42")]), albedo, damp, amount=0.45)
    rough = g.remap(grain, [(0.0, 0.76), (1.0, 0.95)])
    g.material(albedo, height, roughness=rough, normal_strength=1.0)


# --- 4. old brick ----------------------------------------------------------------------------
def old_brick(g):
    st = layout(g, r"""
	vec2 p = msn_warp(uv, 14.0, 0.011, 3.0);
	vec4 c = msn_course(p, 18.0, 6.0, 0.12, 0.16, 0.14, 0.02, 0.008, 0.5, 0.0, 61.0);
	float id = c.y, i2 = fract(id * 7.31), i3 = fract(id * 13.77), i4 = fract(id * 29.13);
	float bite = max(msn_f(uv, 20.0, 9.0) - 0.54, 0.0) * (i4 > 0.8 ? 0.08 : 0.022);
	float d = c.x - 0.0022 - bite - 0.003 * (msn_f(uv, 56.0, 4.0) - 0.5);
	float m = smoothstep(0.0, 0.0022, d);
	float t = clamp(d / 0.009, 0.0, 1.0);
	float h = 0.45 + 0.24 * sqrt(t) + 0.24 * (i2 - 0.5) + 0.22 * (i3 - 0.5) * c.z + 0.16 * (i4 - 0.5) * c.w;
	h += (msn_f(uv + id, 24.0, 21.0) - 0.5) * 0.20;
	if (i4 < 0.055) h -= 0.24;
	h -= bite * 4.0;
	float mortar = 0.26 + 0.20 * msn_f(uv, 36.0, 30.0);
	h = mix(mortar, h, m);
	return vec4(clamp(h, 0.0, 1.0), id, m, t);
""")
    grain = noise(g, 41, 80, 4, 0.65)
    height = add(g, st, grain, 0.09)
    brick = g.colorize(st, [
        (0.0, "#9C5F47"), (0.11, "#B47C58"), (0.22, "#865043"), (0.33, "#BC8C62"),
        (0.45, "#94604C"), (0.57, "#70504A"), (0.69, "#AA6E50"), (0.80, "#C29C78"),
        (0.90, "#66504A"), (1.0, "#A87252")], src_port=1, interpolation=0)
    brick = mottle(g, brick, 42, 9, "#5E4038", "#C09A80", 0.6)
    brick = mottle(g, brick, 43, 48, "#584440", "#B8A090", 0.35)
    mortar = flat(g, [(0.3, "#9A8770"), (0.7, "#C2AF92")], 93, 50)
    albedo = g.blend(brick, mortar, g.link(st, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 2, 0))
    albedo = patches(g, albedo, flat(g, [(0.3, "#C9BBA6"), (0.7, "#DDD0BA")]), 44, 5, 0.60, 0.74, 0.6)
    albedo = patches(g, albedo, flat(g, [(0.3, "#4A3A36"), (0.7, "#64504A")]), 45, 3, 0.55, 0.72, 0.4)
    moss = flat(g, [(0.3, "#55592A"), (0.7, "#86823A")], 92, 70)
    low = g.remap(height, [(0.0, 1.0), (0.45, 1.0), (0.6, 0.0), (1.0, 0.0)])
    albedo = patches(g, albedo, moss, 46, 4, 0.60, 0.68, 0.9, within=low)
    rough = g.remap(grain, [(0.0, 0.74), (1.0, 0.94)])
    g.material(albedo, height, roughness=rough, normal_strength=1.0)


# --- 5. cracked lime plaster -------------------------------------------------------------------
PLASTER = r"""
	vec2 p = msn_warp(uv, 12.0, 0.05, 3.0);
	float big = msn_f(p, 3.0, 77.0) + 0.22 * (msn_f(uv, 14.0, 5.0) - 0.5);
	float hole = smoothstep(0.575, 0.581, big);
	float near = smoothstep(0.48, 0.54, big);
	/* lath in the upper half of the tile, stones elsewhere */
	float lath = step(fract(uv.y + 0.42 + 0.08 * msn_n(uv, vec2(3.0), 2.0)), 0.5);
	vec4 c = msn_course(msn_warp(uv, 10.0, 0.03, 8.0), 14.0, 7.0, 0.7, 0.7, 0.6, 0.4, 0.016, 0.0, 0.2, 19.0);
	float ds = c.x - 0.004 * msn_f(uv, 30.0, 9.0);
	float stone = smoothstep(0.001, 0.006, ds);
	float sh = mix(0.12, 0.26 + 0.20 * sqrt(clamp(ds / 0.016, 0.0, 1.0)) + 0.12 * c.y
		+ 0.14 * (msn_f(uv + c.y, 22.0, 3.0) - 0.5), stone);
	float yl = uv.y * 30.0 + 0.5 * (msn_n(uv, vec2(5.0, 1.0), 6.0) - 0.5);
	float strip = smoothstep(0.02, 0.14, fract(yl)) * (1.0 - smoothstep(0.62, 0.76, fract(yl)));
	float lh = mix(0.10, 0.34 + 0.08 * msn_h(vec2(mod(floor(yl), 30.0), 0.0), 4.0)
		+ 0.10 * (msn_n(uv, vec2(9.0, 120.0), 12.0) - 0.5), strip);
	float under = mix(sh, lh, lath);
	float body = mix(stone, strip, lath);
	/* cracks: cell borders, only in places and running into the holes */
	vec4 k = msn_cells(msn_warp(uv, 16.0, 0.05, 31.0), vec2(6.0, 4.0), 0.9, 1.0, 0.002, 23.0);
	float crack = (1.0 - smoothstep(0.0008, 0.0035, k.x))
		* max(smoothstep(0.50, 0.58, msn_f(uv, 5.0, 55.0)), near);
	float coat = 0.80 + 0.22 * (msn_f(uv, 4.0, 61.0) - 0.5) + 0.07 * (msn_f(uv, 15.0, 62.0) - 0.5)
		- 0.10 * near - 0.22 * crack;
	float h = mix(coat, under, hole);
"""


def lime_plaster(g):
    st = layout(g, PLASTER + r"""
	return vec4(clamp(h, 0.0, 1.0), c.y, hole, crack * (1.0 - hole));
""", ("x", "y", "z", "w"),
                more=(PLASTER + r"""
	float lip = smoothstep(0.553, 0.570, big) * (1.0 - hole);
	return vec4(lath * hole, body * hole, lip, near);
""", ("x", "y", "z")))
    grain = noise(g, 51, 64, 4, 0.62)
    height = add(g, st, grain, 0.05)

    def port(src, n):
        return g.link(src, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), n, 0)

    plaster = flat(g, [(0.3, "#C4A578"), (0.5, "#D3BC92"), (0.7, "#DCCBA6")], 94, 3)
    plaster = mottle(g, plaster, 52, 9, "#6A503C", "#E8D8B0", 0.8)
    plaster = mottle(g, plaster, 53, 70, "#605040", "#D8CCB0", 0.45)
    streak = g.node("fbm2", seed=54, noise=1, scale_x=22, scale_y=3, folds=0, iterations=5,
                    persistence=0.62, offset=0)
    stain = g.remap(streak, [(0.0, 0.0), (0.5, 0.0), (0.72, 0.8), (1.0, 1.0)])
    plaster = g.blend(flat(g, [(0.0, "#8C6E4C"), (1.0, "#A68A60")]), plaster, stain, amount=0.55)
    plaster = g.blend(flat(g, [(0.0, "#E4D6B4"), (1.0, "#EEE2C4")]), plaster, port(st, 6), amount=0.8)
    plaster = g.blend(flat(g, [(0.0, "#4A382A"), (1.0, "#665040")]), plaster, port(st, 3), amount=0.85)
    stones = g.colorize(st, [(0.0, "#8A6E54"), (0.2, "#776C60"), (0.4, "#9C7A54"), (0.6, "#8C5C46"),
                             (0.8, "#948470"), (1.0, "#6E6258")], src_port=1, interpolation=0)
    stones = mottle(g, stones, 55, 30, "#3E302A", "#D4BC94", 0.9)
    wood = g.node("fbm2", seed=56, noise=1, scale_x=6, scale_y=110, folds=0, iterations=4,
                  persistence=0.6, offset=0)
    wood = g.colorize(wood, [(0.3, "#57402C"), (0.5, "#7C5E40"), (0.7, "#9A7A54")])
    under = g.blend(wood, stones, port(st, 4))
    gap = flat(g, [(0.3, "#3A2C20"), (0.7, "#6A543C")])
    under = g.blend(under, gap, port(st, 5))
    albedo = g.blend(under, plaster, port(st, 2))
    rough = g.remap(grain, [(0.0, 0.82), (1.0, 0.96)])
    g.material(albedo, height, roughness=rough, normal_strength=0.9)


# --- 6. flagstones ---------------------------------------------------------------------------
def mossy_flagstones(g):
    st = layout(g, r"""
	vec2 p = msn_warp(msn_warp(uv, 6.0, 0.07, 3.0), 20.0, 0.02, 4.0);
	vec4 c = msn_cells(p, vec2(4.0, 4.0), 1.15, 0.9, 0.04, 29.0);
	float id = c.y, i2 = fract(id * 7.31), i3 = fract(id * 13.77), i4 = fract(id * 29.13);
	float chip = max(msn_f(uv, 14.0, 9.0) - 0.55, 0.0) * 0.07;
	float d = c.x - 0.006 - 0.006 * i4 - chip;
	float crack = 0.0;
	if (i4 > 0.52) {
		float line = c.z * cos(i2 * 6.28) + c.w * sin(i2 * 6.28) + (msn_f(uv, 16.0, 44.0) - 0.5) * 0.55;
		crack = 1.0 - smoothstep(0.006, 0.026, abs(line));
	}
	float m = smoothstep(0.0, 0.004, d);
	float t = clamp(d / 0.028, 0.0, 1.0);
	float dome = 1.0 - (1.0 - t) * (1.0 - t);
	float h = 0.46 + 0.26 * dome + 0.18 * (i2 - 0.5) + 0.16 * (i3 - 0.5) * c.z + 0.14 * (i4 - 0.5) * c.w;
	h += (msn_f(uv + id, 6.0, 21.0) - 0.5) * 0.30 * dome;
	h -= max(msn_f(uv, 24.0, 33.0) - 0.60, 0.0) * 0.7;
	h -= crack * 0.22 + chip * 2.5;
	float soil = 0.14 + 0.24 * msn_f(uv, 30.0, 30.0);
	h = mix(soil, h, m);
	return vec4(clamp(h, 0.0, 1.0), id, m, max(crack, 1.0 - smoothstep(0.0, 0.022, d)));
""", ("x", "y", "z", "w"))
    grain = noise(g, 61, 72, 4, 0.65)
    near_joint = g.link(st, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 3, 0)
    tuft = g.remap(noise(g, 67, 5, 6, 0.66), [(0.0, 0.0), (0.49, 0.0), (0.58, 1.0), (1.0, 1.0)])
    moss_mask = g.math(near_joint, tuft, op=2)
    cushion = noise(g, 68, 56, 3, 0.7, kind=3)
    base = add(g, st, grain, 0.08)
    height = g.math(base, g.math(moss_mask, g.remap(cushion, [(0.0, 0.34), (1.0, 0.08)]), op=2), op=0)
    stone = g.colorize(st, [
        (0.0, "#8D8472"), (0.15, "#B5A582"), (0.3, "#666A6C"), (0.45, "#BBA98E"),
        (0.6, "#776B5C"), (0.75, "#989A90"), (0.88, "#A0805E"), (1.0, "#C6BC9E")],
        src_port=1, interpolation=0)
    stone = mottle(g, stone, 62, 6, "#564A42", "#C2B494", 0.65)
    stone = mottle(g, stone, 63, 40, "#504A46", "#B4AEA0", 0.45)
    stone = mottle(g, stone, 64, 120, "#34302E", "#E0DACC", 0.45)
    stone = patches(g, stone, flat(g, [(0.3, "#ABA789"), (0.7, "#BEB898")]), 65, 10, 0.63, 0.70, 0.7)
    soil = flat(g, [(0.3, "#33281C"), (0.7, "#62503A")], 95, 60)
    albedo = g.blend(stone, soil, g.link(st, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 2, 0))
    moss = flat(g, [(0.3, "#3F4C1C"), (0.5, "#647026"), (0.68, "#8F9234"), (0.82, "#B0A848")], 92, 48)
    albedo = g.blend(moss, albedo, moss_mask)
    rough = g.blend(g.remap(grain, [(0.0, 0.96), (1.0, 0.99)]),
                    g.remap(noise(g, 66, 7, 5, 0.6), [(0.25, 0.52), (0.75, 0.86)]), moss_mask)
    g.material(albedo, height, roughness=rough, normal_strength=1.0)


# --- 7. carved frieze ------------------------------------------------------------------------
def carved_frieze(g):
    st = layout(g, r"""
	/* bands from the top: plain course, roll moulding, carved vine scroll, dentils, plain course */
	vec2 p = msn_warp(uv, 40.0, 0.004, 3.0);
	float y = p.y;
	float h = 0.55, carved = 0.0;
	float course = y < 0.17 ? 0.0 : (y > 0.83 ? 1.0 : 2.0);
	float joint = 1.0;
	float bx = fract(p.x * 2.0 + (course == 1.0 ? 0.5 : (course == 0.0 ? 0.17 : 0.0)));
	float block = mod(floor(p.x * 2.0 + (course == 1.0 ? 0.5 : (course == 0.0 ? 0.17 : 0.0))), 2.0);
	float dj = min(bx, 1.0 - bx) * 0.5;
	if (course != 2.0) {
		float dy = course == 0.0 ? min(y, 0.17 - y) : min(y - 0.83, 1.0 - y);
		float d = min(dj, dy) - max(msn_f(uv, 20.0, 9.0) - 0.57, 0.0) * 0.06;
		h = 0.34 + 0.26 * smoothstep(0.001, 0.014, d) + 0.10 * msn_h(vec2(block, course), 3.0)
			+ 0.14 * (msn_f(uv, 11.0, 5.0) - 0.5);
		joint = smoothstep(0.001, 0.004, d);
	}
	if (y >= 0.17 && y < 0.27) {           /* roll moulding with a fillet */
		float t = (y - 0.215) / 0.038;
		h = 0.30 + 0.66 * sqrt(max(1.0 - t * t, 0.0));
		if (abs(t) > 1.0) h = 0.36;
	} else if (y >= 0.27 && y < 0.73) {    /* sunk field with a running scroll, 3 waves a tile */
		h = 0.22 + 0.08 * msn_f(uv, 34.0, 7.0);
		float P = 1.0 / 3.0, yc = 0.50, A = 0.11;
		float w = 6.2831853 / P;
		float sy = yc + A * sin(p.x * w);
		float slope = A * w * cos(p.x * w);
		float stem = abs(y - sy) / sqrt(1.0 + slope * slope);
		float r = 0.020;
		float rel = sqrt(max(1.0 - pow(stem / r, 2.0), 0.0)) * 0.62;
		for (int k = -1; k <= 6; k++) {
			float fk = float(k);
			float side = mod(fk, 2.0) < 0.5 ? 1.0 : -1.0;   /* crest or trough */
			vec2 ctr = vec2((fk * 0.5 + 0.25) * P, yc - side * 0.022);
			vec2 q = p - ctr;
			q.x -= floor(q.x + 0.5);
			q.y *= side;
			float rr = length(q);
			if (rr < 0.13) {
				/* curled tendril: an archimedean spiral of 1.7 turns ending in a bud */
				float a = fract(atan(q.x, -q.y) / 6.2831853 + 0.5);
				for (int n = 0; n < 2; n++) {
					float turn = a + float(n);
					if (turn > 1.7) continue;
					float R = 0.108 - 0.050 * turn;
					float tw = 0.019 - 0.006 * turn;
					float ds = abs(rr - R) / tw;
					rel = max(rel, sqrt(max(1.0 - ds * ds, 0.0)) * (0.66 - 0.05 * turn));
				}
				float bud = length(q - vec2(0.004, 0.004)) / 0.030;
				rel = max(rel, sqrt(max(1.0 - bud * bud, 0.0)) * 0.72);
			}
			/* two pointed leaves in the hollow between two curls */
			for (int l = 0; l < 2; l++) {
				float ls = l == 0 ? -1.0 : 1.0;
				vec2 lc = vec2((fk * 0.5 + 0.5) * P + ls * 0.030, yc + ls * 0.135 * side);
				vec2 e = p - lc;
				e.x -= floor(e.x + 0.5);
				float ang = ls * side * 0.75;
				e = mat2(vec2(cos(ang), sin(ang)), vec2(-sin(ang), cos(ang))) * e;
				float u = e.x / 0.058;
				if (abs(u) < 1.0) {
					float half_w = 0.029 * (1.0 - u * u);
					float v = e.y / max(half_w, 0.0001);
					if (abs(v) < 1.0)
						rel = max(rel, (0.50 - 0.20 * v * v + 0.12 * abs(v)) * smoothstep(0.0, 0.25, 1.0 - abs(v))
							* smoothstep(0.0, 0.1, abs(v) + 0.02));
				}
			}
		}
		h += rel;
		carved = smoothstep(0.04, 0.16, rel);
		if (y < 0.285 || y > 0.715) { h = 0.66; carved = 0.6; }
	} else if (y >= 0.73 && y < 0.83) {    /* dentils */
		float dx = fract(p.x * 12.0);
		float d = min(min(dx - 0.20, 0.92 - dx) / 12.0, min(y - 0.745, 0.820 - y));
		float broken = step(0.9, msn_h(vec2(mod(floor(p.x * 12.0), 12.0), 0.0), 8.0));
		h = 0.24 + (0.62 - 0.30 * broken * msn_f(uv, 30.0, 2.0)) * smoothstep(0.0, 0.008, d);
		carved = smoothstep(0.0, 0.006, d);
	}
	h += 0.10 * (msn_f(uv, 16.0, 71.0) - 0.5) - max(msn_f(uv, 28.0, 33.0) - 0.62, 0.0) * 0.9;
	return vec4(clamp(h, 0.0, 1.0), msn_h(vec2(block, course), 15.0), joint, carved);
""", ("x", "y", "z", "w"))
    grain = noise(g, 71, 80, 4, 0.65)
    height = add(g, st, grain, 0.06)
    stone = g.colorize(st, [(0.0, "#A39680"), (0.3, "#B5A588"), (0.6, "#978E7E"), (1.0, "#AE9C80")],
                       src_port=1, interpolation=0)
    stone = mottle(g, stone, 72, 5, "#584A44", "#DCCAA4", 0.9)
    stone = mottle(g, stone, 73, 44, "#4A423E", "#D6CCB8", 0.65)
    raised = g.link(st, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 3, 0)
    stone = g.blend(flat(g, [(0.0, "#C3B08C"), (1.0, "#D6C6A0")]), stone, raised, amount=0.55)
    grime = g.remap(height, [(0.0, 1.0), (0.28, 1.0), (0.48, 0.0), (1.0, 0.0)])
    stone = g.blend(flat(g, [(0.3, "#4E4134"), (0.7, "#6E5E48")]), stone, grime, amount=0.8)
    moss = flat(g, [(0.3, "#525A26"), (0.7, "#8C8A3C")], 92, 70)
    albedo = patches(g, stone, moss, 74, 4, 0.59, 0.69, 0.8, within=grime)
    albedo = patches(g, albedo, flat(g, [(0.3, "#9C7C3C"), (0.7, "#B8964C")]), 75, 12, 0.66, 0.71, 0.75)
    rough = g.remap(grain, [(0.0, 0.7), (1.0, 0.92)])
    g.material(albedo, height, roughness=rough, normal_strength=1.0)


LANDS = ("stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold")

MATERIALS = {
    "drystone_wall": Material(
        drystone_wall, 2.4, 0.11, "masonry", ("stillmere", "hollow_plains", "narrows", "floe"),
        "Muro a secco di pietre piatte e irregolari, con licheni e muschio nelle fessure: confini, terrazze, basamenti.",
        cavity=0.65),
    "city_ashlar": Material(
        ashlar_city, 2.4, 0.05, "masonry", ("scrivenhold", "narrows", "eight_vales"),
        "Conci squadrati di pietra chiara con giunti sottili e spigoli scheggiati: mura, torri e palazzi di città.",
        cavity=0.6),
    "mortared_fieldstone": Material(
        fieldstone_mortar, 2.0, 0.08, "masonry", ("stillmere", "cedar_deep", "eight_vales", "scrivenhold"),
        "Pietre di campo tondeggianti annegate in malta sabbiosa: case rustiche, camini, muretti.",
        cavity=0.55),
    "old_brick": Material(
        old_brick, 1.6, 0.035, "masonry", ("scrivenhold", "hollow_plains", "eight_vales"),
        "Mattoni vecchi scheggiati, con qualche vuoto, efflorescenze e fuliggine: case, forni, magazzini.",
        cavity=0.55),
    "cracked_lime_plaster": Material(
        lime_plaster, 2.8, 0.06, "masonry", ("hollow_plains", "eight_vales", "scrivenhold", "narrows"),
        "Intonaco a calce crepato, caduto a chiazze su pietre e listelli di legno: pareti di case, anche interne.",
        cavity=0.5),
    "mossy_flagstones": Material(
        mossy_flagstones, 2.8, 0.06, "masonry", LANDS,
        "Grandi lastre consumate con muschio a cuscinetti nei giunti: piazze, cortili, santuari, pavimenti.",
        cavity=0.6),
    "carved_frieze": Material(
        carved_frieze, 1.2, 0.06, "masonry", ("scrivenhold", "eight_vales", "stillmere"),
        "Fascia scolpita con tralcio a girali, toro e dentelli: una ripetizione in altezza copre 1,2 m di muro.",
        cavity=0.65),
}
