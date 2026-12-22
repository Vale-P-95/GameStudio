// The flat-topped hills on the horizon (MesaRange): coloured beds, upright gullies and fans of
// debris, drawn wide enough to read from two kilometres.
// Vertex colour: R = share of the height, G = gully (0 buttress, 1 deep), B = random per side.
shader_type spatial;

#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

uniform vec3 light_color : source_color = vec3(0.80, 0.62, 0.48);
uniform vec3 mid_color : source_color = vec3(0.64, 0.46, 0.40);
uniform vec3 dark_color : source_color = vec3(0.42, 0.31, 0.37);
uniform vec3 top_color : source_color = vec3(0.66, 0.60, 0.34);
uniform vec3 fan_color : source_color = vec3(0.66, 0.52, 0.36);

varying vec3 v_world;
varying vec3 v_up;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_up = NORMAL;
}

void fragment() {
	float side = v_world.x * 0.7 + v_world.z * 0.7;
	float bed = v_world.y / 9.0 + patch_wash(v_world.xz * 0.004) * 2.0;
	float layer = floor(bed);
	float ease = smoothstep(0.0, 0.25, fract(bed));
	float tone = mix(patch_hash(vec2(layer - 1.0, 3.0)), patch_hash(vec2(layer, 3.0)), ease);
	vec3 rock = mix(mid_color, light_color, smoothstep(0.2, 0.8, tone));
	rock = mix(rock, dark_color, smoothstep(0.75, 0.95, tone) * 0.6);
	float flute = patch_wash(vec2(side * 0.055, v_world.y * 0.008));
	rock *= 0.78 + 0.44 * flute;
	rock = mix(rock, dark_color, COLOR.g * 0.65);
	float runnel = patch_wash(vec2(side * 0.045 + 5.0, v_world.y * 0.02));
	vec3 fan = mix(fan_color, dark_color, smoothstep(0.55, 0.85, runnel) * 0.5);
	fan = mix(fan, top_color, smoothstep(0.5, 0.75, patch_wash(v_world.xz * 0.03)) * 0.5);
	vec3 paint = mix(rock, fan, smoothstep(0.50, 0.72, v_up.y));
	paint = mix(paint, top_color, smoothstep(0.90, 0.98, v_up.y));
	ALBEDO = ground_pigment(paint);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
