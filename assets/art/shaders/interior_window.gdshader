// Window panes of the interiors: bright, blurred daylight behind old uneven glass.
// COLOR = (across, up, seed) written by the Blender kit. Where UV.x > 0 the mesh is a painted
// landscape on layered planes (an open terrace): COLOR is then the colour of the view itself.
shader_type spatial;
render_mode unshaded, shadows_disabled;

uniform vec3 sky : source_color = vec3(0.72, 0.84, 0.95);
uniform vec3 haze : source_color = vec3(1.0, 0.95, 0.84);
uniform vec3 hills : source_color = vec3(0.60, 0.66, 0.42);
uniform float energy : hint_range(0.0, 6.0) = 1.7;
uniform sampler2D wear_noise : filter_linear_mipmap, repeat_enable;

uniform float view_energy : hint_range(0.0, 3.0) = 1.05;

instance uniform vec3 day_tint = vec3(0.80, 0.88, 1.0);

varying vec3 pane;
varying float painted;

void vertex() {
	pane = COLOR.rgb;
	painted = step(0.01, UV.x);
}

void fragment() {
	vec2 wobble = texture(wear_noise, pane.xy * 0.9 + pane.z).rg - 0.5;
	vec2 p = pane.xy + wobble * vec2(0.10, 0.07);
	// Parallax: the view slides a little behind the frame.
	p += VIEW.xy * vec2(-0.10, 0.06);
	float ridge = 0.36 + 0.07 * sin(p.x * 4.3 + pane.z * 9.0) + 0.03 * sin(p.x * 11.0 + pane.z * 5.0);
	vec3 col = mix(haze, sky, smoothstep(0.45, 1.05, p.y));
	col = mix(mix(hills, haze, 0.35), col, smoothstep(ridge - 0.09, ridge + 0.09, p.y));
	float dusty = texture(wear_noise, pane.xy * 0.45 + 0.21).r;
	vec2 rim = smoothstep(vec2(0.0), vec2(0.10), pane.xy) * smoothstep(vec2(1.0), vec2(0.90), pane.xy);
	vec3 glass = col * energy * mix(0.62, 1.0, rim.x * rim.y) * (0.82 + 0.30 * dusty);
	ALBEDO = mix(glass, pane * view_energy, painted) * day_tint;
}
