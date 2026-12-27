// PROTOTYPE - NOT FOR PRODUCTION
// Light inside matter, v2. Same idea as v1: what matters is HOW MUCH matter the light crosses, for
// every direction, and the colour is what is left of it, channel by channel. Every formula here was
// measured against a Monte Carlo volume tracer (riferimento/): see README.md there for the errors.
//
// What changed from v1
// - The path field keeps a CHORD instead of a plane wave: same four numbers, depth on BOTH sides.
// - Inside a crown the scattered light builds up from the lit side, peaks about one leaf deep and
//   leaks away toward the far side. v1 forgot the leak and was up to ten times too bright there.
// - Sheets and thick bodies are one formula, the two-stream (Kubelka-Munk) layer, with one exp.
//   Burley's profile is about light coming back out of the lit side: used as a slab it loses thick
//   pale matter (snow, wax, ice) and colours the thinnest edges it should leave clear.
// - The wrap of the cosine is no longer a taste: it is mean free path over radius.
//
// Conventions: linear colour; `to_light` points from the surface to the light; every transmittance
// is a fraction of the light that falls on the far side. The engine multiplies DIFFUSE_LIGHT by
// ALBEDO after light(): divide by ALBEDO (see `per_albedo`) what already carries its colour.
//
// v1 names still compile. `path_depth` still reads the OLD field; new bakes use `path_chord`.

const float LP_PI = 3.14159265359;

// --- Path field ---------------------------------------------------------------------------------

// Optical depth toward the light (x) and away from it (y), from one field = (d.x, d.y, d.z, q).
// For a point in a uniform ball the two pieces of any chord differ by 2 d.w and multiply to q^2
// (intersecting chords), whatever the direction: so this is exact there, and never negative.
// Bake: d = least squares of (tau(w) - tau(-w)) / 2 = d.w, q = sqrt(mean of tau(w) * tau(-w)), then
// a few Gauss-Newton steps on exp(-tau) (path_encoding.py). On a closed surface q is about zero.
vec2 path_chord(vec4 field, vec3 to_light) {
	float s = dot(field.xyz, to_light);
	float h = sqrt(s * s + field.w * field.w);
	return vec2(h + s, h - s);
}

// Four unsigned bytes to a chord field. Square root steps: fine where light still gets through.
// Pack: xyz = round((sign(v) * sqrt(abs(v) / range) * 0.5 + 0.5) * 254) / 255, w = sqrt(q / range).
vec4 path_chord_unpack(vec4 packed, float range) {
	vec3 v = packed.xyz * (255.0 / 127.0) - 1.0;
	return vec4(v * abs(v), packed.w * packed.w) * range;
}

// v1 field, tau = c0 + c.w, for models already baked that way.
float path_depth(vec4 field, vec3 to_light) {
	return max(field.w + dot(field.xyz, to_light), 0.0);
}

vec4 path_unpack(vec4 packed, float range) {
	return vec4(packed.xyz * 2.0 - 1.0, packed.w) * range;
}

// --- Clouds of leaves, hairs, feathers ----------------------------------------------------------

// Light at a point inside a cloud of thin elements. `chord` = depth toward the light and away from
// it; `element_albedo` = reflectance + transmittance of ONE element, per channel.
// x: beam never touched, on a plane that faces it. yzw: scattered light, mean irradiance of the two
// sides of an element, in units of the sun. A leaf then shows (R + T) * yzw of it.
//
// Two-stream equation  s'' = k^2 s - source * exp(-in),  k = sqrt(1 - 0.9 s): 0.9 because a tree is
// a ball and not a layer, and a tenth of every bounce leaves through its sides. The first bracket is
// its solution from the lit side (1.5 = how far past the last leaves the light still reaches);
// the second is what is lost through the far side, where nothing sends light back.
vec4 path_glow(vec2 chord, vec3 element_albedo) {
	vec3 k = sqrt(vec3(1.0) - 0.9 * clamp(element_albedo, vec3(0.0), vec3(1.0)));
	vec2 e = exp(-chord * vec2(1.0, 0.57));
	vec3 deep = exp(-k * chord.x) * 2.5 / (vec3(1.0) + 1.5 * k);
	return vec4(e.x, max(deep - vec3(e.x), vec3(0.0)) * (0.344 - 0.258 * e.y));
}

// v1 signature: the far side is not known, so a crown of middling depth is assumed behind.
vec4 path_split(float tau, vec3 element_albedo) {
	return path_glow(vec2(tau, 2.0), element_albedo);
}

