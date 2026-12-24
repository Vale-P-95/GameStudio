// PROTOTYPE - NOT FOR PRODUCTION
// Materiale di prova "libro illustrato": colore dai vertici, sole lambertiano morbido,
// ombra = minimo tra l'ombra di Godot (vicina) e la mappa d'orizzonte (lontana).
shader_type spatial;
render_mode cull_back;

#include "res://horizon_shadow.gdshaderinc"

uniform float self_skip = 0.0;      // m: salta l'auto-ombra nella mappa
uniform float detail = 0.12;        // macchie di colore dipinte
uniform bool mask_view = false;     // prova: bianco = al sole, nero = in ombra

varying vec3 world_pos;
varying float hs_value;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float blot = sin(world_pos.x * 0.37 + sin(world_pos.z * 0.21) * 2.0) * sin(world_pos.z * 0.29);
	ALBEDO = mask_view ? vec3(1.0) : COLOR.rgb * (1.0 + blot * detail);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	hs_value = hs_lit(world_pos, self_skip, length(VERTEX));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float lambert = clamp(dot(NORMAL, LIGHT) * 0.8 + 0.2, 0.0, 1.0);
		float shade = min(ATTENUATION, hs_value);
		if (mask_view) {
			DIFFUSE_LIGHT += vec3(shade);
		} else {
			DIFFUSE_LIGHT += lambert * shade * LIGHT_COLOR / PI;
		}
	}
}
