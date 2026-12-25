// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
// The skin beneath: the same elements drawn flat in its map. Its tangents are the direction of the
// elements (AnchorSeeder.host_mesh), so they bend with the bones.

#include "res://shaders/shared.gdshaderinc"

uniform sampler2D relief : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool plain = false;

void fragment() {
	vec4 map = texture(relief, UV);
	vec3 n = map.rgb * 2.0 - 1.0;
	float size = clamp(length(n), 0.05, 1.0);
	if (plain) {
		n = vec3(0.0, 1.0, 0.0);
		size = 1.0;
		map.a = 1.0;
	}
	vec3 along = normalize(TANGENT);
	vec3 across = normalize(cross(NORMAL, along));
	NORMAL = normalize(across * n.x + NORMAL * n.y + along * n.z);
	ALBEDO = texture(host_colour, UV).rgb * mix(1.0, map.a, cavity);
	AO = map.a;
	ROUGHNESS = widen(base_roughness, size);
	SPECULAR = 0.4;
}
