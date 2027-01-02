shader_type spatial;
// Zolla corta di scogliera e terra battuta. Colore dei vertici: rosso = battuto, verde = quanto è verde, blu = orlo verso la roccia.
#include "res://assets/art/environments/narrows_riva/prato.gdshaderinc"

void fragment() {
	vec4 m1, m2;
	vec3 feltro, colore, nel_mondo;
	float ombra;
	grana(m1, m2, feltro);
	zolla(COLOR.r, COLOR.g, COLOR.b, m1, m2, feltro, colore, nel_mondo, ombra);
	ALBEDO = colore;
	NORMAL = normalize((VIEW_MATRIX * vec4(nel_mondo, 0.0)).xyz);
	ROUGHNESS = 0.94;
	SPECULAR = 0.3;
	AO = ombra;
	AO_LIGHT_AFFECT = 0.35;
}
