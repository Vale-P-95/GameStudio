shader_type spatial;
// Brush stroke of light behind a blade. UV.x runs from the tail (0) to the
// blade (1), UV.y from the inner side (0) to the cutting edge (1).
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec3 ink : source_color = vec3(0.23, 0.13, 0.07);

void fragment() {
	float u = UV.x;
	// Two waves of different pitch make the ragged edge of a brush.
	float ragged = sin(u * 41.0) * 0.6 + sin(u * 97.0 + 1.7) * 0.4;
	float v = UV.y + ragged * 0.05 * (1.0 - u * 0.5);
	// Full near the edge, gone toward the inner side and the tail.
	float light = smoothstep(0.0, 0.75, v) * (1.0 - smoothstep(0.97, 1.02, v));
	float line = smoothstep(0.78, 0.86, v) * (1.0 - smoothstep(0.95, 1.02, v));
	float fade = smoothstep(0.0, 0.85, u);
	ALBEDO = mix(mix(COLOR.rgb, vec3(1.0), smoothstep(0.45, 0.75, v)), ink, line * 0.7);
	ALPHA = COLOR.a * fade * max(light, line);
}
