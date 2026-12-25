// Stones, clods, bark. Colour only by material and by relief: worn edges pale, hollows and the
// part near the ground stained by the soil, lichen where the stone looks up.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "forma.gdshaderinc"

uniform vec3 soil : source_color = vec3(0.30, 0.205, 0.135);

varying vec3 v_place;
varying vec3 v_up;

void vertex() {
	v_who = INSTANCE_CUSTOM.xz + vec2(0.5, 0.0);
	v_spot = shape_vertex(VERTEX_ID, INSTANCE_CUSTOM, VERTEX, NORMAL);
	v_place = VERTEX;
	v_up = mat3(MODEL_MATRIX) * NORMAL;
}

void fragment() {
	float chance = v_who.y;
	float grain = shape_noise(v_place.xz * 13.0 + v_place.y * 7.0 + chance * 50.0);
	float up = normalize(v_up).y;
	vec3 paint;
	float rough = 0.85;
	if (v_who.x < 14.0) {
		vec3 warm = mix(vec3(0.37, 0.305, 0.235), vec3(0.43, 0.325, 0.215), fract(chance * 7.3));
		vec3 cool = mix(vec3(0.285, 0.265, 0.235), vec3(0.395, 0.36, 0.305), fract(chance * 3.7));
		paint = mix(warm, cool, smoothstep(0.35, 0.75, chance));
		paint *= 0.80 + 0.34 * fract(chance * 13.1) + 0.14 * (grain - 0.5);
		float lichen = smoothstep(0.62, 0.72, grain * 0.6 + 0.4 * shape_noise(v_place.xz * 5.0 + chance * 9.0)) * smoothstep(0.4, 0.8, up);
		paint = mix(paint, vec3(0.46, 0.47, 0.30), lichen * 0.55 * step(0.45, fract(chance * 5.9)));
		// `v_spot.w`: how much the neighbours stand over the surface; negative on the edges.
		paint *= 1.0 + clamp(-v_spot.w * 0.9 - 0.10, -0.25, 0.35);
		rough = 0.78;
	} else if (v_who.x < 18.0) {
		paint = soil * (1.02 + 0.5 * chance) * (0.86 + 0.28 * grain) * (1.0 + clamp(-v_spot.w * 1.2, -0.3, 0.3));
		rough = 0.95;
	} else {
		float ribs = shape_noise(vec2(v_place.x * 5.0, v_place.z * 46.0) + chance * 30.0);
		paint = mix(vec3(0.235, 0.155, 0.105), vec3(0.43, 0.315, 0.215), ribs * 0.75 + 0.25 * chance);
	}
	float low = 1.0 - smoothstep(0.0, 0.13, v_spot.z);
	paint = mix(paint, soil, low * 0.55);
	ALBEDO = paint;
	ROUGHNESS = rough;
	SPECULAR = 0.3;
	AO = mix(0.5, 1.0, smoothstep(-0.02, 0.22, v_spot.z));
	AO_LIGHT_AFFECT = 0.35;
}
