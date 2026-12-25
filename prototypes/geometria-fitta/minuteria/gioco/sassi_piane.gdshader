// PROTOTYPE - NOT FOR PRODUCTION
// Stones, clay flakes and bark of the Hollow Plains, in the light of the game (storybook_ramp) and
// in the colours of the very ground they lie on: each takes the paint of a spot half a metre away,
// so a red bank has red stones and a cream road cream ones.
shader_type spatial;
render_mode diffuse_lambert;

#include "../forme/forma.gdshaderinc"
#include "suolo_sotto.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

uniform vec3 stone_color : source_color = vec3(0.58, 0.525, 0.478); // the stones of the game (#94867A)
uniform vec3 bark_color : source_color = vec3(0.478, 0.36, 0.282);

varying vec3 v_place;
varying flat vec3 v_under;
varying flat vec3 v_paint;

void vertex() {
	v_who = vec3(INSTANCE_CUSTOM.xzw) + vec3(0.5, 0.0, 0.0);
	v_spot = shape_vertex(VERTEX_ID, INSTANCE_CUSTOM, VERTEX, NORMAL);
	v_place = VERTEX;
	float chance = INSTANCE_CUSTOM.z;
	vec2 root = MODEL_MATRIX[3].xz;
	v_under = ground_under(root, 2.0);
	vec3 near_by = ground_under(root + 0.6 * (vec2(fract(chance * 37.0), fract(chance * 91.0)) - 0.5), 0.0);
	float light = dot(v_under, vec3(0.30, 0.55, 0.15));
	float tone = fract(chance * 13.1);
	vec3 paint;
	if (INSTANCE_CUSTOM.x < 13.5) {
		float sort = fract(chance * 7.3);
		// The broken rock of the place; pale crusts; iron; the grey stone the land already has.
		vec3 own = near_by * mix(0.46, 0.84, tone);
		vec3 cream = mix(near_by, vec3(light) * vec3(1.22, 1.10, 0.92), 0.65) * mix(0.78, 1.10, tone);
		vec3 rust = near_by * vec3(0.70, 0.50, 0.42) * mix(0.62, 1.0, tone);
		vec3 grey = stone_color * mix(0.62, 1.0, tone);
		paint = sort < 0.34 ? own : sort < 0.46 ? cream : sort < 0.60 ? rust : mix(grey, near_by, 0.15);
	} else if (INSTANCE_CUSTOM.x > 21.5) {
		// Dry clay is the soil itself, paler where it has lost its water.
		paint = mix(v_under, near_by, 0.4) * mix(1.02, 1.30, tone);
	} else {
		paint = mix(bark_color * mix(0.7, 1.2, tone), v_under, 0.2);
	}
	v_paint = paint;
}

void fragment() {
	float chance = v_who.y;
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
	paint = mix(paint, v_under * 0.42, low * 0.85);
	ALBEDO = paint;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	// A side that faces the horizon sees half of the sky, and the ground hides part of the rest.
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	AO = mix(0.45, 1.0, smoothstep(-0.02, 0.24, v_spot.z)) * mix(0.55, 1.0, clamp(0.5 + 0.5 * up, 0.0, 1.0));
	AO_LIGHT_AFFECT = 0.35;
}
