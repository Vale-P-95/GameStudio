// PROTOTYPE - NOT FOR PRODUCTION
// Stones, clay flakes and bark of the Hollow Plains, in the light of the game (storybook_ramp) and
// in the colours of the very ground they lie on: each takes the paint of a spot half a metre away,
// so a red bank has red stones and a cream road cream ones.
shader_type spatial;
render_mode diffuse_lambert;

#include "../forme/forma.gdshaderinc"
#include "suolo_sotto.gdshaderinc"
#include "ombra_piane.gdshaderinc"

// storybook_ramp.gdshaderinc, with the sun that the small things leave (its light() cannot be asked).
uniform vec3 shadow_tint : source_color = vec3(0.60, 0.56, 0.74);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 light_tint = vec3(1.36, 1.27, 1.10);
uniform sampler2D land_height : filter_linear, repeat_disable;
uniform sampler2D heaps_map : filter_linear, repeat_disable; // letti_piane.glsl
// The same as in regole_piane.glslinc.
const float HEAP = 0.22;

uniform vec3 stone_color : source_color = vec3(0.58, 0.525, 0.478); // the stones of the game (#94867A)
uniform vec3 bark_color : source_color = vec3(0.478, 0.36, 0.282);

varying vec3 v_place;
varying flat vec3 v_under;
varying flat vec3 v_paint;
varying float small_sun;
varying vec2 v_world;
varying flat float v_size; // metres
varying float v_over; // metres over the ground
varying vec2 v_heap; // stones, leaves

// Height of the heap over the world, and of the land under it. Texel i lies at corner + i * texel.
float heap_top(vec2 p, out vec2 heap) {
	vec2 at = (p - ground_window.xy) * ground_window.z + 0.5 / vec2(textureSize(land_height, 0));
	vec4 h = textureLod(heaps_map, at, 0.0);
	heap = h.ra;
	return textureLod(land_height, at, 0.0).r + HEAP * max(h.r, h.a);
}

void vertex() {
	v_who = vec3(INSTANCE_CUSTOM.xzw) + vec3(0.5, 0.0, 0.0);
	v_spot = shape_vertex(VERTEX_ID, INSTANCE_CUSTOM, VERTEX, NORMAL);
	v_place = VERTEX;
	v_heap = vec2(0.0);
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_over = world.y - heap_top(world.xz, v_heap);
	v_world = world.xz;
	if (INSTANCE_CUSTOM.x > 25.5) {
		// The earth of a heap: a disc whose vertices rise to the heap under them. Neighbours lie on
		// the same surface, and where there is no heap it is a finger under the ground.
		vec3 there = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec2 none;
		there.y = heap_top(there.xz, v_heap);
		float e = 0.07;
		vec3 slope = vec3(heap_top(there.xz - vec2(e, 0.0), none) - heap_top(there.xz + vec2(e, 0.0), none), 2.0 * e,
				heap_top(there.xz - vec2(0.0, e), none) - heap_top(there.xz + vec2(0.0, e), none));
		there.y -= 0.012 * (1.0 - smoothstep(0.02, 0.16, max(v_heap.x, v_heap.y))) + 0.004;
		VERTEX = (inverse(MODEL_MATRIX) * vec4(there, 1.0)).xyz;
		NORMAL = normalize(transpose(mat3(MODEL_MATRIX)) * slope);
		v_place = there;
	}
	v_size = length(MODEL_MATRIX[0].xyz);
	float chance = INSTANCE_CUSTOM.z;
	vec2 root = MODEL_MATRIX[3].xz;
	v_under = ground_under(root, 2.0);
	vec3 near_by = ground_under(root + 0.6 * (vec2(fract(chance * 37.0), fract(chance * 91.0)) - 0.5), 0.0);
	float light = dot(v_under, vec3(0.30, 0.55, 0.15));
	float tone = fract(chance * 13.1);
	vec3 paint;
	if (INSTANCE_CUSTOM.x < 13.5) {
		// One rock, the one the land already shows, leaning towards the earth it lies on. What
		// tells two stones apart is how light they are, not their hue.
		vec3 hue = mix(stone_color / dot(stone_color, vec3(0.30, 0.55, 0.15)), v_under / max(light, 0.02), 0.04 + 0.26 * fract(chance * 7.3));
		float level = mix(dot(stone_color, vec3(0.30, 0.55, 0.15)), light, 0.25) * 1.05;
		paint = hue * level * mix(0.50, 1.38, tone * tone * 0.5 + tone * 0.5);
	} else if (INSTANCE_CUSTOM.x > 21.5) {
		// Dry clay is the soil itself, paler where it has lost its water.
		paint = mix(v_under, near_by, 0.4) * mix(1.02, 1.30, tone);
	} else {
		paint = mix(bark_color * mix(0.7, 1.2, tone), v_under, 0.2);
	}
	v_paint = paint;
}

