shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// Water in the kappa's dish. A flat disc: UV runs from the centre (0.5) to the edge.

uniform vec3 deep : source_color = vec3(0.02, 0.20, 0.27);
uniform vec3 shallow : source_color = vec3(0.16, 0.62, 0.68);
uniform vec3 sky : source_color = vec3(0.72, 0.90, 0.97);
uniform vec3 leaf : source_color = vec3(0.78, 0.36, 0.06);
/// 1 full, 0 empty: a shallow puddle shows the bowl through it.
uniform float level : hint_range(0.0, 1.0) = 1.0;
/// Grows when the dish is shaken.
uniform float agitation : hint_range(0.0, 1.0) = 0.0;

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

float ripple(vec2 p, float t) {
	return noise(p * 5.0 + vec2(t * 0.5, t * 0.3)) + 0.5 * noise(p * 11.0 - vec2(t * 0.4, t * 0.6));
}

float leaf_mask(vec2 p, vec2 at, float turn, float size) {
	p = (p - at) / size;
	p = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * p;
	float width = 0.42 * (1.0 - p.x * p.x);
	return smoothstep(0.0, 0.12, width - abs(p.y)) * step(abs(p.x), 1.0);
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float r = length(p);
	float t = TIME * (1.0 + 2.0 * agitation);
	float e = 0.03;
	float h = ripple(p, t);
	vec2 slope = vec2(ripple(p + vec2(e, 0.0), t) - h, ripple(p + vec2(0.0, e), t) - h) / e;
	NORMAL = normalize(NORMAL + (TANGENT * slope.x + BINORMAL * slope.y) * (0.035 + 0.09 * agitation));
	float depth = (1.0 - r * r) * mix(0.35, 1.0, level);
	vec3 water = mix(shallow, deep, smoothstep(0.05, 0.95, depth));
	float glint = smoothstep(0.85, 1.3, h + 0.25 * (1.0 - r));
	float fresnel = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 3.0);
	water = mix(water, sky, clamp(0.6 * glint + 0.7 * fresnel, 0.0, 0.85));
	water = mix(water, sky, 0.6 * smoothstep(0.93, 0.985, r));
	vec2 drift = 0.05 * vec2(sin(TIME * 0.31), cos(TIME * 0.23));
	float leaves = leaf_mask(p, vec2(-0.45, 0.10) + drift, 0.5 + 0.2 * sin(TIME * 0.2), 0.17);
	leaves = max(leaves, leaf_mask(p, vec2(0.38, 0.42) - drift, 2.3, 0.13));
	leaves *= smoothstep(0.15, 0.4, level);
	ALBEDO = mix(water, leaf * (0.75 + 0.4 * h * 0.6), leaves);
	ROUGHNESS = mix(0.06, 0.6, leaves);
	SPECULAR = 0.6;
	ALPHA = max(leaves, mix(0.55, 0.93, smoothstep(0.0, 0.5, depth)) * smoothstep(1.0, 0.97, r));
}
