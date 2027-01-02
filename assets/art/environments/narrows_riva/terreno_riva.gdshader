shader_type spatial;
// Sabbia bagnata e banco di roccia. Colore dei vertici: rosso = roccia, verde = bagnato.
#include "res://assets/art/environments/narrows_riva/riva_comune.gdshaderinc"
uniform sampler2D sabbia_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sabbia_normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ghiaia_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ghiaia_normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roccia_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roccia_normali : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 fw = normalize(faccia);
	vec2 p = posto.xz;
	vec4 m1 = texture(macchie, p / 3.7);
	vec4 m2 = texture(macchie, p / 0.9);
	float bagnato = clamp(COLOR.g + (m1.g - 0.5) * 0.35, 0.0, 1.0);
	vec3 sab = texture(sabbia_colore, p / 1.9).rgb * (// asciutta e' chiara come la spiaggia, bagnata e' scura
		mix(vec3(2.10, 2.20, 2.70), vec3(0.62, 0.66, 0.70), smoothstep(0.27, 0.52, bagnato))) * mix(0.85, 1.12, m1.r);
	vec3 sn = texture(sabbia_normali, p / 1.9).xyz;
	// ghiaietta e gusci triti: a chiazze, più fitta ai piedi delle pietre (blu dei vertici)
	float gh = smoothstep(0.50, 0.68, COLOR.b * 0.75 + m1.g * 0.50 + (m2.b - 0.5) * 0.35);
	sab = mix(sab, texture(ghiaia_colore, p / 1.3).rgb, gh);
	sn = mix(sn, texture(ghiaia_normali, p / 1.3).xyz, gh);
	vec3 roc = texture(roccia_colore, p / 2.3).rgb;
	vec3 rn = texture(roccia_normali, p / 2.3).xyz;
	vec3 rn2 = texture(roccia_normali, p / 0.61 + 0.5).xyz;
	roc *= mix(0.62, 1.0, m1.b) * vec3(1.25, 1.10, 0.94);
	// il confine segue le cavità: la sabbia resta nelle fessure
	float r = smoothstep(0.38, 0.62, COLOR.r + (dot(roc, vec3(0.33)) - 0.2) * 0.8 + (m2.g - 0.5) * 0.35);
	vec3 c = mix(sab, roc, r);
	vec2 n2 = mix((sn.xy * 2.0 - 1.0) * 1.9, (rn.xy * 2.0 - 1.0) * 1.7 + (rn2.xy * 2.0 - 1.0) * 0.35, r);
	vec3 nw = normalize(fw + vec3(n2.x, 0.0, -n2.y));
	// sulla roccia bassa: pellicola scura e verdastra, chiazze di balani
	float film = r * smoothstep(0.35, 0.75, m1.r * 0.5 + m2.g * 0.55);
	c = mix(c, c * vec3(0.50, 0.48, 0.34), film * 0.75);
	float folti = r * smoothstep(0.62, 0.9, m1.g * 0.6 + m1.b * 0.5) * 0.35;
	float ruvido = mix(0.92, 0.80, r);
	// piena d'acqua la sabbia diventa scura, poi un velo la copre, riempie la grana e fa da specchio
	c *= mix(0.98, 0.34, smoothstep(0.18, 0.75, bagnato));
	ruvido = mix(ruvido, 0.36 + 0.18 * m2.b, smoothstep(0.25, 0.80, bagnato));
	float velo = smoothstep(0.58, 0.78, bagnato + (m2.g - 0.5) * 0.22) * mix(1.0, 0.55, r) * smoothstep(0.75, 0.97, fw.y);
	nw = normalize(mix(nw, fw, velo * 0.86));
	ruvido = mix(ruvido, 0.09, velo);
	float ombra = mix(sn.z, rn.z * mix(0.7, 1.0, rn2.z), r);
	if (folti > 0.03) {
		vec4 b; vec3 q; float o;
		stendi(balani_colore, balani_normali, posto, fw, 0.42, b, q, o);
		float ci = smoothstep(1.0 - folti - 0.05, 1.0 - folti + 0.05, b.a) * step(0.12, b.a);
		c = mix(c, b.rgb * 1.05, ci);
		nw = normalize(nw + q * ci);
		ruvido = mix(ruvido, 0.6, ci);
		ombra *= mix(1.0, o, ci);
	}
	float sott = 1.0 - COLOR.a; // sotto l'acqua della pozza: niente luccichio del fondo, un velo d'alga
	c = mix(c, c * vec3(0.62, 0.60, 0.44), sott);
	ruvido = mix(ruvido, 1.0, sott);
	SPECULAR = 0.45 * (1.0 - sott);
	ALBEDO = c;
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ROUGHNESS = ruvido;
	AO = ombra;
	AO_LIGHT_AFFECT = 0.3;
}
