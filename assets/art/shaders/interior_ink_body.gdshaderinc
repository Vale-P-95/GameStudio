// Thin sepia line for the interiors: same inverted hull as ink_outline.gdshader, but the line keeps a
// constant, thin size on screen and melts away on what is close to the camera and on lit edges.
uniform vec4 ink : source_color = vec4(0.169, 0.114, 0.078, 1.0);
uniform float screen_width : hint_range(0.0, 0.01) = 0.0011;
uniform float max_width : hint_range(0.0, 0.05) = 0.010;
// Distance (m) where the line starts and where it is complete.
uniform float near_start = 0.5;
uniform float near_full = 3.5;
uniform float line_variation : hint_range(0.0, 0.8) = 0.45;
// The line is pushed back (m) along the view ray, so it only shows around the silhouette and never
// pierces thin things made of two sheets almost touching; folded cloth needs more.
uniform float setback = 0.015;
uniform float cloth_setback = 0.08;

instance uniform vec3 day_tint = vec3(0.80, 0.88, 1.0);

varying vec3 shade;

void vertex() {
	float dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	float vary = 1.0 + line_variation * sin(dot(VERTEX, vec3(7.1, 11.3, 5.7)));
	float w = min(dist * screen_width, max_width) * mix(0.25, 1.0, smoothstep(near_start, near_full, dist));
	VERTEX += NORMAL * w * vary;
	vec3 view = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	view *= 1.0 + (UV2.x < -0.5 ? cloth_setback : setback) / max(dist, 0.05);
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(view, 1.0)).xyz;
	shade = COLOR.rgb * (CUSTOM0.rgb + CUSTOM1.rgb * day_tint + 0.10);
}

void fragment() {
#ifdef LENS_FADE
	if (lens_dissolves(length(VERTEX), FRAGCOORD.xy)) {
		discard;
	}
#endif
	// The ink takes a little of the colour it surrounds, so it never reads as a black wire.
	ALBEDO = mix(ink.rgb * 0.55, shade * 0.35, 0.45);
}
