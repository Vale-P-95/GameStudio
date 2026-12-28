shader_type spatial;
// The rain too far to be seen drop by drop: round curtains about the eye, of threads up close and of
// drifting grey farther off. What stands behind them fades, as behind so much air full of water.
// All in one sheet over the picture: each pixel goes only through the curtains it has before what it
// shows, and is blended once however many they are.
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;

#include "res://assets/art/shaders/harbour_roofs.gdshaderinc"

const int CURTAINS = 4;

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable, hint_default_black;
uniform float rain : hint_range(0.0, 1.0) = 1.0;
// For each curtain, the nearest first: how far (m), the light it holds back, how plain its threads.
uniform vec3 curtains[CURTAINS];

global uniform vec3 sky_farside;

varying vec3 ray;

float dice(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
	vec4 there = INV_PROJECTION_MATRIX * vec4(VERTEX.xy, 0.5, 1.0);
	ray = mat3(INV_VIEW_MATRIX) * (there.xyz / there.w);
}

// The threads of one curtain `far` metres away: `column` metres around it, `height` over the ground,
// `pixel` metres to a pixel. Each has its own length, place and strength.
float threads_at(float far, float column, float height, float pixel) {
	float grown = far / 13.0;
	float most = 0.0;
	for (int i = 0; i < 2; i++) {
		float width = (0.07 + 0.047 * float(i)) * grown;
		float id = floor(column / width);
		float along = (height + TIME * 9.0) / (1.15 * grown) + dice(vec2(id, float(i) + 3.0 + far)) * 17.0;
		vec2 one = vec2(id, floor(along) + float(i) * 31.0);
		float there = step(dice(one), rain * 0.45);
		float side = abs(fract(column / width) - mix(0.2, 0.8, dice(one + 5.0))) * width;
		float line = 1.0 - smoothstep(0.2 * pixel, 1.0 * pixel, side);
		float part = clamp(fract(along) / mix(0.1, 0.3, dice(one + 11.0)), 0.0, 1.0);
		most = max(most, there * line * sin(part * PI) * mix(0.35, 1.0, dice(one + 17.0)));
	}
	return most;
}

void fragment() {
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 there = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float flat_ray = length(ray.xz);
	// Metres along the ground to what the pixel shows.
	float shown = depth <= 0.000001 ? 1e6 : length((mat3(INV_VIEW_MATRIX) * (there.xyz / there.w)).xz);
	vec3 way = ray / max(flat_ray, 0.0001);
	float bearing = atan(way.x, way.z);
	float pixel_turn = 2.0 / (PROJECTION_MATRIX[0][0] * VIEWPORT_SIZE.x);
	// As wide on a large screen as on a small one.
	pixel_turn *= max(VIEWPORT_SIZE.y / 900.0, 1.0);
	// Straight up and straight down there is no curtain, and no rim to see either.
	float level = 1.0 - smoothstep(0.7, 1.8, abs(way.y));
	float clear = 1.0;
	vec3 light = vec3(0.0);
	for (int i = 0; i < CURTAINS; i++) {
		float far = curtains[i].x;
		if (far >= shown || level <= 0.0) {
			break;
		}
		vec3 at = CAMERA_POSITION_WORLD + way * far;
		if (highest_over(at.xz) > at.y) {
			continue;
		}
		float column = bearing * far;
		vec2 gust_at = vec2(column * 0.022 + TIME * 0.02, at.y * 0.012 + TIME * 0.16);
		float gust = smoothstep(0.3, 0.75, textureLod(grain, gust_at, 0.0).r);
		float held = curtains[i].y * rain * mix(0.6, 1.25, gust);
		float thread = 0.0;
		if (curtains[i].z > 0.0) {
			// The wind leans them, to the side where it blows across the view.
			float lean = dot(slant * 1.6, vec2(way.z, -way.x));
			thread = threads_at(far, column + at.y * lean, at.y, pixel_turn * far) * mix(0.6, 1.0, gust);
		}
		// What is near ends softly against walls and roofs.
		float soft = smoothstep(0.0, 0.6, shown - far) * level;
		float cover = clamp(held + thread * curtains[i].z, 0.0, 1.0) * soft;
		light += clear * cover * sky_farside * mix(1.0, 1.3, thread);
		clear *= 1.0 - cover;
	}
	if (clear > 0.997) {
		discard;
	}
	ALBEDO = light / (1.0 - clear);
	ALPHA = 1.0 - clear;
}
