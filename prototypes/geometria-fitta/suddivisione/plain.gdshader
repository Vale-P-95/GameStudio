// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode cull_back;
#include "res://look.gdshaderinc"

void fragment() {
	ALBEDO = tint.rgb * texture(albedo_map, UV).rgb;
	ROUGHNESS = rough;
	if (flat_look) {
		ALBEDO = vec3(0.0);
		EMISSION = vec3(0.0, 1.0, 0.0);
		SPECULAR = 0.0;
	}
}
