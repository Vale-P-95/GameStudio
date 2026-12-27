// PROTOTYPE - NOT FOR PRODUCTION
// The ground under the small things. It knows how much litter is too far to be drawn one by one
// and takes on its mean colour: the total stays the same, whoever draws it.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

global uniform vec3 contact_window;
uniform sampler2D open_sky : filter_linear, repeat_disable, hint_default_white;
uniform sampler2D litter_map : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D mask_map : filter_linear, repeat_disable;
uniform vec3 land; // corner x, z, 1 / side
#include "res://forme/tavolozza.gdshaderinc"
uniform float small_on = 0.0;
uniform float limit = 30.0;
uniform float thinning = 0.4;

varying vec3 v_world;

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = p - i;
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(127.1, 311.7)), dot(i + vec2(1, 0), vec2(127.1, 311.7)),
			dot(i + vec2(0, 1), vec2(127.1, 311.7)), dot(i + 1.0, vec2(127.1, 311.7)))) * 43758.5453);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

// Nearest of the spots around: two chances of its own, a shade, how much of it is there.
vec4 spots(vec2 p, float many) {
	p *= many;
	ivec2 i = ivec2(floor(p));
	float best = 1e9;
	vec4 out_of = vec4(0.0);
	for (int k = 0; k < 9; k++) {
		vec2 cell = vec2(i + ivec2(k % 3 - 1, k / 3 - 1));
		vec3 h = fract(sin(vec3(dot(cell, vec2(127.1, 311.7)), dot(cell, vec2(269.5, 183.3)), dot(cell, vec2(419.2, 371.9)))) * 43758.5453);
		vec2 to = p - cell - 0.5 - (h.xy - 0.5) * 0.7;
		float turn = h.z * 6.2832;
		to = vec2(to.x * cos(turn) + to.y * sin(turn), (to.y * cos(turn) - to.x * sin(turn)) * 1.7);
		float far = length(to);
		if (far < best) {
			best = far;
			out_of = vec4(fract(h.x * 7.7 + h.z), h.y, h.z, 1.0 - smoothstep(0.55, 0.7, far));
		}
	}
	return out_of;
}

void vertex() {
	v_world = VERTEX;
}

void fragment() {
	vec2 p = v_world.xz;
	vec2 spot = (p - land.xy) * land.z;
	vec4 mask = texture(mask_map, spot);
	vec4 litter = texture(litter_map, spot);
	float broad = noise(p * 0.5) * 0.6 + noise(p * 1.7) * 0.4;
	float near = 1.0 - smoothstep(6.0, 22.0, length(CAMERA_POSITION_WORLD - v_world));
	float fine = noise(p * 9.0) * 0.5 + mix(0.5, noise(p * 31.0) * 0.55 + noise(p * 83.0) * 0.45, near) * 0.5;
	vec3 soil = mix(vec3(0.165, 0.108, 0.070), vec3(0.315, 0.215, 0.140), broad * 0.6 + fine * 0.4);
	vec3 path = mix(vec3(0.285, 0.205, 0.135), vec3(0.435, 0.33, 0.225), broad * 0.5 + fine * 0.5);
	vec3 grass = mix(vec3(0.100, 0.125, 0.045), vec3(0.205, 0.215, 0.080), broad * 0.45 + fine * 0.55);
	vec3 paint = mix(soil, grass, smoothstep(0.35, 0.65, mask.g + (fine - 0.5) * 0.5));
	paint = mix(paint, path, smoothstep(0.3, 0.7, mask.r + (fine - 0.5) * 0.3));
	paint *= mix(1.0, 0.75, litter.a * 0.8);
	if (small_on > 0.0) {
		// Grains too small to be shapes: the same beds, painted.
		float bed = smoothstep(0.30, 0.62, litter.g) * mask.r + 0.25 * smoothstep(0.2, 0.6, litter.g) * (1.0 - mask.g);
		float grains = max(length(dFdx(p)), length(dFdy(p))) * 60.0;
		vec4 g = spots(p + 7.3, 60.0);
		float seen = 1.0 - smoothstep(0.35, 0.9, grains);
		paint *= mix(1.0, mix(0.72, 1.16, g.y), step(g.x, bed) * g.w * seen * 0.8);
		// Share of the things not born yet at this distance (see `order` in semina.glsl).
		float far = length(CAMERA_POSITION_WORLD - v_world) / limit;
		float missing = clamp((far - thinning) / (1.0 - thinning), 0.0, 1.0);
		// What is too far to be drawn one by one goes on as spots of the same size and colour,
		// and spots smaller than two pixels as their mean: no line where the things stop.
		vec4 h = spots(p, 14.0);
		float width = max(length(dFdx(p)), length(dFdy(p))) * 14.0;
		float single = 1.0 - smoothstep(0.35, 0.9, width);
		float leaves = 1.0 - exp(-(litter.r * 2.0 + 0.15 + 0.55 * mask.b) * 1.15);
		float share = leaves * missing;
		vec3 mean = foglia_ruggine * 0.34 + foglia_ocra * 0.30 + foglia_bruna * 0.36;
		paint = mix(paint, mix(mean * 0.80, leaf_colour(h.y) * mix(0.62, 1.05, h.z), single),
				mix(share, step(h.x, share) * step(0.004, share) * h.w, single));
		float grit = (1.0 - exp(-litter.g * 0.30)) * missing;
		paint = mix(paint, sasso_caldo * 0.85, grit);
	}
	vec2 at = (p - contact_window.xy) * contact_window.z;
	vec2 border = min(at, 1.0 - at);
	float inside = smoothstep(0.0, 0.10, min(border.x, border.y));
	float open = small_on > 0.0 && inside > 0.0 ? mix(1.0, texture(open_sky, at).r, inside) : 1.0;
	ALBEDO = paint * mix(vec3(1.0), vec3(open, open * 0.97, open * 0.92), 0.35);
	AO = open;
	AO_LIGHT_AFFECT = 0.45;
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
