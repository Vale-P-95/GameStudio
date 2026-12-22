// Small things on the ground around the viewer (LitterMeshes): pebbles, twigs, loose straw,
// fallen leaves. Vertex colour: R = kind (0, 1/3, 2/3, 1), G = random tone, B = height.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

uniform vec3 stone_color : source_color = vec3(0.66, 0.60, 0.55);
uniform vec3 wood_color : source_color = vec3(0.43, 0.32, 0.25);
uniform vec3 straw_color : source_color = vec3(0.86, 0.70, 0.42);
uniform vec3 leaf_color : source_color = vec3(0.68, 0.42, 0.22);
uniform vec2 fade_out = vec2(14.0, 20.0);

varying vec3 v_paint;

void vertex() {
	float kind = floor(COLOR.r * 3.0 + 0.5);
	v_paint = kind < 0.5 ? stone_color : kind < 1.5 ? wood_color : kind < 2.5 ? straw_color : leaf_color;
	v_paint *= (0.72 + 0.50 * COLOR.g) * (0.70 + 0.30 * COLOR.b);
	vec3 root = MODEL_MATRIX[3].xyz;
	float away = distance(root, CAMERA_POSITION_WORLD);
	float shown = 1.0 - smoothstep(fade_out.x, fade_out.y, away);
	VERTEX *= shown;
}

void fragment() {
	ALBEDO = ground_pigment(v_paint);
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
