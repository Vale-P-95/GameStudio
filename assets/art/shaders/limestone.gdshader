// Pale ashlar of Scrivenhold: the shared stone of the city laid with the UVs of the facade, shaded by
// the vertex colour, with the grime of the street at its foot.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/ground_foot.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(1.0);
uniform float normal_scale = 1.0;

varying vec3 at;
varying float over;
varying vec3 facing;
varying flat float origin;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	origin = MODEL_MATRIX[3].y;
	over = foot_over(at, origin);
}

void fragment() {
	vec2 foot = foot_touch(at, origin, over, facing, 1.0, length(VERTEX));
	ALBEDO = texture(albedo_map, UV).rgb * COLOR.rgb * tint;
	ALBEDO = mix(ALBEDO, foot_heaped, foot.x) * mix(vec3(1.0), foot_line, foot.y);
	NORMAL_MAP = texture(normal_map, UV).rgb;
	NORMAL_MAP_DEPTH = normal_scale;
	ROUGHNESS = 0.95;
}
