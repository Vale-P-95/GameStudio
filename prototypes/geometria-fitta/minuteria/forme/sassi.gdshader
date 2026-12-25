// PROTOTYPE - NOT FOR PRODUCTION
// Stones, clods, bark. Colour only by material and by relief: worn edges pale, hollows and the
// part near the ground stained by the soil, lichen where the stone looks up.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "forma.gdshaderinc"
#include "tavolozza.gdshaderinc"

varying vec3 v_place;
varying vec3 v_up;

void vertex() {
	v_who = vec3(INSTANCE_CUSTOM.xzw) + vec3(0.5, 0.0, 0.0);
	v_spot = shape_vertex(VERTEX_ID, INSTANCE_CUSTOM, VERTEX, NORMAL);
	v_place = VERTEX;
	v_up = mat3(MODEL_MATRIX) * NORMAL;
}

void fragment() {
	float chance = v_who.y;
	vec3 dust = mix(terra, sentiero, fract(v_who.z));
	float grain = shape_noise(v_place.xz * 13.0 + v_place.y * 7.0 + chance * 50.0);
	float up = normalize(v_up).y;
	vec3 paint;
	float rough = 0.85;
	if (v_who.x < 14.0) {
		paint = mix(sasso_caldo, sasso_freddo, smoothstep(0.35, 0.75, chance));
		paint *= 0.62 + 0.42 * fract(chance * 13.1) + 0.16 * (grain - 0.5);
		// Stones come from the soil they lie on: their hue is never far from it.
		paint = mix(paint, dust * (0.72 + 0.4 * fract(chance * 7.3)), 0.38);
		float lichen = smoothstep(0.62, 0.72, grain * 0.6 + 0.4 * shape_noise(v_place.xz * 5.0 + chance * 9.0)) * smoothstep(0.4, 0.8, up);
		paint = mix(paint, lichene, lichen * 0.5 * step(0.55, fract(chance * 5.9)) * (1.0 - fract(v_who.z)));
		// `v_spot.w`: how much the neighbours stand over the surface; negative on the edges.
		paint *= 1.0 + clamp(-v_spot.w * 0.9 - 0.10, -0.25, 0.30);
		rough = 0.82;
	} else if (v_who.x < 18.0) {
		paint = dust * (0.72 + 0.35 * chance) * (0.86 + 0.28 * grain) * (1.0 + clamp(-v_spot.w * 1.2, -0.3, 0.3));
		rough = 0.95;
	} else {
		float ribs = shape_noise(vec2(v_place.x * 5.0, v_place.z * 46.0) + chance * 30.0);
		paint = mix(corteccia_scura, corteccia_chiara, ribs * 0.65 + 0.45 * fract(chance * 9.0));
	}
	// Dust climbs a little on whatever is half buried.
	float low = 1.0 - smoothstep(0.02, 0.20, v_spot.z + 0.06 * (grain - 0.5));
	paint = mix(paint, dust * 0.86, low * (v_who.x < 18.0 ? 0.7 : 0.3));
	ALBEDO = paint;
	ROUGHNESS = rough;
	SPECULAR = 0.3;
	AO = mix(0.5, 1.0, smoothstep(-0.02, 0.22, v_spot.z));
	AO_LIGHT_AFFECT = 0.35;
}
