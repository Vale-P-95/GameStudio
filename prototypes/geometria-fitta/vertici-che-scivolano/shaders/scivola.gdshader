shader_type spatial;

#include "scivola.gdshaderinc"

uniform sampler2D grana : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float ripeti = 14.0;
uniform vec3 scuro : source_color = vec3(0.30, 0.29, 0.28);
uniform vec3 chiaro : source_color = vec3(0.62, 0.59, 0.54);
uniform float ruvido = 0.85;
uniform bool mostra_livelli = false;

varying float quanto;

void vertex() {
	quanto = scivola(VERTEX, NORMAL, UV, CUSTOM0, CUSTOM1, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	float g = texture(grana, UV * vec2(3.0, 2.0) * ripeti).r;
	ALBEDO = mix(scuro, chiaro, g);
	ROUGHNESS = ruvido;
	if (mostra_livelli) {
		// facce piatte dei triangoli, e in arancio quanto stanno scivolando
		vec3 n = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
		NORMAL = dot(n, VIEW) < 0.0 ? -n : n;
		ALBEDO = mix(vec3(0.45, 0.6, 0.75), vec3(1.0, 0.35, 0.05), quanto);
	}
}
