// A narrow running brook (src/levels/dressing/brook.gd): painted streaks that slide downstream,
// pale foam on the banks and on the small falls. UV.x runs across, UV.y downstream in metres;
// COLOR.r is how steep the water falls (0 flat, 1 waterfall).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform vec3 water_color : source_color = vec3(0.2, 0.39, 0.46);
uniform vec3 light_color : source_color = vec3(0.46, 0.65, 0.7);
uniform vec3 foam_color : source_color = vec3(0.93, 0.95, 0.9);
// Metres per second of the streaks on the flat; the falls run three times as fast.
uniform float flow_speed = 0.55;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 part = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	return mix(
		mix(hash(cell), hash(cell + vec2(1.0, 0.0)), part.x),
		mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), part.x),
		part.y
	);
}

void fragment() {
	float fall = COLOR.r;
	float down = UV.y - TIME * flow_speed;
	float bend = noise(vec2(UV.x * 2.0, down * 0.8)) * 0.35;
	float streak = noise(vec2((UV.x + bend) * 7.0, down * mix(1.3, 0.5, fall)));
	float bank = abs(UV.x - 0.5) * 2.0;
	float foam = smoothstep(0.84, 1.0, bank + (streak - 0.5) * 0.4) * 0.7;
	foam = max(foam, fall * smoothstep(0.35, 0.6, streak));
	vec3 col = mix(water_color, light_color, smoothstep(0.45, 0.62, streak));
	ALBEDO = mix(col, foam_color, foam);
	ROUGHNESS = mix(0.18, 0.8, foam);
	SPECULAR = 0.5;
	ALPHA = mix(0.86, 0.96, foam) * smoothstep(1.0, 0.9, bank);
}
