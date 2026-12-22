shader_type spatial;
// One smear of clay on the ground, dropped by a marked creature: a dragged
// blot with a tail and a few crumbs. UV.y runs along the way it walked.
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley;

uniform vec4 colour : source_color = vec4(0.6, 0.35, 0.2, 1.0);
uniform float strength : hint_range(0.0, 1.0) = 1.0;
uniform float seed = 0.0;

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x),
		mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float wobble = noise2(p * 4.0 + seed) * 0.5 + noise2(p * 11.0 + seed) * 0.25;
	// The head of the smear leads, the tail thins out behind it.
	vec2 body = vec2(p.x * (1.9 + max(p.y, 0.0) * 1.8), p.y * 1.25 + 0.1);
	float blot = 1.0 - smoothstep(0.78, 0.9, length(body) + wobble * 0.6);
	float crumbs = smoothstep(0.8, 0.84, noise2(p * 9.0 + seed * 2.0));
	crumbs *= 1.0 - smoothstep(0.6, 0.95, length(p));
	float mask = max(blot, crumbs);
	if (mask < 0.02) {
		discard;
	}
	float drag = 0.85 + 0.25 * noise2(vec2(p.x * 22.0, p.y * 2.5) + seed);
	ALBEDO = colour.rgb * drag;
	ROUGHNESS = 0.85;
	ALPHA = mask * 0.92 * strength;
}
