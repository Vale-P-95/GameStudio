// PROTOTYPE - NOT FOR PRODUCTION
// Light inside snow and ice, from two measured things only: what pure ice absorbs and how much
// the grains or the bubbles scatter. Everything else (colour of the surface, colour of what comes
// through, colour of a hole) follows.

// Absorption of pure ice in the red, green and blue (1/m; Warren, Picard).
const vec3 ICE_ABSORBS = vec3(0.135, 0.0636, 0.0204);

// What an endless depth of matter sends back. Snow: `grain` radius in metres.
vec3 snow_albedo_of(float grain) {
	return exp(-6.4 * sqrt(ICE_ABSORBS * grain));
}

// Ice with bubbles: `scatter` = reduced scattering (1/m).
vec3 ice_albedo_of(vec3 absorbs, float scatter) {
	vec3 q = sqrt(absorbs / (absorbs + scatter));
	return (1.0 - q) / (1.0 + q);
}

// Fall of light with depth (1/m) from the colour of the endless body and from `turn_back`, the
// Kubelka-Munk scattering (1/m): 0.866 times the reduced scattering for ice, density over
// 6.4 grains for snow. For ice this is exactly sqrt(3 g (g + s)).
vec3 fall_of(vec3 endless, float turn_back) {
	return 0.5 * (1.0 / endless - endless) * turn_back;
}

// Share of the light that crosses `depth` metres of a slab, out of what falls on it. Kubelka-Munk
// rewritten with one exponential, so a deep body gives zero and not infinity over infinity.
vec3 slab_through(vec3 endless, vec3 fall, float depth) {
	vec3 e = exp(-fall * depth);
	vec3 r2 = endless * endless;
	return (1.0 - r2) * e / max(1.0 - r2 * e * e, vec3(1e-5));
}

// The rest of that light which comes back from the same side.
vec3 slab_back(vec3 endless, vec3 fall, float depth) {
	vec3 e = exp(-fall * depth);
	vec3 e2 = e * e;
	return endless * (1.0 - e2) / max(1.0 - endless * endless * e2, vec3(1e-5));
}

// Light on the walls of a hollow that sees a share `open` of the sky, bounces included, next to
// the light on open ground. Each bounce takes the colour of the snow once more: deep is blue.
vec3 hollow(vec3 albedo, float open) {
	return vec3(open) / (1.0 - albedo * (1.0 - open));
}

// Only the bounced part, for a sun that touches the mouth but not this wall.
vec3 hollow_bounce(vec3 albedo, float open) {
	return hollow(albedo, open) * albedo * (1.0 - open);
}

// Share of the sky seen from the bottom of a pit of depth `deep` and radius `wide`.
float pit_open(float deep, float wide) {
	float s = max(deep, 0.0) / wide;
	return 1.0 / (1.0 + s * s);
}

// Snow under a low sun sends more light onwards than back (Kokhanovsky and Zege). Their formula
// over its own albedo, fitted by one lobe with the energy of plain snow: the mean over all the
// directions is 1. `onward` = cosine between the way of the light and the way to the eye.
float snow_onward(float onward, float sun_height) {
	float lobe = 0.5 + 0.5 * onward;
	lobe *= lobe * lobe;
	lobe *= lobe;
	lobe *= lobe;
	float low = 1.0 - sun_height;
	return (1.0 + 3.4 * lobe) / (1.0 + 0.15 * low * low * low);
}

// --- Glints -------------------------------------------------------------------------------------

vec3 glint_hash(vec3 cell) {
	vec3 p = fract(cell * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yxx) * p.zyx);
}

// One flat crystal in a few cells of a grid nailed to the world. It lights when its own mirror
// halves the angle between sun and eye, so it stays where it is and dims slowly as one walks.
// Never thinner than a pixel, and what a pixel widens it also dims: no flicker, same energy.
float glint(vec3 at, vec3 half_way, float pixel, float cell_size) {
	vec3 p = at / cell_size;
	vec3 cell = floor(p);
	vec3 dice = glint_hash(cell);
	vec3 where = cell + 0.3 + 0.4 * dice;
	vec3 lean = glint_hash(cell + 71.0) * 2.0 - 1.0;
	float mirror = dot(normalize(lean), half_way);
	float lit = smoothstep(0.955, 0.995, mirror);
	float size = 0.0016 / cell_size;
	float wide = max(size, pixel / cell_size * 0.75);
	float spot = 1.0 - smoothstep(0.5 * wide, wide, length(p - where));
	return lit * spot * (size * size) / (wide * wide);
}
