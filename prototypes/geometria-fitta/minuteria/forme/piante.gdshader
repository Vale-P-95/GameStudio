// PROTOTYPE - NOT FOR PRODUCTION
// Leaves, twigs and tufts. Thin things let light through.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "forma.gdshaderinc"
#include "tavolozza.gdshaderinc"

uniform int family = 1; // 1 leaves, 2 twigs, 3 tufts

void vertex() {
	v_who = vec3(INSTANCE_CUSTOM.xzw) + vec3(0.5, 0.0, 0.0);
	v_spot = shape_vertex(VERTEX_ID, INSTANCE_CUSTOM, VERTEX, NORMAL);
}

void fragment() {
	float chance = v_who.y;
	float across = abs(v_spot.y - 0.5) * 2.0;
	vec3 paint;
	if (family == 1) {
		paint = leaf_colour(chance);
		// The layer below is older: darker, wetter, closer to the soil.
		bool below = v_who.z < 8.0;
		float blotch = shape_noise(v_spot.xy * vec2(9.0, 5.0) + chance * 40.0);
		if (below) {
			paint = mix(paint * 0.80, foglia_bruna * 0.72, 0.30 + 0.4 * fract(chance * 5.3));
		}
		// Drier and darker towards the edge, in blotches.
		paint *= mix(1.10, 0.66, across * across * 0.55 + 0.45 * smoothstep(0.45, 0.8, blotch));
		// Veins: the midrib, and the ones that leave it at an angle.
		float vein = abs(fract(v_spot.x * 9.0 - across * 1.6) - 0.5) * 2.0;
		float thin = fwidth(v_spot.x * 9.0 - across * 1.6);
		float veins = smoothstep(0.80, 0.97, vein) * (1.0 - smoothstep(0.15, 0.5, thin)) * (1.0 - across * 0.6);
		float rib = 1.0 - smoothstep(0.03, 0.09, across);
		paint = mix(paint, foglia_ocra * 1.05, max(rib * 0.5, veins * 0.28));
		BACKLIGHT = paint * 0.35;
		ROUGHNESS = below ? 0.62 : 0.74;
		if (!FRONT_FACING) {
			paint = mix(paint, foglia_ocra * 0.72, 0.35);
		}
	} else if (family == 2) {
		paint = mix(corteccia_scura, corteccia_chiara, 0.15 + 0.8 * chance);
		float rings = shape_noise(v_spot.xy * vec2(26.0, 6.0) + chance * 30.0);
		paint *= 0.72 + 0.5 * rings;
		ROUGHNESS = 0.9;
	} else {
		bool blade = v_who.x >= 4.0;
		vec3 base = blade ? filo : trifoglio;
		paint = base * (0.72 + 0.5 * chance);
		paint = mix(paint, base.grb * vec3(1.0, 0.85, 1.0), 0.18 * fract(chance * 7.7));
		if (blade) {
			paint = mix(paint, base * vec3(1.45, 1.25, 1.0), (1.0 - v_spot.x) * 0.45);
		} else {
			// The pale chevron, the fold.
			float mark = 1.0 - smoothstep(0.03, 0.10, abs(v_spot.x - 0.50 + across * 0.16));
			paint = mix(paint, base * vec3(1.9, 1.5, 1.7), mark * 0.32 * (1.0 - across * 0.5));
			paint *= 1.0 - 0.18 * (1.0 - smoothstep(0.02, 0.08, across));
		}
		paint *= mix(0.42, 1.05, smoothstep(0.0, 0.42, v_spot.z));
		BACKLIGHT = paint * 0.5;
		ROUGHNESS = 0.7;
	}
	ALBEDO = paint;
	SPECULAR = 0.25;
	AO = mix(0.45, 1.0, smoothstep(0.0, family == 3 ? 0.4 : 0.12, v_spot.z));
	AO_LIGHT_AFFECT = 0.3;
}
