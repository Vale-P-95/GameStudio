// What is left of a squonk: a small pool of tears with rings and bubbles, that the ground
// drinks. Drawn on a disc laid on the terrain; UV is centred on the disc.
shader_type spatial;
render_mode blend_mix, depth_draw_never, specular_schlick_ggx, shadows_disabled;

// 0 nothing, 1 full size; `dry` takes it away again from the edge.
uniform float spread : hint_range(0.0, 1.0) = 0.0;
uniform float dry : hint_range(0.0, 1.0) = 0.0;
// Strength of the rings and number of bubbles: high while it melts.
uniform float stir : hint_range(0.0, 1.0) = 0.0;
uniform float seed = 0.0;
// The clear strip of sky under the clouds of the dusk.
uniform vec3 sky : source_color = vec3(0.86, 0.74, 0.72);

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21) + seed);
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y);
}

// x: rim of a bubble, y: its glint.
vec2 bubbles(vec2 p) {
	vec2 cell = floor(p);
	float birth = hash21(cell);
	float life = fract(TIME * 0.55 + birth * 7.0);
	float round_ = floor(TIME * 0.55 + birth * 7.0);
	vec2 at = vec2(hash21(cell + round_ * 3.1), hash21(cell.yx + round_ * 1.7)) * 0.5 + 0.25;
	float size = mix(0.07, 0.22, hash21(cell + 9.0)) * smoothstep(0.0, 0.7, life);
	float d = length(p - cell - at);
	float here = step(hash21(cell + round_ * 5.0), stir * 0.75) * step(life, 0.93);
	float rim = smoothstep(size * 0.72, size * 0.95, d) * (1.0 - smoothstep(size, size * 1.12, d));
	float glint = 1.0 - smoothstep(size * 0.12, size * 0.22, length(p - cell - at + vec2(size * 0.4, size * 0.4)));
	return vec2(rim, glint) * here;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float edge = r + (noise2(p * 3.2 + seed) - 0.5) * 0.24 + (noise2(p * 9.0) - 0.5) * 0.1;
	float size = spread * (1.0 - dry * 0.75) * 0.78;
	float pool = 1.0 - smoothstep(size - 0.05, size, edge);
	// The damp ground around it.
	float damp = (1.0 - smoothstep(size, size + 0.2, edge)) * spread;
	float ring = sin(r * 46.0 - TIME * 13.0) * exp(-r * 2.2) * stir;
	float lap = noise2(p * 7.0 + TIME * 0.25) - 0.5;
	vec2 foam = bubbles(p * 7.0) + bubbles(p * 12.0 + 3.7);
	float meniscus = pool * smoothstep(size - 0.12, size - 0.03, edge);
	vec2 slope = (r > 0.001 ? p / r : vec2(0.0)) * (ring * 0.28 + meniscus * 0.35) + lap * 0.07;
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(slope.x, 0.0, slope.y, 0.0)).xyz);
	ALBEDO = mix(vec3(0.04, 0.035, 0.03), vec3(0.025, 0.04, 0.045), pool);
	ALBEDO = mix(ALBEDO, vec3(0.8, 0.88, 0.9), clamp(foam.x * 0.3 + foam.y * 0.8, 0.0, 1.0) * pool);
	float dried = 1.0 - smoothstep(0.75, 1.0, dry);
	ALPHA = max(damp * 0.55, pool * 0.6 + foam.x * 0.2 * pool) * smoothstep(0.02, 0.15, spread) * dried;
	ROUGHNESS = mix(0.5, 0.04, pool);
	SPECULAR = mix(0.3, 0.22, pool);
	// The sky of the dusk lies on the water, brighter where a ring or the rim tilts it.
	float grazing = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float glitter = smoothstep(0.1, 0.3, abs(slope.x + slope.y));
	EMISSION = sky * pool * (0.1 * grazing + 0.1 * glitter);
}
