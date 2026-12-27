// The tones inside a crown: sprays that lean to gold or to blue in patches as wide as a bough, and
// single leaves that part from their neighbours. Shared by the leaf shaders. No texture of its own.

const vec3 EYE = vec3(0.30, 0.59, 0.11);

group_uniforms tones;
// How far the patches of the crown part from the tint of the tree: 0 leaves it one colour.
uniform float patch_variation : hint_range(0.0, 1.0) = 0.8;
// Size of a patch, in waves per metre.
uniform float patch_waves = 1.0;
uniform vec3 patch_cool = vec3(0.50, 0.74, 1.02);
uniform vec3 patch_warm = vec3(1.42, 1.26, 0.66);
// The masses of the crown: the sides that look down go to a cool deep tone, the tops to a warm one.
uniform float mass_depth : hint_range(0.0, 1.0) = 0.8;
uniform vec3 mass_under = vec3(0.42, 0.58, 0.80);
uniform vec3 mass_top = vec3(1.26, 1.16, 0.90);
// A tint can only dim a pure green: the cool parts also borrow this hue, at the same brightness.
uniform vec3 air_hue = vec3(0.50, 0.98, 1.62);
uniform float air_amount : hint_range(0.0, 1.0) = 0.42;
// Contrast between a leaf, its veins and rim and the leaves around it.
uniform float leaf_relief : hint_range(0.0, 1.0) = 0.6;
// Linear brightness of the leaves of the picture: `TreeLibrary` gives each atlas its own.
uniform float leaf_mid : hint_range(0.01, 1.0) = 0.15;
uniform vec3 relief_cool = vec3(0.74, 0.88, 1.10);
uniform vec3 relief_warm = vec3(1.22, 1.08, 0.80);

// -1 in a cool patch, 1 in a warm one, at a point of the world: a tree, its lower levels and the far
// blocks that join many trees all read the same patches. Two waves that bend each other, per vertex.
float leaf_patch(vec3 world) {
	vec3 p = world * patch_waves;
	float wide = sin(p.x * 1.1 + 1.6 * sin(p.z * 0.8 + p.y * 0.5)) * sin(p.z * 1.2 + 1.3 * sin(p.y * 0.9));
	float fine = sin(p.x * 2.9 - p.y * 2.3 + 1.4 * sin(p.z * 2.1)) * sin(p.z * 2.7 + p.y * 1.7);
	return clamp(wide * 1.1 + fine * 0.6, -1.0, 1.0);
}

vec3 patch_tone(float at) {
	return mix(vec3(1.0), at < 0.0 ? patch_cool : patch_warm, abs(at) * patch_variation);
}

// `up` is the height of the normal in the world, `open_part` 0 inside the crown and 1 on its skin.
vec3 mass_tone(float up, float open_part) {
	float high = smoothstep(-0.25, 0.95, up) * mix(0.55, 1.0, open_part);
	return mix(vec3(1.0), mix(mass_under, mass_top, high), mass_depth);
}

// The blue of the open air on the cool patches and on what looks down.
vec3 cool_hue(vec3 paint, float at, float up) {
	float cool = 0.6 * max(-at, 0.0) * patch_variation + 0.6 * (1.0 - smoothstep(-0.5, 0.5, up)) * mass_depth;
	return mix(paint, dot(paint, EYE) * air_hue, air_amount * min(cool, 1.0));
}

// A leaf against the usual brightness of its picture (`leaf_mid`): over 1 on lit leaves, rims and
// veins, under 1 on the leaves behind. Far away the picture is all of that brightness, so it fades.
vec3 leaf_relief_tone(vec3 colour) {
	float part = clamp(dot(colour, EYE) / leaf_mid, 0.35, 2.0);
	vec3 hue = mix(relief_cool, relief_warm, smoothstep(0.45, 1.6, part));
	return mix(vec3(1.0), hue * pow(part, 0.35), leaf_relief);
}
