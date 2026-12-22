// The ink thread of I-26: dark ink with a gold glint that runs toward the end.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

uniform vec3 ink : source_color = vec3(0.07, 0.05, 0.12);
uniform vec3 gold : source_color = vec3(0.95, 0.74, 0.32);
uniform float flow_speed = 1.6;
uniform float drop_length = 3.5;

void fragment() {
	float phase = fract((UV.y - TIME * flow_speed) / drop_length);
	// Each drop swells toward its head and thins to a tail.
	float body = smoothstep(0.0, 0.75, phase) * (1.0 - smoothstep(0.92, 1.0, phase));
	float half_width = mix(0.2, 0.5, body);
	float edge = 1.0 - smoothstep(half_width - 0.12, half_width, abs(UV.x - 0.5));
	float glint = smoothstep(0.78, 0.9, phase) * (1.0 - smoothstep(0.92, 1.0, phase));
	ALBEDO = mix(ink, gold, glint);
	ALPHA = edge * mix(0.45, 0.95, body);
}
