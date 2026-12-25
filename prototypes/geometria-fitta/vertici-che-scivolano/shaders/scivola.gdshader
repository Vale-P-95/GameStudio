// PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
shader_type spatial;

#include "scivola.gdshaderinc"
#include "aspetto.gdshaderinc"

uniform bool mostra_livelli = false;

varying float quanto;

void vertex() {
	quanto = scivola(VERTEX, NORMAL, TANGENT, BINORMAL, UV, CUSTOM0, CUSTOM1, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	if (con_texture) {
		vec3 r = texture(orm, UV).rgb;
		ALBEDO = texture(colore, UV).rgb;
		NORMAL_MAP = texture(normale, UV).rgb;
		AO = r.r;
		ROUGHNESS = r.g;
	} else {
		ALBEDO = mix(scuro, chiaro, texture(grana, UV * vec2(3.0, 2.0) * ripeti).r);
		ROUGHNESS = ruvido;
	}
	if (mostra_livelli) {
		// facce piatte dei triangoli, e in arancio quanto stanno scivolando
		vec3 n = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
		NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
		NORMAL_MAP = vec3(0.5, 0.5, 1.0);
		ALBEDO = mix(vec3(0.45, 0.6, 0.75), vec3(1.0, 0.35, 0.05), quanto);
	}
}
