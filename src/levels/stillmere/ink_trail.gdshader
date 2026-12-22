// The ink thread of I-26: two hair-thin strokes of living ink that wind round
// each other, run toward where the track leads and break apart behind them.
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

uniform vec3 ink : source_color = vec3(0.09, 0.07, 0.22);
uniform vec3 glow : source_color = vec3(0.45, 0.62, 0.95);
uniform vec3 spark : source_color = vec3(1.0, 0.86, 0.55);
uniform float flow_speed = 1.3;
uniform float drop_length = 5.0;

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
	float along = UV.y - TIME * flow_speed;
	float phase = fract(along / drop_length);
	// Each stroke is born at its tail, thickens toward the head and lifts off.
	float body = smoothstep(0.0, 0.7, phase) * (1.0 - smoothstep(0.93, 1.0, phase));
	float across = UV.x - 0.5;
	float core = 0.0;
	float halo = 0.0;
	for (int i = 0; i < 2; i++) {
		float side = float(i) * 2.0 - 1.0;
		float centre = side * 0.2 * sin(along * 2.6 + float(i) * 2.0)
				+ (noise(vec2(along * 1.7, float(i) * 9.0)) - 0.5) * 0.28;
		float half_width = (0.012 + 0.038 * body) * (0.6 + 0.8 * noise(vec2(along * 4.0, float(i))));
		float d = abs(across - centre);
		core = max(core, 1.0 - smoothstep(half_width * 0.6, half_width, d));
		halo = max(halo, 1.0 - smoothstep(half_width, half_width + 0.11, d));
	}
	// The tail crumbles into specks instead of fading flat.
	float crumble = smoothstep(0.55 - body, 0.75 - body, noise(vec2(UV.x * 14.0, along * 9.0)));
	float head = smoothstep(0.82, 0.92, phase) * (1.0 - smoothstep(0.93, 1.0, phase));
	ALBEDO = mix(mix(glow, ink, clamp(core * 1.4, 0.0, 1.0)), spark, head * core);
	ALPHA = clamp(core * 0.95 + halo * 0.35, 0.0, 1.0) * body * crumble;
}
