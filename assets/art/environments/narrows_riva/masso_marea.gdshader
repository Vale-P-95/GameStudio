shader_type spatial;
// Masso scansionato: colore e rilievo della scansione, grana fine della pietra del porto, fasce della marea.
#include "res://assets/art/environments/narrows_riva/riva_comune.gdshaderinc"
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grana : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grana_normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float chiaro = 0.60;
uniform float forza_marea : hint_range(0.0, 1.0) = 1.0;
uniform bool tinta_nei_vertici = false;
uniform float grana_metri = 0.7;
uniform float forza_grana = 0.35;
uniform vec2 pendenza = vec2(0.0); // quanto salgono gli strati della grana verso est e verso il mare
varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 fw = normalize(faccia);
	vec4 g;
	vec3 r;
	float o;
	stendi(grana, grana_normali, posto + vec3(0.0, dot(pendenza, posto.xz), 0.0), fw, grana_metri, g, r, o);
	vec3 c;
	vec3 nw;
	float ombra = 1.0;
	if (tinta_nei_vertici) {
		// un ciottolo e' troppo semplice per il foglio della scansione: solo grana e tinta
		c = g.rgb * COLOR.rgb * chiaro * 1.25;
		nw = normalize(fw + r * forza_grana);
	} else {
		vec3 t = texture(normali, UV).xyz;
		vec2 n = (t.xy * 2.0 - 1.0) * 1.15;
		vec3 nv = normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL);
		c = texture(colore, UV).rgb * chiaro * mix(1.0, dot(g.rgb, vec3(0.45, 0.45, 0.1)) / 0.262, 0.55);
		nw = normalize((INV_VIEW_MATRIX * vec4(nv, 0.0)).xyz + r * 0.55);
		ombra = t.z;
	}
	Riva s = Riva(c, nw, 0.86, ombra, 0.4);
	marea(s, posto, fw, forza_marea);
	// il piede sta nella sabbia bagnata: si scurisce e raccoglie ombra
	float piede = smoothstep(0.16, 0.0, posto.y + 0.02);
	s.colore *= 1.0 - 0.35 * piede;
	s.ruvido = mix(s.ruvido, 0.35, piede * 0.8);
	ALBEDO = s.colore;
	NORMAL = normalize((VIEW_MATRIX * vec4(s.normale, 0.0)).xyz);
	ROUGHNESS = s.ruvido;
	SPECULAR = s.lucido;
	AO = s.ombra;
	AO_LIGHT_AFFECT = 0.45;
}
