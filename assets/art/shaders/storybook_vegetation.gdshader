// Plants of the dressing swayed by the shared wind. It keeps the look of the source glb
// material (texture, colour, instance tint, roughness): only the vertex moves. Weight grows
// with the local height, so the root stays put.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

uniform vec4 albedo_color : source_color = vec4(1.0);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float roughness : hint_range(0.0, 1.0) = 1.0;
uniform bool use_alpha_scissor = false;
uniform float alpha_threshold : hint_range(0.0, 1.0) = 0.5;
// Height of the mesh in local units, and sway of the tip in metres at strength 1.
uniform float mesh_height = 1.0;
uniform float sway_amplitude = 0.1;

void vertex() {
	float weight = pow(clamp(VERTEX.y / max(mesh_height, 0.001), 0.0, 1.0), 1.6);
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 offset = wind_offset(MODEL_MATRIX[3].xyz, world, weight, sway_amplitude, TIME);
	VERTEX += inverse(mat3(MODEL_MATRIX)) * offset;
}

void fragment() {
	vec4 tex = texture(albedo_tex, UV);
	ALBEDO = tex.rgb * albedo_color.rgb * COLOR.rgb;
	ROUGHNESS = roughness;
	SPECULAR = 0.2;
	if (use_alpha_scissor) {
		ALPHA = tex.a * albedo_color.a;
		ALPHA_SCISSOR_THRESHOLD = alpha_threshold;
	}
}
