shader_type canvas_item;
// Ink bleeding in from the edges of the page, with a feathered, fibrous front.

uniform vec4 ink : source_color = vec4(0.08, 0.07, 0.06, 1.0);
uniform float cover : hint_range(0.0, 1.0) = 0.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x),
		f.y);
}

float fibres(vec2 p) {
	float sum = 0.0;
	float amp = 0.5;
	for (int i = 0; i < 5; i++) {
		sum += amp * noise(p);
		p *= 2.1;
		amp *= 0.5;
	}
	return sum;
}

void fragment() {
	float aspect = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	vec2 p = vec2((UV.x - 0.5) * aspect, UV.y - 0.5);
	float edge = 1.0 - length(p) / length(vec2(aspect * 0.5, 0.5));
	float field = edge * 0.6 + fibres(UV * vec2(aspect, 1.0) * 6.0) * 0.6;
	float front = cover * 1.35 - 0.05;
	float a = 1.0 - smoothstep(front - 0.04, front + 0.04, field);
	if (cover >= 1.0) {
		a = 1.0;
	}
	COLOR = vec4(ink.rgb, a * ink.a * step(0.001, cover));
}
