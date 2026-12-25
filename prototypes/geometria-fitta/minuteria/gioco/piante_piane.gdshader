// PROTOTYPE - NOT FOR PRODUCTION
// Dry leaves, twigs and straw of the Hollow Plains, in the light of the game.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert;

#include "../forme/forma.gdshaderinc"
#include "suolo_sotto.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

uniform int family = 1; // 1 leaves, 2 twigs, 3 straw, 4 dead stalks that stand
// The colours of the litter the land already has (hollow_plains_dressing.json).
uniform vec3 wood_color : source_color = vec3(0.478, 0.361, 0.282);
uniform vec3 straw_color : source_color = vec3(0.878, 0.737, 0.471);
uniform vec3 leaf_color : source_color = vec3(0.722, 0.471, 0.251);

varying flat vec3 v_under;
varying float v_far; // 0 near, 1 where thin things melt together

void vertex() {
	v_who = vec3(INSTANCE_CUSTOM.xzw) + vec3(0.5, 0.0, 0.0);
	v_spot = shape_vertex(VERTEX_ID, INSTANCE_CUSTOM, VERTEX, NORMAL);
	v_under = ground_under(MODEL_MATRIX[3].xz, 2.0);
	v_far = smoothstep(5.0, 16.0, distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD));
}

void fragment() {
	float chance = v_who.y;
	float tone = fract(chance * 17.0);
	float across = abs(v_spot.y - 0.5) * 2.0;
	vec3 paint;
	if (family == 1) {
		float sort = fract(chance * 5.3);
		paint = leaf_color * mix(0.62, 1.12, tone);
		paint = sort < 0.35 ? paint * vec3(0.72, 0.62, 0.62) : sort > 0.80 ? mix(paint, straw_color, 0.45) : paint;
		float blotch = shape_noise(v_spot.xy * vec2(9.0, 5.0) + chance * 40.0);
		paint *= mix(1.08, 0.72, across * across * 0.5 + 0.4 * smoothstep(0.45, 0.8, blotch));
		paint = mix(paint, straw_color * 0.8, (1.0 - smoothstep(0.03, 0.10, across)) * 0.35);
	} else if (family == 2) {
		paint = wood_color * mix(0.62, 1.15, tone);
		paint *= 0.76 + 0.44 * shape_noise(v_spot.xy * vec2(26.0, 6.0) + chance * 30.0);
	} else {
		paint = straw_color * mix(0.50, 0.92, tone) * mix(0.88, 1.06, shape_noise(vec2(v_spot.x * 5.0, chance * 60.0)));
	}
	if (family == 4) {
		// Dead stalks: browner than the living straw, dark at the foot, warm at the head.
		paint = mix(wood_color * 0.55, mix(wood_color * 1.15, straw_color * 0.72, tone), smoothstep(0.05, 0.75, v_spot.z));
	}
	if (family >= 3) {
		paint = mix(paint, mix(vec3(dot(paint, vec3(0.30, 0.55, 0.15))), v_under, 0.6), 0.55 * v_far);
	}
	// Old things take the dust of the place.
	ALBEDO = mix(paint, v_under, 0.12 + 0.25 * fract(chance * 29.0));
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	AO = mix(0.55, 1.0, smoothstep(0.0, 0.12, v_spot.z));
}
