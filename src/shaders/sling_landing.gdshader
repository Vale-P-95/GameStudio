shader_type spatial;
// The ink ring where a sling shot will come down: a ring and a dot with a
// slightly uneven edge, on a thin paper halo so it reads on dark ground too.
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

uniform vec3 ink : source_color = vec3(0.17, 0.11, 0.08);
uniform vec3 paper : source_color = vec3(0.95, 0.9, 0.8);

float band(float r, float at, float half_width, float soft) {
	return 1.0 - smoothstep(half_width - soft, half_width + soft, abs(r - at));
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float a = atan(p.y, p.x);
	float wobble = sin(a * 3.0 + 0.7) * 0.018 + sin(a * 7.0) * 0.01;
	float r = length(p) + wobble;
	float soft = max(fwidth(r), 0.01);
	float ring = band(r, 0.8, 0.07, soft);
	float dot_ink = 1.0 - smoothstep(0.1 - soft, 0.1 + soft, r);
	float mark = max(ring, dot_ink);
	float halo = max(band(r, 0.8, 0.15, soft * 2.0), 1.0 - smoothstep(0.16, 0.2, r)) * 0.75;
	ALBEDO = mix(paper, ink, mark);
	ALPHA = max(mark * 0.95, halo);
}
