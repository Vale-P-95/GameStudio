// Thin sepia line around the stones, walls and houses of the lands: the inverted hull of
// ink_outline.gdshader, but the line takes the light of the place (it never glows at night), sits
// behind the piece (no net of lines in the joints of a wall) and thins out to nothing with distance.
shader_type spatial;
render_mode cull_front, shadows_disabled;

uniform vec3 ink : source_color = vec3(0.486, 0.353, 0.259);
// Metres: near the camera, growth per metre, ceiling.
uniform float width : hint_range(0.0, 0.05) = 0.002;
uniform float distance_gain : hint_range(0.0, 0.02) = 0.0005;
uniform float max_width : hint_range(0.0, 0.05) = 0.009;
uniform vec2 fade_out = vec2(12.0, 30.0);
// How far (m) the line is pushed back along the view ray.
uniform float setback = 0.015;

void vertex() {
	float dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	float w = min(width + dist * distance_gain, max_width);
	w *= 1.0 - smoothstep(fade_out.x, fade_out.y, dist);
	w *= 1.0 + 0.35 * sin(dot(VERTEX, vec3(7.1, 11.3, 5.7)));
	// The width is in metres of the world: a piece placed at twice its size keeps the same line.
	VERTEX += NORMAL * w / max(length(MODEL_MATRIX[1].xyz), 0.001);
	vec3 view = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	view *= 1.0 + setback / max(dist, 0.05);
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(view, 1.0)).xyz;
}

void fragment() {
	ALBEDO = ink;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

// The same tone on every side: a line has no volume.
void light() {
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * 0.6 / PI;
}
