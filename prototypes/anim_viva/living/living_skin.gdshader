// Stand-in for the creature's StandardMaterial3D, with pose memory.
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "living_motion.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D orm_map : hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec4 albedo_tint : source_color = vec4(1.0);
uniform float roughness_value = 1.0;
uniform bool has_normal = false;

// Paints what the vertex map says: red = soft, green = muscle.
uniform bool show_map = false;

varying vec2 map_value;

void vertex() {
	map_value = texelFetch(vertex_map, ivec2(VERTEX_ID % 1024, VERTEX_ID / 1024), 0).rg;
	living_deform(VERTEX, NORMAL, BONE_INDICES, BONE_WEIGHTS, VERTEX_ID);
}

void fragment() {
	vec3 base = texture(albedo_map, UV).rgb * albedo_tint.rgb;
	ALBEDO = base;
	if (show_map) {
		ALBEDO = vec3(0.12) + vec3(map_value.r, map_value.g, 0.0);
	}
	ROUGHNESS = texture(orm_map, UV).g * roughness_value;
	if (has_normal) {
		NORMAL_MAP = texture(normal_map, UV).rgb;
	}
}
