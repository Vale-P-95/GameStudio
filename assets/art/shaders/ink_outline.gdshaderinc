// Body of ink_outline.gdshader, shared with its living variant.
#include "res://assets/art/shaders/wind.gdshaderinc"

#ifdef LIVING
#include "res://assets/art/shaders/living_motion.gdshaderinc"
#endif

uniform vec4 ink : source_color = vec4(0.29, 0.188, 0.129, 1.0);
uniform float width : hint_range(0.0, 0.2) = 0.018;
// Lo spessore cresce con la distanza fino a un massimo, per restare leggibile da lontano
uniform float distance_gain : hint_range(0.0, 0.2) = 0.012;
uniform float max_width : hint_range(0.0, 0.5) = 0.08;
// Variazione dello spessore lungo il tratto (0 = costante)
uniform float line_variation : hint_range(0.0, 0.8) = 0.35;
uniform float interactive_glow : hint_range(0.0, 1.0) = 0.0;
uniform vec3 gold_ink : source_color = vec3(0.851, 0.643, 0.255);
// Sway of a windy plant (0 = still), same values as storybook_vegetation.gdshader.
uniform float sway_amplitude = 0.0;
uniform float mesh_height = 1.0;

void vertex() {
#ifdef LIVING
	living_deform(VERTEX, NORMAL, BONE_INDICES, BONE_WEIGHTS, CUSTOM0);
#endif
	float sway_weight = pow(clamp(VERTEX.y / max(mesh_height, 0.001), 0.0, 1.0), 1.6);
	float dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	float w = min(width + dist * distance_gain, max_width);
	float vary = 1.0 + line_variation * sin(dot(VERTEX, vec3(7.1, 11.3, 5.7)));
	// The width is in metres of the world: a piece placed at twice its size keeps the same line.
	float model_scale = max(length(MODEL_MATRIX[1].xyz), 0.001);
	VERTEX += NORMAL * w * vary / model_scale;
	if (sway_amplitude > 0.0) {
		vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 offset = wind_offset(MODEL_MATRIX[3].xyz, world, sway_weight, sway_amplitude, TIME);
		VERTEX += inverse(mat3(MODEL_MATRIX)) * offset;
	}
}

void fragment() {
	ALBEDO = mix(ink.rgb, gold_ink, interactive_glow);
}
