// The whirlpool of the strait: a funnel of water with arms of foam that wind towards its heart.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, specular_schlick_ggx;

uniform sampler2D ripples : filter_linear_mipmap, repeat_enable;
uniform vec3 deep : source_color = vec3(0.01, 0.10, 0.17);
uniform vec3 shallow : source_color = vec3(0.05, 0.38, 0.44);
uniform vec3 foam : source_color = vec3(0.93, 0.98, 0.96);
uniform float hollow = 2.2;
uniform float turns = 2.4;
uniform float speed = 0.55;

void vertex() {
	float r = clamp(length(UV - vec2(0.5)) * 2.0, 0.0, 1.0);
	VERTEX.y -= hollow * pow(1.0 - r, 2.2);
}

void fragment() {
	vec2 at = UV - vec2(0.5);
	float r = clamp(length(at) * 2.0, 0.0, 1.0);
	float turn = atan(at.y, at.x) / TAU;
	float wind = turn + turns * log(r + 0.08) * 0.42 + TIME * speed * 0.12;
	float broken = texture(ripples, vec2(wind * 3.0, r * 1.7 - TIME * 0.05)).r;
	float arms = smoothstep(0.62, 0.95, sin(wind * TAU * 3.0) * 0.5 + 0.5 + (broken - 0.5) * 0.7);
	arms *= smoothstep(1.0, 0.72, r) * smoothstep(0.02, 0.16, r);
	float heart = smoothstep(0.16, 0.04, r) * step(0.42, broken);
	ALBEDO = mix(mix(deep, shallow, smoothstep(0.0, 0.8, r)), foam, clamp(arms + heart * 0.5, 0.0, 1.0));
	ROUGHNESS = mix(0.18, 0.7, arms);
	ALPHA = smoothstep(1.0, 0.82, r);
}
