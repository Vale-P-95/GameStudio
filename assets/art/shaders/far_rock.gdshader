// The needles of rock in the sea of clouds: the slate of the valley laid from two sides, turf on
// the shelves. Vertex colours (make_far_needles.py): sky seen, turf, worn edges.
shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;

#include "res://assets/art/shaders/far_light.gdshaderinc"

uniform sampler2D rock_albedo : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D rock_relief : filter_linear_mipmap, repeat_enable;
uniform sampler2D turf_albedo : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 rock_tint = vec3(1.0);
uniform vec3 turf_tint = vec3(1.0);
// Metres of one repeat of the pictures.
uniform float rock_metres = 30.0;
uniform float turf_metres = 22.0;
uniform float relief = 1.1;

varying vec3 world;
varying vec3 facing;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// The needles are stretched: the normal goes through the inverse of the stretch.
	facing = transpose(inverse(mat3(MODEL_MATRIX))) * NORMAL;
}

// The leaves of the slate stand almost upright in the needles.
vec2 stand(vec2 at) {
	return mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * at / rock_metres;
}

void fragment() {
	if (far_in_cloud(world.y, FRAGCOORD.xy)) {
		discard;
	}
	vec3 n = facing / max(length(facing), 0.0001);
	vec2 share = pow(abs(n.xz) + 0.001, vec2(4.0));
	share /= share.x + share.y;
	vec2 at_x = stand(world.zy);
	vec2 at_z = stand(world.xy + vec2(11.0, 5.0));
	vec3 rock = texture(rock_albedo, at_x).rgb * share.x + texture(rock_albedo, at_z).rgb * share.y;
	vec2 tilt = (texture(rock_relief, at_x).xy - 0.5) * share.x;
	tilt += (texture(rock_relief, at_z).xy - 0.5) * share.y;
	float worn = COLOR.b;
	rock *= rock_tint * mix(0.66, 1.42, worn);
	float turf = smoothstep(0.30, 0.62, COLOR.g + tilt.y * 0.5);
	vec3 green = texture(turf_albedo, world.xz / turf_metres).rgb * turf_tint;
	vec3 along = normalize(vec3(n.z, 0.0, -n.x) + vec3(0.0001));
	vec3 bent = normalize(n + (along * tilt.x + vec3(0.0, tilt.y, 0.0)) * relief * (1.0 - turf));
	ALBEDO = far_light(
			mix(rock, green, turf), bent, COLOR.r, world, CAMERA_POSITION_WORLD, 0.0, 0.0);
}
