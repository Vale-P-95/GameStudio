// PROTOTYPE - NOT FOR PRODUCTION
// Soil of the test meadow in the colours of the Hollow Plains, three-tone light of the lands.
// `under_grass` = 1: the ground lies at the bottom of the same meadow (depth at height zero).
shader_type spatial;
#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://meadow.gdshaderinc"
global uniform vec4 sun_glint;
uniform vec3 soil : source_color = vec3(0.58, 0.40, 0.26);
uniform vec3 meadow_color : source_color = vec3(0.89, 0.667, 0.384);
uniform float under_grass = 0.0;
uniform vec3 shadow_tint : source_color = vec3(0.60, 0.56, 0.74);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 light_tint = vec3(1.36, 1.27, 1.10);
varying vec3 v_at;
varying float v_grass;
varying flat vec3 v_sun;
varying flat vec3 v_bounced;
varying flat vec3 v_sky;
void vertex() {
	v_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float facing = meadow_facing(sun_glint.xyz, vec3(0.0, 1.0, 0.0), 0.23);
	float climb = meadow_climb(sun_glint.xyz, vec2(0.0));
	// 0.7 square metres of blade: the soil we see lies in the gaps, not under the tufts.
	vec3 kept = vec3(0.72, 0.66, 0.54);
	v_sun = vec3(exp(-facing * 0.7 / climb));
	v_bounced = meadow_bounced(0.7, facing, climb, kept);
	v_sky = meadow_sky(0.7, kept);
}
void fragment() {
	vec4 patch = ground_patch(v_at.xz);
	float away = distance(v_at, CAMERA_POSITION_WORLD);
	vec3 paint = mix(soil, meadow_color, 0.75 * smoothstep(30.0, 120.0, away));
	ALBEDO = clamp(ground_pigment(mix(paint, bare_color, patch.a) * patch.rgb), 0.0, 1.0);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	v_grass = under_grass * (1.0 - 0.8 * patch.a) * (1.0 - smoothstep(60.0, 130.0, away));
	AO = mix(1.0, v_sky.g, v_grass);
}
void light() {
	float grass = v_grass;
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
	lit *= mix(1.0, v_sun.x, grass);
	vec3 tone = mix(shadow_tint * mix(vec3(1.0), v_sky, grass), mid_tint, smoothstep(0.10, 0.32, lit));
	tone = mix(tone, light_tint, smoothstep(0.48, 0.78, lit)) + v_bounced * grass * ATTENUATION;
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
}
