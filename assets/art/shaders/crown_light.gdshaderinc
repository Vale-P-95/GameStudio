// Light inside a crown of leaves (LightInMatter). What matters is how much crown the light crosses
// to reach a leaf, in optical depth: the share exp(-depth) arrives, the rest met other leaves.
//
// The path field (tools/art/crown_light/bake_crowns.py, CrownField) keeps four numbers per cell,
// (d, q), and gives the depth in ANY direction w as the chord of a ball:
//     tau(w) = s + sqrt(s^2 + q^2),  s = d.w
// Everything here runs per vertex: a card of leaves is smaller than what the field can tell apart,
// and a pixel of a crown is drawn many times over.
//
// Python checks the same formulas against rays through the real cards; test_crown_field.gd keeps
// the constants of the two sides equal.

// Optical depth stored as a full byte (RANGE of the bake).
const float CROWN_RANGE = 8.0;
const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
// Four wide pieces of sky: straight up, the side of the sun, the side away from it, the ground.
// Softer direction and smaller core than a ray: the mean over a wide piece always finds the gaps.
const vec4 CROWN_SKY_K = vec4(0.53, 0.84, 0.84, 0.38);
const vec4 CROWN_SKY_M = vec4(0.95, 0.98, 0.98, 0.72);
// Sines of the height of the two side pieces (10 degrees) and share of each piece in the ambient.
const float CROWN_SKY_LOW = 0.174;
const vec4 CROWN_SKY_SHARE = vec4(0.30, 0.20, 0.20, 0.30);
// Light of the sky through the two or three painted leaves behind this one on the same card,
// thinner than a cell of the field: exp(-0.8).
const float CROWN_SAME_CARD = 0.45;

// Four bytes to a chord field. The square root steps are fine where the light still gets through.
vec4 crown_unpack(vec4 packed) {
	vec3 v = packed.xyz * (255.0 / 127.0) - 1.0;
	return vec4(v * abs(v), packed.w * packed.w) * CROWN_RANGE;
}

// Optical depth toward the light (x) and away from it (y).
vec2 crown_chord(vec4 field, vec3 to_light) {
	float s = dot(field.xyz, to_light);
	float h = sqrt(s * s + field.w * field.w);
	return vec2(h + s, h - s);
}

// Sun already scattered by the leaves around, mean of the two sides of a leaf, in units of the
// sun: the two-stream solution of a cloud of leaves of reflectance plus transmittance `leaf`. It
// builds up from the lit side and leaks away on the far one; 0.9 because a tree is a ball.
vec3 crown_glow(vec2 chord, vec3 leaf) {
	vec3 k = sqrt(vec3(1.0) - 0.9 * clamp(leaf, vec3(0.0), vec3(1.0)));
	vec3 deep = exp(-k * chord.x) * 2.5 / (vec3(1.0) + 1.5 * k);
	return max(deep - vec3(exp(-chord.x)), vec3(0.0)) * (0.344 - 0.258 * exp(-0.57 * chord.y));
}

// Share of each piece of sky that shows on a leaf. `up`, `low_sun`: unit directions in the space
// of the field, the second one level. `strongest` = brightest channel of the leaf (R + T): a leaf
// that stops the sky hands part of it on. The side of the leaf away from the eye counts too, by
// the light it lets through (`passing` = transmittance over reflectance).
vec4 crown_sky(vec4 field, vec3 normal, vec3 up, vec3 low_sun, float strongest, float passing) {
	float climb = dot(field.xyz, up);
	float level = dot(field.xyz, low_sun) * 0.985;
	vec4 s = vec4(climb, vec2(level, -level) + CROWN_SKY_LOW * climb, -climb) * CROWN_SKY_K;
	vec4 core = field.w * CROWN_SKY_M;
	vec4 seen = exp(-(s + sqrt(s * s + core * core)) * sqrt(1.0 - 0.9 * strongest));
	float n_up = dot(normal, up);
	float n_sun = dot(normal, low_sun);
	vec4 front = 0.5 + 0.5 * vec4(n_up, n_sun, -n_sun, -n_up);
	return seen * mix(vec4(CROWN_SAME_CARD * passing), vec4(1.0), front) * CROWN_SKY_SHARE;
}

// Whether the sun reaches a leaf, before the clamp to 0..1. A share of 30% is not a sun at 30% on
// every leaf: it is the whole sun on 30% of them. Which ones? Clumps are round, so the sun takes
// the cap of each clump that looks at it. On a ball (1 - N.L) / 2 is spread evenly from 0 to 1
// (Archimedes): lighting the leaves where it is under the share lights exactly that share of the
// clump, with no noise to place it. The edge is as soft as it can be without changing the mean;
// the numbers stop short of 0 and 1, so that no leaf keeps half a sun in the open or in the dark.
float crown_beam(float share, float facing) {
	float soft = clamp(2.0 * min(share, 1.0 - share), 0.02, 0.6);
	return clamp((share - (0.5 - 0.49 * facing)) / soft + 0.5, -1.0, 2.0);
}

// Metres from `at` to the edge of the box of the crown, along a unit direction.
float crown_way_out(vec3 at, vec3 way, vec3 low, vec3 size) {
	vec3 safe = mix(vec3(-1.0), vec3(1.0), step(vec3(0.0), way)) * max(abs(way), vec3(1e-4));
	vec3 far_side = (low + size * step(vec3(0.0), way) - at) / safe;
	return max(min(far_side.x, min(far_side.y, far_side.z)), 0.0);
}
