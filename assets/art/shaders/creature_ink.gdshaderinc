// Body of creature_ink.gdshader, shared with its living variant.
#ifdef LIVING
#include "res://assets/art/shaders/living_motion.gdshaderinc"
#endif

uniform vec4 ink : source_color = vec4(0.29, 0.188, 0.129, 1.0);
uniform sampler2D skin : source_color, hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float width : hint_range(0.0, 0.2) = 0.002;
// The line grows with the distance up to a limit, to stay readable from afar.
uniform float distance_gain : hint_range(0.0, 0.2) = 0.0004;
uniform float max_width : hint_range(0.0, 0.5) = 0.012;
// Change of width along the line (0 = constant).
uniform float line_variation : hint_range(0.0, 0.8) = 0.35;

void vertex() {
#ifdef LIVING
	living_deform(VERTEX, NORMAL, BONE_INDICES, BONE_WEIGHTS, CUSTOM0);
#endif
	float dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	float w = min(width + dist * distance_gain, max_width);
	float vary = 1.0 + line_variation * sin(dot(VERTEX, vec3(7.1, 11.3, 5.7)));
	float model_scale = max(length(MODEL_MATRIX[1].xyz), 0.001);
	VERTEX += NORMAL * w * vary / model_scale;
}

void fragment() {
	ALBEDO = min(ink.rgb, texture(skin, UV).rgb * 0.5);
	ROUGHNESS = 1.0;
	// The hull shows its inside: the light must fall on it as on the skin that it surrounds.
	NORMAL = -NORMAL;
}
