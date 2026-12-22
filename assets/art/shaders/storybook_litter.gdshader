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
varying vec3 v_local;
varying float v_stone;

float hash3(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(mix(hash3(i), hash3(i + vec3(1, 0, 0)), f.x), mix(hash3(i + vec3(0, 1, 0)), hash3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash3(i + vec3(0, 0, 1)), hash3(i + vec3(1, 0, 1)), f.x), mix(hash3(i + vec3(0, 1, 1)), hash3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	float kind = floor(COLOR.r * 3.0 + 0.5);
	v_paint = kind < 0.5 ? stone_color : kind < 1.5 ? wood_color : kind < 2.5 ? straw_color : leaf_color;
	v_paint *= (0.72 + 0.50 * COLOR.g) * (0.70 + 0.30 * COLOR.b);
	v_stone = kind < 0.5 ? 1.0 : 0.0;
	v_local = VERTEX * 60.0;
	vec3 root = MODEL_MATRIX[3].xyz;
	float away = distance(root, CAMERA_POSITION_WORLD);
	float shown = 1.0 - smoothstep(fade_out.x, fade_out.y, away);
	VERTEX *= shown;
}

void fragment() {
	vec3 paint = v_paint;
	if (v_stone > 0.5) {
		// Washes, a slanted vein, speckles and earth at the foot, or a pebble reads as paper.
		float wash = noise3(v_local * 0.9);
		float grain = noise3(v_local * 6.0);
		float vein = noise3(vec3(v_local.x + v_local.y * 5.0, v_local.z * 0.6, 3.0));
		paint *= 0.62 + 0.44 * wash + 0.20 * (grain - 0.5);
		paint *= 1.0 - 0.30 * smoothstep(0.62, 0.74, vein);
		paint *= mix(0.45, 1.0, smoothstep(0.0, 1.6, v_local.y));
	}
	ALBEDO = ground_pigment(paint);
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
