// PROTOTYPE - NOT FOR PRODUCTION
// Painted pond ground for the demo: sand and pebbles under water, wet mud at the line,
// washes of grass above.
shader_type spatial;

varying vec3 world_pos;

float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
			mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0)), f.x), f.y);
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = world_pos.xz;
	float wash = noise(p * 0.55) * 0.6 + noise(p * 1.9) * 0.4;
	vec3 sand = mix(vec3(0.56, 0.49, 0.32), vec3(0.75, 0.67, 0.46), wash);
	// One pebble per cell, each with its own size and tone, ringed by a thin darker line.
	vec2 q = p * 2.6 + vec2(noise(p * 2.0), noise(p * 2.0 + 9.0)) * 0.5;
	vec2 cell = floor(q);
	vec2 off = fract(q) - 0.5 - (vec2(hash(cell), hash(cell + 3.1)) - 0.5) * 0.4;
	float size = 0.12 + hash(cell + 7.7) * 0.28;
	float d = length(off * vec2(1.0, 1.35));
	float stone = (1.0 - smoothstep(size - 0.04, size, d)) * step(0.35, hash(cell + 1.3));
	float outline = (1.0 - smoothstep(0.0, 0.07, abs(d - size))) * step(0.35, hash(cell + 1.3));
	vec3 tone = mix(vec3(0.42, 0.40, 0.34), vec3(0.80, 0.74, 0.60), hash(cell + 5.0));
	sand = mix(sand, tone * (1.0 - off.y * 0.5), stone);
	sand = mix(sand, sand * 0.6, outline);
	vec3 grass = mix(vec3(0.27, 0.36, 0.17), vec3(0.50, 0.57, 0.28), smoothstep(0.3, 0.75, wash));
	grass *= 0.88 + noise(p * vec2(14.0, 6.0)) * 0.26;
	vec3 mud = vec3(0.34, 0.27, 0.18);
	float h = world_pos.y + (noise(p * 2.7) - 0.5) * 0.12;
	vec3 col = mix(sand, mud, smoothstep(-0.1, 0.03, h));
	col = mix(col, grass, smoothstep(0.1, 0.2, h));
	// Deep bed loses its light.
	col *= mix(1.0, 0.6, smoothstep(-0.4, -2.0, world_pos.y));
	ALBEDO = col;
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
}
