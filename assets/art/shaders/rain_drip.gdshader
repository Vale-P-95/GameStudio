// Drops that fall from eaves and balconies, one after the other. Each instance is a thin quad;
// INSTANCE_CUSTOM: height of the fall (m), phase (0-1), seconds between two drops.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, world_vertex_coords;

uniform vec3 drop_colour : source_color = vec3(0.62, 0.70, 0.95);
uniform float opacity : hint_range(0.0, 1.0) = 0.55;
const float GRAVITY = 9.8;

void vertex() {
	vec3 eave = MODEL_MATRIX[3].xyz;
	float t = fract(TIME / INSTANCE_CUSTOM.z + INSTANCE_CUSTOM.y) * INSTANCE_CUSTOM.z;
	float fallen = 0.5 * GRAVITY * t * t;
	vec2 away = normalize(CAMERA_POSITION_WORLD.xz - eave.xz + 0.001);
	float stretch = 0.04 + 0.009 * GRAVITY * t;
	float seen = step(fallen, INSTANCE_CUSTOM.x);
	vec2 side = vec2(-away.y, away.x) * (UV.x - 0.5) * 0.014 * seen;
	VERTEX = vec3(eave.x + side.x, eave.y - fallen + (0.5 - UV.y) * stretch * seen, eave.z + side.y);
}

void fragment() {
	ALBEDO = drop_colour;
	ALPHA = opacity * smoothstep(0.5, 0.1, abs(UV.x - 0.5)) * smoothstep(0.0, 0.7, UV.y);
}
