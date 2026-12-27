// Thin sepia line around the stones, walls and houses of the lands: the inverted hull of
// ink_outline.gdshader, but the line takes the light of the place (it never glows at night), sits
// behind the piece (no net of lines in the joints of a wall) and thins out to nothing with distance.
shader_type spatial;
// The line takes the shadows too: without them it stayed in full sun inside a vault or a joint and
// showed as orange wedges and specks.
render_mode cull_front;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#ifdef PLANT_LEVELS
#include "res://assets/art/shaders/gradual.gdshaderinc"
#endif
#ifdef KIT_SWAY
#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/kit_sway.gdshaderinc"
#endif

uniform vec3 ink : source_color = vec3(0.486, 0.353, 0.259);
// Metres: near the camera, growth per metre, ceiling.
uniform float width : hint_range(0.0, 0.05) = 0.002;
uniform float distance_gain : hint_range(0.0, 0.02) = 0.0004;
uniform float max_width : hint_range(0.0, 0.05) = 0.007;
uniform vec2 fade_out = vec2(12.0, 30.0);
// How far (m) the line is pushed back along the view ray.
uniform float setback = 0.015;
// How far (m) toward the eye the shadow is read: the hull lies behind the piece it surrounds and
// would be shaded by it on a sunlit silhouette.
uniform float shade_lift = 0.06;

void vertex() {
#ifdef PLANT_LEVELS
	VERTEX = gradual(VERTEX, CUSTOM2, CUSTOM3.xy, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz,
			PROJECTION_MATRIX[1][1], IN_SHADOW_PASS ? 0.0 : VIEWPORT_SIZE.y);
#endif
#ifdef KIT_SWAY
	kit_sway(VERTEX, NORMAL, MODEL_MATRIX, TIME);
#endif
	float shown = far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	VERTEX *= shown;
	float dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	float w = min(width + dist * distance_gain, max_width);
	w *= 1.0 - smoothstep(fade_out.x, fade_out.y, dist);
	w *= 1.0 + 0.35 * sin(dot(VERTEX, vec3(7.1, 11.3, 5.7)));
	w *= shown;
#ifdef PLANT_LEVELS
	// The next level of a plant has no line: this one is gone before the leaves change over.
	if (CUSTOM3.y > 0.0) {
		w *= 1.0 - smoothstep(0.55, 0.95, dist / CUSTOM3.y);
	}
#endif
	// The width is in metres of the world: a piece placed at twice its size keeps the same line.
	VERTEX += NORMAL * w / max(length(MODEL_MATRIX[1].xyz), 0.001);
	vec3 view = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	view *= 1.0 + setback / max(dist, 0.05);
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(view, 1.0)).xyz;
}

void fragment() {
	LIGHT_VERTEX = VERTEX - normalize(VERTEX) * shade_lift;
	ALBEDO = ink;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

// The same tone on every side: a line has no volume.
void light() {
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * 0.6 / PI;
}
