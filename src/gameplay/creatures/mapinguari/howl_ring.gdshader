shader_type spatial;
// The front of a howl, running along the ground: a low wall of bent air that rolls the dust of the
// forest floor with it. Ragged at the top, gone at the bottom, so no edge of the mesh shows.
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform float strength : hint_range(0.0, 1.0) = 1.0;
/// Metres from the mouth: keeps the puffs the same size while the ring opens.
uniform float radius = 1.0;
uniform float bend = 0.03;
uniform vec3 dust : source_color = vec3(0.66, 0.5, 0.35);
uniform float dust_amount : hint_range(0.0, 1.0) = 0.65;

varying vec3 local;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash(cell), hash(cell + vec2(1.0, 0.0)), f.x),
		mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), f.x),
		f.y
	);
}

float puffs(vec2 p) {
	return noise(p) * 0.55 + noise(p * 2.1 + 7.3) * 0.3 + noise(p * 4.3 + 2.9) * 0.15;
}

void vertex() {
	local = VERTEX;
}

void fragment() {
	float height = local.y + 0.5;
	// The noise is read on the plane of the ring, so there is no seam where the angle starts over.
	vec2 around = normalize(local.xz) * radius;
	float roll = puffs(around * 1.7 + vec2(height * 1.3, -height * 1.9) - TIME * 1.4);
	float top = 0.3 + 0.7 * roll;
	float body = smoothstep(0.0, 0.22, height) * (1.0 - smoothstep(top * 0.45, top, height));
	// Seen edge on, the wall would close in a hard line.
	float facing = smoothstep(0.12, 0.6, abs(dot(NORMAL, VIEW)));
	float power = body * facing * smoothstep(0.0, 0.5, strength);
	vec2 push = vec2(roll - 0.5, 0.5 - height) * bend * power;
	vec3 behind = textureLod(screen, SCREEN_UV + push, power * 1.5).rgb;
	float lit = mix(0.75, 1.25, height);
	ALBEDO = mix(behind, dust * lit * (0.5 + dot(behind, vec3(0.4))), power * roll * dust_amount * 1.6);
	ALPHA = smoothstep(0.0, 0.3, power);
}
