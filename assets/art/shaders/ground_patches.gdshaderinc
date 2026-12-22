// Broad patches of colour of a land, in world space: dry gold, olive and sienna washes 30-120 m
// wide with a finer one inside. The ground and the grass read the same patches, so a meadow far
// away keeps the colour it has underfoot. Values come from the `patches` block of the land's
// dressing file (GroundPatches).
uniform vec3 patch_gold : source_color = vec3(1.0);
uniform vec3 patch_olive : source_color = vec3(1.0);
uniform vec3 patch_sienna : source_color = vec3(1.0);
uniform float patch_metres = 70.0;
uniform float patch_strength : hint_range(0.0, 1.0) = 0.0;
// Below 1 the colours lean to grey, like pigment on paper.
uniform float patch_saturation : hint_range(0.0, 1.5) = 1.0;

float patch_hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float patch_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(patch_hash(i), patch_hash(i + vec2(1.0, 0.0)), f.x),
		mix(patch_hash(i + vec2(0.0, 1.0)), patch_hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Multiplier of the colour at a point of the ground (x, z in metres).
vec3 ground_patch(vec2 at) {
	vec2 p = at / patch_metres;
	vec2 bend = vec2(patch_noise(p * 1.7 + 11.0), patch_noise(p * 1.7 + 47.0)) - 0.5;
	float broad = patch_noise(p + bend * 1.3) * 0.68 + patch_noise(p * 3.1 + bend * 2.0) * 0.32;
	float fine = patch_noise(at * 0.16 + 5.0) * 0.6 + patch_noise(at * 0.47) * 0.4;
	float mark = broad + (fine - 0.5) * 0.30;
	vec3 tone = mix(patch_olive, patch_gold, smoothstep(0.34, 0.56, mark));
	tone = mix(tone, patch_sienna, smoothstep(0.62, 0.76, mark));
	tone *= 0.90 + 0.20 * fine;
	return mix(vec3(1.0), tone, patch_strength);
}

vec3 ground_pigment(vec3 paint) {
	return mix(vec3(dot(paint, vec3(0.30, 0.55, 0.15))), paint, patch_saturation);
}
