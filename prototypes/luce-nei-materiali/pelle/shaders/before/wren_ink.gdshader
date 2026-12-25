// PROTOTYPE - NOT FOR PRODUCTION
// The sepia line of Wren: finer and lighter than the creatures' (Wren is seen from close), never
// black. An inverted hull, as the next pass of the body's material.
shader_type spatial;
render_mode cull_front, specular_disabled;

uniform vec4 ink : source_color = vec4(0.36, 0.23, 0.15, 1.0);
uniform sampler2D skin : source_color, hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float width : hint_range(0.0, 0.2) = 0.0006;
uniform float distance_gain : hint_range(0.0, 0.2) = 0.0004;
uniform float max_width : hint_range(0.0, 0.5) = 0.012;
uniform float line_variation : hint_range(0.0, 0.8) = 0.5;
// On a surface of hair and skin: the line only goes around the hair, not the ears or the nose.
uniform bool hair_only = false;

void vertex() {
	float dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	float w = min(width + max(dist - 1.0, 0.0) * distance_gain, max_width);
	float vary = 1.0 + line_variation * sin(dot(VERTEX, vec3(37.1, 51.3, 29.7)));
	float model_scale = max(length(MODEL_MATRIX[1].xyz), 0.001);
	VERTEX += NORMAL * w * vary / model_scale;
}

void fragment() {
	vec3 under = texture(skin, UV).rgb;
	if (hair_only && dot(under, vec3(0.299, 0.587, 0.114)) > 0.09) {
		discard;
	}
	// A darker tone of what it surrounds, warmed toward sepia.
	ALBEDO = mix(under * 0.6, ink.rgb, 0.4);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	NORMAL = -NORMAL;
}
