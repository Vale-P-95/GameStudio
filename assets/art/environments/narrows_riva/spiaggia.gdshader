shader_type spatial;
// La sabbia del porto e il fondale: la stessa dell'angolo di marea, bagnata dall'ultima onda passata.
// Colore dei vertici: rosso = lontano dall'angolo (fino a 0,5), verde = umido, blu = ghiaia. Il fondale non ha tinte: arriva bianco.
#include "res://assets/art/shaders/harbour_waves.gdshaderinc"
uniform sampler2D macchie : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D sabbia_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sabbia_normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ghiaia_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ghiaia_normali : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

// 1 sotto l'ultima onda, poi sempre meno fino alla prossima: la sabbia si asciuga dietro di lei.
float onda(vec3 at) {
	if (at.y > sea_level + 1.2) {
		return 0.0;
	}
	vec4 here = sea_at(at.xz);
	float turns = turns_at(at.xz, here);
	float reach = sea_level + here.g * swell * group_at(at.xz, turns);
	float soaked = 1.0 - smoothstep(reach - 0.02, reach + 0.03, at.y);
	float damp = (1.0 - smoothstep(reach + 0.02, reach + 0.22, at.y)) * 0.45;
	return max(soaked * mix(1.0, 0.72, fract(turns)), damp);
}

void fragment() {
	vec3 fw = normalize(faccia);
	vec2 p = posto.xz;
	vec4 m1 = texture(macchie, p / 3.7);
	vec4 m2 = texture(macchie, p / 0.9);
	vec4 m3 = texture(macchie, p / 17.0);
	float fondale = step(0.999, COLOR.r);
	float umido = mix(COLOR.g, 0.30, fondale);
	float sassi = mix(COLOR.b, 0.0, fondale);
	float bagnato = clamp(max(umido + (m1.g - 0.5) * 0.35, onda(posto)), 0.0, 1.0);
	vec3 c = texture(sabbia_colore, p / 1.9).rgb * vec3(0.62, 0.66, 0.70) * mix(0.85, 1.12, m1.r) * mix(0.88, 1.10, m3.g);
	vec3 n = texture(sabbia_normali, p / 1.9).xyz;
	float gh = smoothstep(0.50, 0.68, sassi * 0.75 + m1.g * 0.50 + (m2.b - 0.5) * 0.35);
	c = mix(c, texture(ghiaia_colore, p / 1.3).rgb, gh);
	n = mix(n, texture(ghiaia_normali, p / 1.3).xyz, gh);
	vec2 s = (n.xy * 2.0 - 1.0) * 1.9;
	// lontano dall'angolo la sabbia aperta: più chiara all'asciutto, increspata dal vento a chiazze, con qualche guscio
	float aperta = min(COLOR.r * 2.0, 1.0) * (1.0 - fondale) * (1.0 - gh);
	float asciutta = aperta * (1.0 - smoothstep(0.15, 0.45, bagnato));
	float giro = (p.y * 0.94 + p.x * 0.34 + (m1.b - 0.5) * 0.55 + (m3.r - 0.5) * 2.2) * 6.2832 / 0.17;
	float nitide = 1.0 - smoothstep(0.9, 2.6, fwidth(giro));
	float increspa = aperta * smoothstep(0.32, 0.52, m3.b * 0.6 + m1.g * 0.4) * nitide;
	s.y -= cos(giro) * 0.62 * increspa;
	c *= 1.0 + 0.13 * sin(giro) * increspa;
	c *= mix(1.0, 1.32, asciutta);
	vec4 m4 = texture(macchie, p / 0.31);
	float gusci = aperta * smoothstep(0.90, 0.95, m4.r * 0.75 + m1.b * 0.35);
	c = mix(c, texture(ghiaia_colore, p / 0.47).rgb * 2.1, gusci);
	vec3 nw = normalize(fw + vec3(s.x, 0.0, -s.y));
	c *= mix(0.98, 0.34, smoothstep(0.18, 0.75, bagnato));
	float ruvido = mix(0.92, 0.36 + 0.18 * m2.b, smoothstep(0.25, 0.80, bagnato));
	// il velo d'acqua fa da specchio; sotto il mare no: l'acqua sopra ha già il suo
	float velo = smoothstep(0.58, 0.78, bagnato + (m2.g - 0.5) * 0.22) * smoothstep(0.75, 0.97, fw.y) * smoothstep(-0.25, 0.0, posto.y - sea_level);
	nw = normalize(mix(nw, fw, velo * 0.86));
	ALBEDO = c;
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ROUGHNESS = mix(ruvido, 0.09, velo);
	SPECULAR = 0.45;
	AO = n.z;
	AO_LIGHT_AFFECT = 0.3;
}
