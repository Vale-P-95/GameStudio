shader_type spatial;
// A drop as the eye sees it in a thirtieth of a second: a short faint thread that carries the light
// of the sky. It shows against what is dark and is lost against the sky. It stops on the roofs.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

#include "res://assets/art/shaders/harbour_roofs.gdshaderinc"

uniform float strength : hint_range(0.0, 1.0) = 0.5;
// Right before the lens a drop would draw a bar across the picture.
uniform vec2 near_fade = vec2(0.7, 2.2);
// Farther than this (m) single drops are no longer seen.
uniform vec2 far_fade = vec2(11.0, 18.0);

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;

global uniform vec3 sky_farside;

varying float seen;
varying flat float own;

void vertex() {
	vec3 axis = normalize(MODEL_MATRIX[1].xyz);
	vec3 middle = MODEL_MATRIX[3].xyz;
	vec3 to_eye = CAMERA_POSITION_WORLD - middle;
	float far = length(to_eye);
	// No two drops are as long or as plain.
	own = fract(sin(float(INSTANCE_ID) * 12.9898) * 43758.5453);
	axis *= mix(0.35, 1.25, own);
	// Never thinner than most of a pixel of a screen 900 high: what it gains in width it loses in strength.
	float pixel = far * 1.15 / (PROJECTION_MATRIX[1][1] * min(VIEWPORT_SIZE.y, 900.0));
	float wide = max(1.0, pixel / 0.004);
	vec3 side = normalize(cross(normalize(axis), to_eye)) * wide;
	seen = smoothstep(near_fade.x, near_fade.y, far) * (1.0 - smoothstep(far_fade.x, far_fade.y, far)) / pow(wide, 0.35);
	seen *= step(highest_over(middle.xz), middle.y);
	vec3 world = middle + (side * VERTEX.x + axis * VERTEX.y) * step(0.001, seen);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
}

void fragment() {
	// A drop is a small lens upside down: it carries the light of what is above and behind it.
	vec3 behind = textureLod(screen, clamp(SCREEN_UV - vec2(0.0, 0.09), 0.0, 1.0), 0.0).rgb;
	ALBEDO = mix(behind * 1.25, sky_farside * 1.35, 0.4);
	ALPHA = strength * mix(0.4, 1.0, fract(own * 7.0)) * seen * sin(UV.y * PI) * (1.0 - abs(UV.x * 2.0 - 1.0) * 0.6);
}
