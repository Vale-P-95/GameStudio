// A candle flame: a drop of hot gas, blue and clear at the foot, dark around the wick, brightest at
// two thirds of its height. It leans and trembles with the air of the room, each one on its own.
shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, unshaded, shadows_disabled, fog_disabled;

uniform float brightness = 2.0;

varying float tall;
varying float mood;

float wave(float t, float salt) {
	return sin(t * 1.7 + salt) * 0.5 + sin(t * 4.3 + salt * 2.1) * 0.3 + sin(t * 9.1 + salt * 3.7) * 0.2;
}

void vertex() {
	float salt = float(INSTANCE_ID) * 2.39;
	tall = VERTEX.y + 0.5;
	mood = 1.0 + 0.10 * wave(TIME * 1.3, salt + 4.0);
	// The sphere narrows to a point on top.
	VERTEX.xz *= mix(1.0, 0.42, smoothstep(0.35, 0.95, tall)) * mix(0.8, 1.0, smoothstep(0.0, 0.25, tall));
	VERTEX.y = tall * mood - 0.5;
	vec2 lean = vec2(wave(TIME, salt), wave(TIME * 0.9, salt + 9.0));
	VERTEX.xz += lean * 0.30 * tall * tall;
}

void fragment() {
	float facing = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float body = smoothstep(0.06, 0.75, facing);
	float glow = smoothstep(0.10, 0.45, tall);
	vec3 soot = mix(vec3(1.0, 0.24, 0.03), vec3(1.0, 0.45, 0.10), body);
	vec3 color = mix(vec3(0.05, 0.10, 0.45) * 0.25, soot * 1.1, glow);
	ALBEDO = color * body * brightness * mood;
	ALPHA = body * glow * 0.55;
}