// How much the scattered light prefers one side of a leaf: add `net * (N.L > 0 ? 1 : -1)` to the
// yzw above for the side being shaded (N = its normal, so that both faces of a leaf differ and the
// crown keeps its relief). Positive: more light on the side that looks at the sun.
vec3 path_glow_net(vec2 chord, vec3 glow) {
	return glow * (0.25 - 0.46 * exp(-chord.x));
}

// --- Layers: one two-stream formula for sheets and bodies ---------------------------------------

// Layer whose endless pile would have colour `pile` and which has lost exp(-fall) on the way.
vec3 lp_layer(vec3 pile, vec3 fall) {
	vec3 e = exp(-fall);
	vec3 p2 = pile * pile;
	return (vec3(1.0) - p2) * e / (vec3(1.0) - p2 * e * e);
}

// Transmittance of a sheet, `paint` = colour of a THICK stack of it (v1 meaning, same result, one
// exp less). `sx` = scattering times thickness.
vec3 sheet_transmittance(vec3 paint, float sx) {
	vec3 r = clamp(paint, vec3(0.005), vec3(0.95));
	return lp_layer(r, 0.5 * (1.0 / r - r) * sx);
}

vec3 sheet_reflectance(vec3 paint, float sx) {
	vec3 r = clamp(paint, vec3(0.005), vec3(0.95));
	vec3 e = exp(-(1.0 / r - r) * sx); // already squared
	return r * (vec3(1.0) - e) / (vec3(1.0) - r * r * e);
}

// Transmittance of a sheet when `seen` is the colour of ONE sheet, which is what an albedo texture
// of a leaf or of cloth holds. From R = 1 / (a + b coth(b sx)), with x coth(x) taken as
// sqrt(x^2 + 2.2 / (2.2 + x^2)) (1% off at worst), the thick colour comes out without a loop.
vec3 sheet_transmittance_seen(vec3 seen, float sx) {
	vec3 r = clamp(seen, vec3(0.005), vec3(0.95));
	vec3 x = 0.5 * (1.0 / r - r) * sx;
	vec3 thin = 2.2 / ((x * x + vec3(2.2)) * sx * sx);
	vec3 a = max(0.5 * (1.0 / r + r - r * thin), vec3(1.0005));
	vec3 b = sqrt(a * a - vec3(1.0));
	return min(lp_layer(a - b, b * sx), vec3(1.0) - r);
}

// Sunlight that comes out of the far side of a thick body, direct part included: 1 at zero depth.
// `albedo` diffuse colour, `mfp` TRANSPORT mean free path (1 / reduced scattering + absorption) and
// `depth` along the light, `half_width` = half the size of the body across the light (very large
// for a wall, a drift, an ear), all in the same unit. Multiply by abs(N.L): it is what the lit face
// received. k is the decay of the diffusion mode for that colour: 3/4 (1 - A) for pale matter,
// 1 (plain Beer) for black. The last factor: sunlight dives one free path before it first turns.
vec3 body_transmittance(vec3 albedo, vec3 mfp, float depth, float half_width) {
	vec3 a = clamp(albedo, vec3(0.0), vec3(0.995));
	vec3 inv = 1.0 / max(mfp, vec3(1e-6));
	vec3 k = min((vec3(1.0) - a) * (vec3(1.25) - 0.5 * a), vec3(1.0));
	vec3 side = 1.24 / (inv * half_width);
	vec3 thick = a * max(vec3(1.0) - 0.465 * side, vec3(0.0));
	vec3 dive = (vec3(1.0) - exp(-depth * inv)) * (vec3(0.25) + 0.18 * k) * min(6.5 * a, vec3(1.0));
	return lp_layer(thick, sqrt(k * k + side * side) * depth * inv) * (vec3(1.0) + dive);
}

// v1 signature, for wide bodies.
vec3 slab_transmittance(vec3 albedo, vec3 mfp, float depth) {
	return body_transmittance(albedo, mfp, depth, 1e6);
}

// --- Surface side -------------------------------------------------------------------------------

// How far the light creeps round a ball of this colour: measured, wrap = 2 to 2.8 free paths over
// the radius of curvature. Above 1 the whole ball glows.
vec3 wrap_from_radius(vec3 albedo, vec3 mfp, float radius) {
	return (vec3(2.0) + 0.8 * albedo) * mfp / radius;
}

// Wrapped cosine that keeps its energy for ANY wrap (v1 lost light above 1).
vec3 wrapped_cosine(float facing, vec3 wrap) {
	vec3 one = vec3(1.0) + wrap;
	return max(vec3(facing) + wrap, vec3(0.0)) / mix(one * one, 4.0 * wrap, step(vec3(1.0), wrap));
}

// Light that already has its colour, to be added to DIFFUSE_LIGHT.
vec3 per_albedo(vec3 coloured, vec3 albedo) {
	return coloured / max(albedo, vec3(0.02));
}