// Crumbs of earth: one a cell, each of its own size, some cells with none. x: how far in radii of that crumb,
// yz: the way to it, w: its chance.
vec4 crumb(vec2 p) {
	// Bent lines, so that no row of cells shows.
	p += 0.55 * vec2(shape_noise(p * 0.45), shape_noise(p * 0.45 + 19.0));
	vec2 i = floor(p);
	vec4 best = vec4(9.0, 0.0, 0.0, 0.0);
	for (int k = 0; k < 9; k++) {
		vec2 cell = i + vec2(float(k % 3) - 1.0, float(k / 3) - 1.0);
		vec2 at = cell + fract(sin(vec2(dot(cell, vec2(127.1, 311.7)), dot(cell, vec2(269.5, 183.3)))) * 43758.5453);
		float chance = fract(sin(dot(cell, vec2(41.3, 289.1))) * 24634.6345);
		float far = distance(p, at) / mix(0.18, 0.95, chance * chance);
		if (far < best.x) {
			best = vec4(far, p - at, chance);
		}
	}
	return best;
}

void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.84 + 0.16, 0.0, 1.0) * min(ATTENUATION, small_sun);
	vec3 tone = mix(shadow_tint, mid_tint, smoothstep(0.10, 0.32, lit));
	tone = mix(tone, light_tint, smoothstep(0.48, 0.78, lit));
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}

void fragment() {
	small_sun = 1.0;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	float chance = v_who.y;
	if (v_who.x > 26.0) {
		vec2 around = small_light_at(v_place.xz);
		small_sun = around.y;
		vec3 earth = ground_under(v_place.xz, 0.0);
		// Grit in the earth: dark and pale grains a centimetre wide, and leaf mould under leaves.
		float grains = shape_noise(v_place.xz * 90.0) * 0.6 + shape_noise(v_place.xz * 38.0) * 0.4;
		float full = smoothstep(0.05, 0.45, v_heap.x);
		// Little round crumbs up close, that melt in their mean where they are smaller than a pixel.
		vec4 near_crumb = crumb(v_place.xz * 34.0);
		float shown = full * (1.0 - smoothstep(0.35, 0.9, length(fwidth(v_place.xz * 34.0))));
		float round_one = 1.0 - smoothstep(0.55, 1.0, near_crumb.x);
		earth *= mix(1.0, mix(0.30, 0.78, grains), full) * mix(1.0, mix(0.72, mix(0.85, 1.55, fract(near_crumb.w * 7.0)), round_one), shown);
		vec3 bulge = vec3(near_crumb.y, 0.0, near_crumb.z) * 1.3 * round_one * shown;
		NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(bulge, 0.0)).xyz);
		earth = mix(earth, vec3(0.13, 0.075, 0.04) * mix(0.7, 1.3, grains), smoothstep(0.08, 0.40, v_heap.y) * 0.85);
		ALBEDO = earth * mix(vec3(0.52, 0.45, 0.46), vec3(1.0), around.x);
	} else {
	small_sun = small_sun_on(v_world, max(v_over, 0.0), v_who.y);
	bool flake = v_who.x > 22.0;
	float grain = shape_noise(v_place.xz * 13.0 + v_place.y * 7.0 + chance * 50.0);
	float wash = shape_noise(v_place.xz * 3.4 + v_place.y * 5.0 + chance * 21.0);
	// The recipe of the stones of the game (storybook_litter): washes, a slanted vein, earth at the foot.
	float vein = shape_noise(vec2(v_place.x + v_place.y * 5.0, v_place.z * 0.6) * 4.0 + chance * 33.0);
	vec3 paint = v_paint * (0.70 + 0.46 * wash + 0.22 * (grain - 0.5));
	paint *= 1.0 - (flake ? 0.0 : 0.26) * smoothstep(0.60, 0.74, vein);
	// Beds of the rock, the bands the large stones of the game show.
	float bed = fract(v_place.y * 6.0 + v_place.x * 0.9 + wash * 1.3 + chance * 7.0);
	paint *= 1.0 - (flake ? 0.0 : 0.20) * smoothstep(0.42, 0.55, bed) * (1.0 - smoothstep(0.90, 1.0, bed));
	// Edges worn pale, hollows dark.
	paint *= 1.0 + clamp(-v_spot.w * 0.9 - 0.08, -0.25, 0.28);
	// Earth climbs on what is half buried, and the foot of a stone is the ground itself.
	float low = 1.0 - smoothstep(0.03, flake ? 0.07 : 0.20, v_spot.z + 0.07 * (grain - 0.5));
	paint = mix(paint, v_under * 0.42, low * 0.85 * smoothstep(0.02, 0.09, v_size));
	ALBEDO = paint;
	// A side that faces the horizon sees half of the sky, and the ground hides part of the rest.
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	AO = mix(0.45, 1.0, smoothstep(-0.02, 0.24, v_spot.z)) * mix(0.55, 1.0, clamp(0.5 + 0.5 * up, 0.0, 1.0));
	AO_LIGHT_AFFECT = 0.35;
	}
}
