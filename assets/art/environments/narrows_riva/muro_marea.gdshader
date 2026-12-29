shader_type spatial;
// Pietra tagliata della banchina con le fasce della marea.
#include "res://assets/art/environments/narrows_riva/riva_comune.gdshaderinc"
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normali : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 o = texture(orm, UV).xyz;
	vec2 n = (texture(normali, UV).xy * 2.0 - 1.0) * 1.1;
	vec3 nv = normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL);
	Riva s = Riva(texture(colore, UV).rgb * COLOR.rgb * 0.86, (INV_VIEW_MATRIX * vec4(nv, 0.0)).xyz, o.g, o.r, 0.4);
	marea(s, posto, normalize(faccia), 1.0);
	ALBEDO = s.colore;
	NORMAL = normalize((VIEW_MATRIX * vec4(s.normale, 0.0)).xyz);
	ROUGHNESS = s.ruvido;
	SPECULAR = s.lucido;
	AO = s.ombra;
	AO_LIGHT_AFFECT = 0.45;
}
