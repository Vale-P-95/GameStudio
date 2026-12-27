// Logs, embers and ash under a living fire (src/vfx/hearth_fire.gd, models of
// tools/blender/fire_beds). The heat sits in the cracks and wanders: where it has just passed the
// wood is black, where it comes back it glows. With `level` 0 the same model is a dead hearth.
shader_type spatial;

uniform sampler2D albedo_atlas : source_color, filter_linear_mipmap_anisotropic;
// RG the relief, B the roughness.
uniform sampler2D normal_atlas : filter_linear_mipmap_anisotropic;
uniform sampler3D fire_noise : filter_linear, repeat_enable, hint_default_white;
uniform vec3 deep_heat : source_color = vec3(0.72, 0.07, 0.01);
uniform vec3 full_heat : source_color = vec3(1.0, 0.44, 0.07);
uniform float energy : hint_range(0.0, 12.0) = 3.4;
uniform float relief : hint_range(0.0, 2.0) = 1.0;
// How much of its own colour the bed keeps under the flames.
uniform float under_fire : hint_range(0.0, 1.0) = 0.55;
// Strength of the fire, written every frame by the script; 0 is out.
instance uniform float level = 1.0;

varying vec3 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec4 paint = texture(albedo_atlas, UV);
	vec3 bump = texture(normal_atlas, UV).rgb;
	// The flames a hand above would bleach the ash.
	ALBEDO = paint.rgb * COLOR.rgb * mix(1.0, under_fire, clamp(level, 0.0, 1.0));
	ROUGHNESS = bump.b;
	SPECULAR = 0.25;
	NORMAL_MAP = vec3(bump.rg, 1.0);
	NORMAL_MAP_DEPTH = relief;
	// The heat breathes slowly through the bed and runs faster along the cracks.
	float slow = textureLod(fire_noise, place * 0.55 + vec3(0.0, -TIME * 0.035, TIME * 0.021), 0.0).x;
	float quick = textureLod(fire_noise, place * 1.5 + vec3(TIME * 0.05, -TIME * 0.11, 0.0), 0.0).w;
	float draught = smoothstep(0.30, 0.72, slow * 0.68 + quick * 0.32 + (level - 1.0) * 0.45);
	float crack = paint.a;
	// A hot coal glows whole, darker on its scales; a log only in some of its cracks.
	float whole = smoothstep(0.55, 1.0, COLOR.a);
	float heat = COLOR.a * crack * mix(0.18, 1.2, draught * draught);
	heat += whole * 0.55 * draught * (0.35 + 0.65 * quick);
	heat *= smoothstep(0.0, 0.5, level);
	ALBEDO *= 1.0 - 0.6 * clamp(heat, 0.0, 1.0);
	EMISSION = mix(deep_heat, full_heat, smoothstep(0.22, 0.95, heat)) * heat * energy;
}
