// PROTOTYPE - NOT FOR PRODUCTION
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
// How much of the tint of the zones (meadow, heath, wheat) is kept.
uniform float zone_strength : hint_range(0.0, 1.0) = 1.0;
// Bare earth inside the sienna patches: the grass thins out and the ground takes this colour.
uniform vec3 bare_color : source_color = vec3(0.6, 0.4, 0.28);
uniform float bare_strength : hint_range(0.0, 1.0) = 0.0;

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

// The same noise read from a texture: one fetch instead of four hashes. Good for colour; a
// relief needs patch_noise, because the filter of the card moves in steps.
uniform sampler2D patch_noise_tex : filter_linear, repeat_enable;

float patch_wash(vec2 p) {
	vec2 f = fract(p);
	return textureLod(patch_noise_tex, (floor(p) + f * f * (3.0 - 2.0 * f) + 0.5) / 256.0, 0.0).r;
}

float patch_fine(vec2 at) {
	return patch_wash(at * 0.16 + 5.0) * 0.6 + patch_wash(at * 0.47) * 0.4;
}

// Place of a point between olive (low), gold and sienna (high); x, z in metres.
float patch_mark(vec2 at, float fine) {
	vec2 p = at / patch_metres;
	vec2 bend = vec2(patch_wash(p * 1.7 + 11.0), patch_wash(p * 1.7 + 47.0)) - 0.5;
	float broad = patch_wash(p + bend * 1.3) * 0.68 + patch_wash(p * 3.1 + bend * 2.0) * 0.32;
	return broad + (fine - 0.5) * 0.30;
}

// Multiplier of the colour (rgb) and share of bare earth (a) at a point of the ground.
vec4 ground_patch(vec2 at) {
	float fine = patch_fine(at);
	float mark = patch_mark(at, fine);
	vec3 tone = mix(patch_olive, patch_gold, smoothstep(0.34, 0.56, mark));
	tone = mix(tone, patch_sienna, smoothstep(0.62, 0.76, mark));
	tone *= 0.90 + 0.20 * fine;
	return vec4(mix(vec3(1.0), tone, patch_strength), smoothstep(0.60, 0.72, mark) * bare_strength);
}

vec3 ground_pigment(vec3 paint) {
	return mix(vec3(dot(paint, vec3(0.30, 0.55, 0.15))), paint, patch_saturation);
}

vec3 zone_tint(vec3 tint) {
	return mix(vec3(dot(tint, vec3(0.30, 0.55, 0.15))), tint, zone_strength);
}
