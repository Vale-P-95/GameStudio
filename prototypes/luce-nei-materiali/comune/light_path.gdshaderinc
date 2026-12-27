// PROTOTYPE - NOT FOR PRODUCTION
// Light inside matter. One model for leaves, cloth, ice, snow, wax, skin and fur: what matters is
// HOW MUCH matter the light crosses on its way in, for every direction, and the colour is what is
// left of it, channel by channel. No hand-picked glow colours, no view-dependent halo.
//
// 1. Path field. Each vertex keeps the optical depth between itself and the open air as a function
//    of direction, tau(w) = c0 + c.w (spherical harmonics of order 1, four numbers). Baked once per
//    model, it follows any light at run time and costs one dot product.
// 2. Colour. Kubelka-Munk for thin sheets (transmittance is computed from the paint itself),
//    Burley's slab for thick bodies, Beer-Lambert for clear ones.
//
// Conventions: linear colour; `to_light` points from the surface to the light; every transmittance
// here is a fraction of the light that falls on the far side. The engine multiplies DIFFUSE_LIGHT
// by ALBEDO after light(): divide by ALBEDO (see `per_albedo`) what already carries its colour.

const float LP_PI = 3.14159265359;

// --- Path field ---------------------------------------------------------------------------------

// `field` = (c.x, c.y, c.z, c0) in the space of `to_light`. Never negative.
float path_depth(vec4 field, vec3 to_light) {
	return max(field.w + dot(field.xyz, to_light), 0.0);
}

// Four unsigned bytes to optical depth: xyz in -1..1 as 0..1, w in 0..1, all times `range`.
vec4 path_unpack(vec4 packed, float range) {
	return vec4(packed.xyz * 2.0 - 1.0, packed.w) * range;
}

// Light that reaches a point inside a cloud of leaves or hairs, split in two. The beam that was
// never touched falls as exp(-tau); light scattered on the way survives longer, exp(-tau*sqrt(1-s))
// with s = reflectance + transmittance of one element, per channel (Goudriaan). The difference is
// what the depth of a crown glows with. x: beam, yzw: scattered.
vec4 path_split(float tau, vec3 element_albedo) {
	float beam = exp(-tau);
	vec3 all = exp(-tau * sqrt(max(vec3(1.0) - element_albedo, vec3(0.0))));
	return vec4(beam, max(all - vec3(beam), vec3(0.0)));
}

// --- Thin sheets: Kubelka-Munk ------------------------------------------------------------------

// Transmittance of a sheet painted with the diffuse colour `paint` (taken as the reflectance of a
// thick stack) and optical thickness `sx` (scattering times thickness: about 0.5 for a green leaf,
// 1 for a yellow one, 0.6 for linen, 2 or more for wool).
vec3 sheet_transmittance(vec3 paint, float sx) {
	vec3 r = clamp(paint, vec3(0.005), vec3(0.95));
	vec3 a = 0.5 * (r + 1.0 / r); // = 1 + K/S
	vec3 b = sqrt(max(a * a - 1.0, vec3(1e-6)));
	vec3 e = exp(b * sx);
	vec3 s = 0.5 * (e - 1.0 / e);
	vec3 c = 0.5 * (e + 1.0 / e);
	return b / (a * s + b * c);
}

vec3 sheet_reflectance(vec3 paint, float sx) {
	vec3 r = clamp(paint, vec3(0.005), vec3(0.95));
	vec3 a = 0.5 * (r + 1.0 / r);
	vec3 b = sqrt(max(a * a - 1.0, vec3(1e-6)));
	vec3 e = exp(b * sx);
	vec3 s = 0.5 * (e - 1.0 / e);
	vec3 c = 0.5 * (e + 1.0 / e);
	return s / (a * s + b * c);
}

// --- Thick bodies: Burley's normalised diffusion through a slab ---------------------------------

// `albedo` diffuse colour, `mfp` mean free path per channel and `depth` in the same unit.
vec3 slab_transmittance(vec3 albedo, vec3 mfp, float depth) {
	vec3 off = abs(albedo - vec3(0.8));
	vec3 shape = vec3(1.85) - albedo + 7.0 * off * off * off;
	vec3 fall = exp(-depth * shape / (3.0 * max(mfp, vec3(1e-6))));
	return 0.25 * albedo * (fall * fall * fall + 3.0 * fall);
}

// --- Surface side -------------------------------------------------------------------------------

// Wrapped cosine that keeps its energy, per channel: red travels further, so its edge is later.
vec3 wrapped_cosine(float facing, vec3 wrap) {
	return max((vec3(facing) + wrap) / ((vec3(1.0) + wrap) * (vec3(1.0) + wrap)), vec3(0.0));
}

// Light that already has its colour, to be added to DIFFUSE_LIGHT.
vec3 per_albedo(vec3 coloured, vec3 albedo) {
	return coloured / max(albedo, vec3(0.02));
}
