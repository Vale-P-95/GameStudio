shader_type spatial;
// A splash of clay or pigment on a creature: a blot with a torn edge and a
// ring of droplets, thrown on the skin along the ball's flight. Laid as an
// extra pass over the model, so it follows the skin in every pose.
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley;

uniform vec4 colour : source_color = vec4(0.6, 0.35, 0.2, 1.0);
uniform vec3 centre = vec3(0.0);
// From the body toward where the ball came from.
uniform vec3 side = vec3(0.0, 0.0, 1.0);
uniform float radius = 0.34;
// How far behind the hit point the skin can be and still catch colour.
uniform float depth = 1.2;
uniform float strength : hint_range(0.0, 1.0) = 1.0;
uniform float seed = 0.0;

varying vec3 world_pos;
varying vec3 world_normal;

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(mix(hash31(i), hash31(i + vec3(1, 0, 0)), f.x),
			mix(hash31(i + vec3(0, 1, 0)), hash31(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash31(i + vec3(0, 0, 1)), hash31(i + vec3(1, 0, 1)), f.x),
			mix(hash31(i + vec3(0, 1, 1)), hash31(i + vec3(1, 1, 1)), f.x), f.y),
		f.z);
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(mat3(MODEL_MATRIX) * NORMAL);
	// Just off the skin, so it never flickers with the body below.
	VERTEX += NORMAL * 0.002;
}

void fragment() {
	vec3 p = world_pos - centre;
	float along = dot(p, side);
	float facing = smoothstep(0.0, 0.25, dot(normalize(world_normal), side));
	facing *= step(abs(along), depth);
	float d = length(p - side * along) / radius;
	float wobble = noise3(p * 14.0 + seed) * 0.6 + noise3(p * 34.0 + seed) * 0.25;
	float blot = 1.0 - smoothstep(0.86, 0.94, d + wobble * 0.75);
	float drops = smoothstep(0.76, 0.8, noise3(p * 26.0 + seed * 3.0));
	drops *= 1.0 - smoothstep(1.1, 1.6, d);
	float mask = max(blot, drops) * facing;
	if (mask < 0.02) {
		discard;
	}
	// Thicker, darker rim where the wet colour gathers.
	float rim = smoothstep(0.55, 0.9, d + wobble * 0.75) * blot;
	ALBEDO = colour.rgb * mix(1.0, 0.72, rim) * (0.9 + 0.2 * noise3(p * 60.0));
	ROUGHNESS = 0.75;
	ALPHA = mask * 0.95 * strength;
}
