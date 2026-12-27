// Fortress and bridges far out in the sea of clouds, built with the pieces and the atlas of the
// village (late_vales_fortress.py). The windows burn in the evening.
shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;

#include "res://assets/art/shaders/far_light.gdshaderinc"

uniform sampler2D albedo_atlas : source_color, filter_linear_mipmap;
uniform sampler2D glow_atlas : source_color, hint_default_black, filter_linear_mipmap;
uniform vec3 tint = vec3(1.0);
uniform float glow = 1.6;
uniform float clear = 0.3;

varying vec3 world;
varying vec3 facing;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = transpose(inverse(mat3(MODEL_MATRIX))) * NORMAL;
}

void fragment() {
	if (far_in_cloud(world.y, FRAGCOORD.xy)) {
		discard;
	}
	vec3 n = facing / max(length(facing), 0.0001);
	vec3 colour = texture(albedo_atlas, UV).rgb * COLOR.rgb * tint;
	// What looks down sits under eaves and arches.
	float sky = mix(0.30, 1.0, smoothstep(-0.7, 0.35, n.y));
	ALBEDO = far_light(colour, n, sky, world, CAMERA_POSITION_WORLD, 0.0, clear)
			+ texture(glow_atlas, UV).rgb * glow * mix(1.0, 0.25, air_light);
}
