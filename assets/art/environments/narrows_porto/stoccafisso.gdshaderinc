// Il pesce seccato appeso: rigido, dondola dal traverso con il vento, tutto dalla stessa parte.
#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/wren_veil.gdshaderinc"
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normali : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm : filter_linear_mipmap_anisotropic, repeat_enable;
// la quota del traverso: li' sta fermo
uniform float appeso = 20.76;
uniform float oscilla = 0.075;

varying vec3 posto;

void vertex() {
	vec3 mondo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float giu = clamp(appeso - mondo.y, 0.0, 1.0);
	// una coppia si muove insieme: la fase cambia lungo il traverso, non dentro il pesce
	vec3 spinta = wind_offset(vec3(floor(mondo.x * 0.5) * 2.0, 0.0, floor(mondo.z * 0.5) * 2.0), mondo, giu, oscilla, TIME);
	spinta.xz -= vec2(sin(TIME * 9.0 + dot(mondo, vec3(4.1, 3.3, 5.7)))) * vec2(1.0, -1.0) * oscilla * 0.10 * wind_field.z * giu;
	VERTEX += (inverse(MODEL_MATRIX) * vec4(spinta, 0.0)).xyz;
	posto = mondo + spinta;
}

void fragment() {
	// dove copre Wren il pesce pieno lascia il posto al suo velo, che svanisce; l'ombra resta
	float velo = veil_over_wren(posto);
#ifdef VELO
	if (velo <= 0.0) {
		discard;
	}
	ALPHA = 1.0 - velo;
#else
	if (!IN_SHADOW_PASS && velo > 0.0) {
		discard;
	}
#endif
	vec3 c = texture(colore, UV).rgb * COLOR.rgb;
	vec3 o = texture(orm, UV).rgb;
	ALBEDO = c;
	NORMAL_MAP = texture(normali, UV).xyz;
	NORMAL_MAP_DEPTH = 1.1;
	ROUGHNESS = o.g;
	SPECULAR = 0.35;
	AO = o.r;
	AO_LIGHT_AFFECT = 0.3;
	// sottile e secco: contro sole la carne si accende
	BACKLIGHT = c * vec3(0.55, 0.40, 0.24);
}
