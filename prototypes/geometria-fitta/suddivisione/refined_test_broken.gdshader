// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode skip_vertex_transform, cull_back;
#define BREAK_SEAMS
#include "res://look.gdshaderinc"
#include "res://height_test.gdshaderinc"
#include "res://refine_vertex.gdshaderinc"

void vertex() {
	int object;
	vec3 at;
	vec3 up;
	vec3 side;
	vec3 other;
	vec2 uv;
	refine(VERTEX, MODEL_MATRIX, VIEW_MATRIX, at, up, side, other, uv, object);
	VERTEX = at;
	NORMAL = up;
	UV = uv;
}

void fragment() {
	ALBEDO = tint.rgb * texture(albedo_map, UV).rgb;
	ROUGHNESS = rough;
	if (flat_look) {
		ALBEDO = vec3(0.0);
		EMISSION = vec3(0.0, 1.0, 0.0);
		SPECULAR = 0.0;
	}
}
