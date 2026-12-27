shader_type spatial;
// Surfaces of a greybox: a flat colour with a line every metre and a stronger one every five, so
// that sizes can be read by eye. The grid is in the world and does not turn with the pieces.

#include "res://assets/art/shaders/harbour_waves.gdshaderinc"

uniform vec3 tint : source_color = vec3(0.6);
uniform float grid_strength : hint_range(0.0, 1.0) = 0.16;

varying vec3 world_at;
varying vec3 world_normal;

void vertex() {
	world_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

// 1 on the lines every `step_m` metres, softened to the size of a pixel, 0 where they would crowd.
float grid(vec2 at, float step_m, float width) {
	vec2 cell = at / step_m;
	vec2 pixel = max(fwidth(cell), vec2(0.0001));
	vec2 gap = abs(fract(cell - 0.5) - 0.5);
	vec2 line = 1.0 - smoothstep(vec2(width / step_m), vec2(width / step_m) + pixel * 1.5, gap);
	line *= 1.0 - smoothstep(vec2(0.2), vec2(0.5), pixel);
	return max(line.x, line.y);
}

// 1 under the last wave that came by, less and less until the next: the sand dries behind it.
float wetness(vec3 at) {
	if (at.y > sea_level + 1.2) {
		return 0.0;
	}
	vec4 here = sea_at(at.xz);
	float turns = turns_at(at.xz, here);
	float reach = sea_level + here.g * swell * group_at(at.xz, turns);
	float soaked = 1.0 - smoothstep(reach - 0.02, reach + 0.03, at.y);
	float damp = (1.0 - smoothstep(reach + 0.02, reach + 0.22, at.y)) * 0.45;
	return max(soaked * mix(1.0, 0.72, fract(turns)), damp);
}

void fragment() {
	vec3 facing = abs(world_normal);
	vec2 at = world_at.xz;
	if (facing.x > facing.y && facing.x > facing.z) {
		at = world_at.zy;
	} else if (facing.z > facing.y) {
		at = world_at.xy;
	}
	float lines = max(grid(at, 1.0, 0.008) * 0.55, grid(at, 5.0, 0.02));
	float wet = wetness(world_at);
	// Under the sea there is no film to shine: the water over it has its own mirror.
	float film = wet * wet * smoothstep(0.5, 0.95, world_normal.y) * smoothstep(-0.25, 0.0, world_at.y - sea_level);
	// Water in the pores swallows light, and its film shines until it sinks in.
	ALBEDO = tint * (1.0 - lines * grid_strength * 2.0) * mix(1.0, 0.52, wet);
	ROUGHNESS = mix(0.9, 0.22, film);
}
