shader_type spatial;
// The rain too far to be seen drop by drop: a round curtain about the eye, of threads up close and
// of drifting grey farther off. What stands behind it fades, as behind so much air full of water.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

#include "res://assets/art/shaders/harbour_roofs.gdshaderinc"

uniform sampler2D grain : filter_linear_mipmap, repeat_enable, hint_default_black;
uniform float rain : hint_range(0.0, 1.0) = 1.0;
uniform float radius = 15.0;
// Share of the light it holds back, and how plain its threads are.
uniform float veil : hint_range(0.0, 1.0) = 0.12;
uniform float threads : hint_range(0.0, 1.0) = 0.0;

global uniform vec3 sky_farside;

varying vec3 at;

float dice(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 from_eye = at.xz - NODE_POSITION_WORLD.xz;
	float round_m = atan(from_eye.x, from_eye.y) * radius;
	float height = at.y;
	// Broad gusts that pass by and come down.
	vec2 gust_at = vec2(round_m * 0.022 + TIME * 0.02, height * 0.012 + TIME * 0.16);
	float gust = smoothstep(0.3, 0.75, texture(grain, gust_at).r);
	float held = veil * rain * mix(0.6, 1.25, gust);
	float thread = 0.0;
	if (threads > 0.0) {
		for (int i = 0; i < 2; i++) {
			float width = (0.075 + 0.05 * float(i)) * radius / 13.0;
			float column = floor(round_m / width);
			float along = (height + TIME * 9.0) / (1.1 * radius / 13.0) + dice(vec2(column, float(i) + 3.0)) * 17.0;
			float there = step(dice(vec2(column, floor(along))), rain * 0.42);
			float side = abs(fract(round_m / width) - mix(0.2, 0.8, dice(vec2(column, floor(along) + 5.0)))) * width;
			// As wide on a large screen as on a small one.
			float pixel = max(fwidth(round_m), 0.0001) * max(VIEWPORT_SIZE.y / 900.0, 1.0);
			float line = 1.0 - smoothstep(0.35 * pixel, 1.1 * pixel, side);
			float part = clamp(fract(along) / 0.26, 0.0, 1.0);
			thread = max(thread, there * line * sin(part * PI));
		}
	}
	ALBEDO = sky_farside * mix(1.0, 1.35, thread);
	ALPHA = clamp(held + thread * threads * mix(0.6, 1.0, gust), 0.0, 1.0) * step(highest_over(at.xz), height);
}
