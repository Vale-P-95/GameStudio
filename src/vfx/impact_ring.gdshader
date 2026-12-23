// A ragged ring of dust and ink that runs out along the ground.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, cull_disabled;

uniform vec4 tint : source_color = vec4(0.62, 0.54, 0.4, 0.85);
uniform float age = 0.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
			mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float d = length(p);
	float grow = 1.0 - pow(1.0 - age, 3.0);
	float ragged = noise(p * 7.0) * 0.6 + noise(p * 17.0) * 0.4;
	float band = 1.0 - smoothstep(0.02, 0.16 * (1.0 - age) + 0.03, abs(d - grow * 0.82 - (ragged - 0.5) * 0.16));
	ALBEDO = tint.rgb;
	ALPHA = tint.a * band * smoothstep(0.25, 0.7, ragged + 0.25) * (1.0 - age);
}
