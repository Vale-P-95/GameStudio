// A sheet of falling water (src/levels/dressing/waterfall.gd): long white strands that speed up
// on the way down, blue gaps between them, torn sides and a boil of foam at the foot.
// UV.x runs across the fall, UV.y down in metres; COLOR.r is 0 at the lip and 1 at the foot,
// COLOR.g tells the sheets apart (0 back, 1 front).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_disabled, shadows_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 white_color : source_color = vec3(0.97, 0.99, 1.0);
uniform vec3 mid_color : source_color = vec3(0.76, 0.89, 0.95);
uniform vec3 deep_color : source_color = vec3(0.40, 0.64, 0.76);
uniform float width = 5.0;
uniform float speed = 3.2;
// Thinner strands for a fall of a forest stream, and how much of it stays clear water (0: all foam).
uniform float strands = 1.0;
uniform float clear : hint_range(0.0, 0.3) = 0.0;
// Above 0 the back sheet dissolves into the foam at the foot instead of ending on a line.
uniform float soft_foot = 0.0;

void fragment() {
	float down = COLOR.r;
	float sheet = COLOR.g;
	float across = UV.x * width * strands;
	float run = UV.y - TIME * speed * (1.0 + 0.25 * sheet);
	// Three sizes of strands, each stretched along the fall.
	float wide = texture(flow_noise, vec2(across * 0.075 + sheet * 0.37, run * 0.012)).r;
	float thin = texture(flow_noise, vec2(across * 0.26 + wide * 0.10, run * 0.030 + sheet * 0.5)).r;
	float fine = texture(flow_noise, vec2(across * 0.80 + 0.3, run * 0.085)).r;
	float strand = wide * 0.45 + thin * 0.38 + fine * 0.17;
	float drops = texture(flow_noise, vec2(across * 0.5, run * 0.34)).r;
	float foam = smoothstep(0.36 + clear, 0.56 + clear, strand + (down - 0.5) * 0.12);
	foam = max(foam, smoothstep(0.80, 1.0, down + (drops - 0.5) * 0.35));
	foam = max(foam, smoothstep(0.05, 0.0, down) * 0.55);
	vec3 col = mix(deep_color, mid_color, smoothstep(0.30 + clear, 0.50 + clear, strand));
	col = mix(col, white_color, foam);
	// The sides break into threads; the front sheet is only strands.
	float side = abs(UV.x - 0.5) * 2.0;
	float torn = smoothstep(1.0, 0.70, side + (thin - 0.5) * 0.9 + (drops - 0.5) * 0.25 * down);
	float body = mix(0.93, smoothstep(0.44, 0.60, strand), sheet);
	ALBEDO = col;
	EMISSION = col * foam * 0.10;
	ROUGHNESS = 1.0;
	ALPHA = clamp(torn * body, 0.0, 1.0) * mix(1.0, smoothstep(1.02, 0.86, down + (drops - 0.5) * 0.3), sheet);
	if (soft_foot > 0.0) {
		ALPHA *= smoothstep(1.0, 0.8, down + (drops - 0.5) * 0.35);
	}
}
