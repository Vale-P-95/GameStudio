// The plain material of the plants of the building kit (feather grass, tufts, small leaves), the
// same look as in the GLB, with levels of detail that change over blade by blade.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/gradual.gdshaderinc"

uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float normal_depth = 0.0;
uniform bool vertex_paint = false;
uniform float roughness = 1.0;
uniform float metallic = 0.0;
uniform float specular = 0.5;

void vertex() {
	vec3 eye = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
	VERTEX = gradual(VERTEX, CUSTOM2, CUSTOM3.xy, MODEL_MATRIX, eye, PROJECTION_MATRIX[1][1],
			IN_SHADOW_PASS ? 0.0 : VIEWPORT_SIZE.y);
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, eye);
	if (!vertex_paint) {
		COLOR = vec4(1.0);
	}
}

void fragment() {
	ALBEDO = albedo.rgb * texture(albedo_tex, UV).rgb * COLOR.rgb;
	ROUGHNESS = roughness;
	METALLIC = metallic;
	SPECULAR = specular;
	if (normal_depth > 0.0) {
		NORMAL_MAP = texture(normal_tex, UV).rgb;
		NORMAL_MAP_DEPTH = normal_depth;
	}
}
