shader_type spatial;
// On trial: harbour_wet_coat.gdshader that leaves a point alone where it would add nothing, before
// the lights are worked out for it. Only harbour_trials uses it.
// A coat of water over finished stone and wood: laid over any material, it darkens what the waves
// have just wetted and lets the film on it shine. Nothing of the material underneath changes.
render_mode blend_premul_alpha, depth_draw_never, shadows_disabled, fog_disabled;

#include "res://assets/art/shaders/harbour_shore.gdshaderinc"

uniform float darkening : hint_range(0.0, 1.0) = 0.42;

varying vec3 world_at;
varying vec3 world_normal;

void vertex() {
	world_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 facing = abs(world_normal);
	vec2 skin = world_at.xz;
	if (facing.x > facing.y && facing.x > facing.z) {
		skin = world_at.zy;
	} else if (facing.z > facing.y) {
		skin = world_at.xy;
	}
	vec3 left = shore_at(world_at, skin, world_normal.y);
	// Under the sea the water darkens and shines by itself.
	float bare = smoothstep(-0.25, 0.0, world_at.y - sea_level);
	// Dry, or under the sea: nothing to darken and nothing to shine.
	if (bare * max(left.x, left.y) <= 0.0) {
		discard;
	}
	ALBEDO = vec3(0.0);
	ALPHA = left.x * darkening * bare;
	SPECULAR = 0.5 * left.y * bare;
	ROUGHNESS = mix(0.6, 0.2, left.y);
}
