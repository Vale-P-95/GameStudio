shader_type spatial;
// Il granito del molo vecchio: la pietra di superficie_porto con le fasce di una marea di due metri (D-141, da
// -1,47 a +0,67 m). Dall'alto: licheni, crosta nera dello spruzzo, velo verde, balani, pietra bruna sotto i fuchi.
// Le fasce stanno alle quote della marea intera, non del mare di adesso: con la bassa si scoprono.
#include "res://assets/art/environments/narrows_riva/riva_comune.gdshaderinc"
uniform sampler2D ca : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grana : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float chiaro = 1.0;
uniform float alta = 0.67; // l'alta viva e la bassa viva (m)
uniform float camminata = 2.6; // la quota del piano
uniform float bassa = -1.47;
const vec3 VERDE = vec3(0.060, 0.098, 0.014);
const vec3 BRUNO = vec3(0.046, 0.040, 0.019);

varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 fw = normalize(faccia);
	vec4 c = texture(ca, UV);
	vec4 t = texture(nr, UV);
	vec2 n = (t.xy * 2.0 - 1.0) * 0.75;
	float vicino = 0.45 * (1.0 - smoothstep(5.0, 11.0, -VERTEX.z));
	if (vicino > 0.0) {
		vec3 g = texture(grana, UV * 6.0).xyz;
		c.rgb *= 1.0 + (g.b - 0.5) * vicino * 1.3;
		n += (g.xy * 2.0 - 1.0) * vicino;
	}
	vec3 nv = normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL);
	vec4 m = macchia(posto, fw, 2.9);
	vec4 m2 = macchia(posto + 0.25, fw, 0.83);
	// la foto ha grani neri larghi un dito: qui si leggono come buchi, si ammorbidiscono
	float grigio = dot(c.rgb, vec3(0.333));
	c.rgb = mix(c.rgb, c.rgb * (0.22 / max(grigio, 0.03)), 0.45);
	c.rgb = mix(c.rgb, vec3(dot(c.rgb, vec3(0.30, 0.55, 0.15))) * vec3(1.04, 1.0, 0.94), 0.35);
	vec3 pietra = c.rgb * COLOR.rgb * chiaro * (0.84 + 0.32 * m.g);
	Riva s = Riva(pietra, normalize((INV_VIEW_MATRIX * vec4(nv, 0.0)).xyz), t.b, t.a, 0.4);
	marea(s, posto, fw, 1.0);
	// sopra l'alta viva lo spruzzo scurisce, ma la pietra si riconosce
	s.colore = mix(s.colore, max(s.colore, pietra * 0.72), smoothstep(alta, alta + 0.75, posto.y + (m.r - 0.5) * 0.5));
	// dove si cammina i licheni non attecchiscono: le scarpe e le slitte tengono la pietra pulita
	float piedi = smoothstep(0.80, 0.95, fw.y) * smoothstep(camminata + 0.10, camminata + 0.03, posto.y) * smoothstep(alta, alta + 0.3, posto.y);
	s.colore = mix(s.colore, pietra * (0.95 + 0.25 * m2.g), piedi * (0.72 + 0.28 * smoothstep(0.35, 0.55, m.b)));
	s.ruvido = mix(s.ruvido, t.b * 0.88, piedi);

	// dentro la marea, sotto l'orlo che disegna marea(): quanto si e' scesi, da 0 (alta) a 1 (bassa)
	float giu = (alta - posto.y + (m.r - 0.5) * 0.40 + (m2.g - 0.5) * 0.16) / (alta - bassa);
	float fine = m2.b * 0.6 + m.b * 0.4;
	if (giu > 0.0) {
		float velo_verde = smoothstep(0.06, 0.20, giu) * smoothstep(0.62, 0.36, giu) * smoothstep(0.34, 0.60, m.r * 0.5 + m2.r * 0.3 + fine * 0.25);
		// fili d'alga stesi dall'acqua che scende
		float fili = macchia(vec3(posto.x * 7.0, posto.y * 0.8, posto.z * 7.0), fw, 0.9).g;
		s.colore = mix(s.colore, VERDE * (0.45 + 1.1 * fili), velo_verde * (0.55 + 0.40 * fili));
		s.ruvido = mix(s.ruvido, 0.30 + 0.3 * fili, velo_verde);
		float guscio = smoothstep(0.26, 0.42, giu) * smoothstep(0.98, 0.70, giu) * smoothstep(0.40, 0.62, m.b * 0.45 + m2.g * 0.35 + fine * 0.25) * (1.0 - velo_verde * 0.7);
		if (guscio > 0.03) {
			vec4 b;
			vec3 r;
			float o;
			stendi(balani_colore, balani_normali, posto, fw, 0.42, b, r, o);
			float orlo = 0.10 + min(fwidth(b.a) * 1.2, 0.45);
			float q = smoothstep(1.0 - guscio - orlo, 1.0 - guscio + orlo, b.a) * step(0.12, b.a);
			s.colore = mix(s.colore, b.rgb * 0.50, q * 0.9);
			s.normale = normalize(mix(s.normale, fw, q * 0.5) + r * q);
			s.ruvido = mix(s.ruvido, 0.70, q);
			s.ombra *= mix(1.0, o, q);
		}
		float bruno = smoothstep(0.55, 0.95, giu) * (0.55 + 0.45 * fine);
		s.colore = mix(s.colore, BRUNO * (0.6 + fine), bruno * 0.72);
		s.ruvido = mix(s.ruvido, 0.28 + 0.3 * fine, bruno);
	}
	ALBEDO = s.colore;
	NORMAL = normalize((VIEW_MATRIX * vec4(s.normale, 0.0)).xyz);
	ROUGHNESS = s.ruvido;
	SPECULAR = mix(s.lucido, 0.22, smoothstep(0.15, 0.4, giu));
	AO = s.ombra;
	AO_LIGHT_AFFECT = 0.4;
}
