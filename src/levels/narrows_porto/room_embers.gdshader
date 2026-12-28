// The bed under the flames: lumps of coal with fire in their cracks. The draught passes over them
// and each lights up in turn, then a skin of ash dims it again.
shader_type spatial;
render_mode cull_back, ambient_light_disabled;

uniform sampler3D noise : filter_linear, repeat_enable;
uniform float level = 1.0;
uniform float clock = 0.0;
uniform float brightness = 5.0;

varying vec2 place;
varying float high;

vec2 scatter(vec2 cell) {
	return fract(sin(vec2(dot(cell, vec2(127.1, 311.7)), dot(cell, vec2(269.5, 183.3)))) * 43758.5453);
}

// Distance to the nearest crack, and a number of its own for the lump.
vec2 lumps(vec2 p) {
	vec2 cell = floor(p);
	float first = 8.0;
	float second = 8.0;
	float own = 0.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			vec2 other = cell + vec2(float(x), float(y));
			float gap = length(other + scatter(other) - p);
			if (gap < first) {
				second = first;
				first = gap;
				own = scatter(other + 7.0).x;
			} else if (gap < second) {
				second = gap;
			}
		}
	}
	return vec2(second - first, own);
}

void vertex() {
	place = VERTEX.xz;
	vec2 lump = lumps(place * 26.0);
	float middle = 1.0 - smoothstep(0.5, 1.0, length(UV * 2.0 - 1.0));
	high = smoothstep(0.0, 0.45, lump.x) * (0.5 + lump.y);
	VERTEX.y += middle * (0.022 + 0.020 * high) - 0.016 * (1.0 - middle);
}

void fragment() {
	vec2 lump = lumps(place * 26.0);
	vec2 crumbs = lumps(place * 70.0);
	float around = length(UV * 2.0 - 1.0);
	float middle = 1.0 - smoothstep(0.35, 0.95, around + (texture(noise, vec3(place * 3.0, 0.2)).x - 0.5) * 0.7);
	float draught = texture(noise, vec3(place.x * 2.0 + clock * 0.11, clock * 0.17, place.y * 2.0)).y;
	float alive = smoothstep(0.30, 0.75, draught * 0.7 + lump.y * 0.35 + (level - 1.0) * 0.5) * middle;
	float crack = 1.0 - smoothstep(0.02, 0.26, lump.x);
	float heat = alive * (0.22 + 0.78 * crack) * (0.7 + 0.3 * (1.0 - smoothstep(0.0, 0.2, crumbs.x)));
	vec3 ash = mix(vec3(0.004, 0.0035, 0.003), vec3(0.030, 0.027, 0.024), smoothstep(0.25, 0.8, high) * (0.4 + 0.6 * crumbs.y));
	ALBEDO = ash;
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
	EMISSION = mix(vec3(0.55, 0.035, 0.002), vec3(1.0, 0.38, 0.07), heat) * heat * heat * brightness * level;
	ALPHA = 1.0 - smoothstep(0.86, 1.0, around + (crumbs.y - 0.5) * 0.12);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
