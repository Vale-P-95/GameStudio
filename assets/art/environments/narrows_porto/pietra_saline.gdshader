shader_type spatial;
// La pietra delle saline: roccia viva o granito, con le fasce della marea in basso e la crosta di sale attorno alle vasche.
// Nessuna immagine sua: il sale si decide dal posto nel mondo (quanto sono vicine le vasche) e dalle macchie comuni del porto.
// Alfa dei vertici: 1 pietra, 0 conca dove l'acqua asciugandosi ha lasciato il sale.
#include "res://assets/art/environments/narrows_riva/riva_comune.gdshaderinc"
uniform sampler2D ca : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grana : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
// La roccia non ha un verso suo: le immagini si stendono dai tre lati, ogni tanti metri. Zero: si usano le UV.
uniform float stesa = 0.0;
uniform float chiaro = 1.0;
uniform float alta = 0.67; // l'alta viva e la bassa viva (m)
uniform float bassa = -1.47;
// Da qui in su, in piano, si cammina: le scarpe tengono via lo sporco dello spruzzo.
uniform float calpestio = 0.85;
// Le vasche, da un angolo all'altro (x, z): salt_pans.gd le prende dai dati.
uniform vec4 vasche[4];
uniform float sale_quanto : hint_range(0.0, 1.5) = 1.0;
// Quanto la pietra tende al grigio: la roccia viva del porto e' piu' bruna di quella lavata dal mare.
// Il sale che l'umido porta su per i muri: da quale quota (m) e fin dove (m). Con 0 non sale.
uniform vec2 risale = vec2(0.0);
uniform float grigia : hint_range(0.0, 1.0) = 0.0;
uniform float crepe : hint_range(0.0, 1.0) = 0.0;
const vec3 VERDE = vec3(0.058, 0.076, 0.020);
const vec3 BRUNO = vec3(0.046, 0.040, 0.019);
const vec3 SALE = vec3(0.74, 0.725, 0.69);

varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

// Quanto manca all'orlo della vasca piu' vicina: negativo dentro.
float dalle_vasche(vec2 p) {
	float d = 1e3;
	for (int i = 0; i < 4; i++) {
		vec2 q = abs(p - (vasche[i].xy + vasche[i].zw) * 0.5) - (vasche[i].zw - vasche[i].xy) * 0.5;
		d = min(d, length(max(q, 0.0)) + min(max(q.x, q.y), 0.0));
	}
	return d;
}

void fragment() {
	vec3 fw = normalize(faccia);
	vec4 m = macchia(posto, fw, 2.9);
	vec4 m2 = macchia(posto + 0.25, fw, 0.83);
	vec4 c;
	vec3 nw;
	float ruvido;
	float ombra;
	float vicino = 0.45 * (1.0 - smoothstep(5.0, 11.0, -VERTEX.z));
	if (stesa > 0.0) {
		vec3 r;
		stendi(ca, nr, posto, fw, stesa, c, r, ruvido);
		// un secondo passo piu' largo rompe la ripetizione
		vec4 c2;
		vec3 r2;
		float u2;
		stendi(ca, nr, posto.zyx + 3.7, fw.zyx, stesa * 2.3, c2, r2, u2);
		float q = smoothstep(0.35, 0.65, m.r);
		c = mix(c, c2, q);
		nw = normalize(fw + mix(r, r2.zyx, q) * 0.9);
		ombra = smoothstep(0.05, 0.45, c.a);
		c.rgb = mix(c.rgb, vec3(dot(c.rgb, vec3(0.30, 0.55, 0.15))) * vec3(1.05, 1.0, 0.92), grigia);
	} else {
		c = texture(ca, UV);
		vec4 t = texture(nr, UV);
		vec2 n = (t.xy * 2.0 - 1.0) * 0.75;
		if (vicino > 0.0) {
			vec3 g = texture(grana, UV * 6.0).xyz;
			c.rgb *= 1.0 + (g.b - 0.5) * vicino * 1.3;
			n += (g.xy * 2.0 - 1.0) * vicino;
		}
		nw = normalize((INV_VIEW_MATRIX * vec4(normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL), 0.0)).xyz);
		float grigio = dot(c.rgb, vec3(0.333));
		c.rgb = mix(c.rgb, c.rgb * (0.22 / max(grigio, 0.03)), 0.45);
		c.rgb = mix(c.rgb, vec3(dot(c.rgb, vec3(0.30, 0.55, 0.15))) * vec3(1.04, 1.0, 0.94), 0.35);
		ruvido = t.b;
		ombra = t.a;
	}
	// le crepe lunghe della roccia: dove due macchie larghe si toccano
	vec4 larga = macchia(posto + vec3(1.7, 0.0, 0.9), fw, 9.0);
	float crepa = crepe * smoothstep(0.022, 0.004, min(abs(larga.r - 0.5), abs(larga.g - 0.42)) + (m2.b - 0.5) * 0.012) * smoothstep(40.0, 12.0, -VERTEX.z);
	c.rgb *= 1.0 - 0.62 * crepa;
	c.rgb *= 0.86 + 0.28 * larga.b;
	vec3 pietra = c.rgb * COLOR.rgb * chiaro * (0.84 + 0.32 * m.g);
	Riva s = Riva(pietra, nw, ruvido, ombra, 0.4);
	marea(s, posto, fw, 1.0);
	float giu = (alta - posto.y + (m.r - 0.5) * 0.40 + (m2.g - 0.5) * 0.16) / (alta - bassa);
	float fine = m2.b * 0.6 + m.b * 0.4;
	if (giu > 0.0) {
		float velo_verde = smoothstep(0.06, 0.20, giu) * smoothstep(0.62, 0.36, giu) * smoothstep(0.34, 0.60, m.r * 0.5 + m2.r * 0.3 + fine * 0.25);
		s.colore = mix(s.colore, VERDE * (0.5 + 0.9 * fine), velo_verde * 0.7);
		s.ruvido = mix(s.ruvido, 0.35 + 0.3 * fine, velo_verde);
		float bruno = smoothstep(0.55, 0.95, giu) * (0.55 + 0.45 * fine);
		s.colore = mix(s.colore, BRUNO * (0.6 + fine), bruno * 0.72);
		s.ruvido = mix(s.ruvido, 0.28 + 0.3 * fine, bruno);
	}
	// la fascia nera dello spruzzo si ferma dove si lavora; in alto e in piano la pietra e' pulita
	s.colore = mix(s.colore, max(s.colore, pietra * 0.72), smoothstep(alta, alta + 0.45, posto.y + (m.r - 0.5) * 0.4));
	float d = dalle_vasche(posto.xz);
	float piedi = smoothstep(calpestio - 0.12, calpestio, posto.y) * smoothstep(0.75, 0.92, fw.y) * mix(0.55 + 0.45 * smoothstep(0.35, 0.55, m.b), 1.0, smoothstep(3.0, 0.5, d));
	s.colore = mix(s.colore, pietra * (0.92 + 0.28 * m2.g), piedi);
	s.normale = normalize(mix(s.normale, nw, piedi));
	s.ruvido = mix(s.ruvido, ruvido * 0.92, piedi);

	// il sale: fitto sugli orli delle vasche, poi a chiazze, e nelle conche della roccia
	float cavo = clamp((0.55 - ombra) * 1.3, 0.0, 1.0);
	float attorno = smoothstep(1.5, 0.1, d) * 0.16 * step(0.0, d) + smoothstep(0.34, 0.0, abs(d)) * 0.34;
	float conca = 1.0 - COLOR.a;
	// attorno alla conca resta un anello, dove l'acqua si e' ritirata
	float orlo_conca = smoothstep(0.10, 0.38, conca) * smoothstep(0.85, 0.50, conca);
	float fessura = max(cavo, crepa) * smoothstep(4.0, 0.5, d);
	float quanto = (attorno + orlo_conca * (0.16 + 0.22 * smoothstep(0.38, 0.62, larga.g)) + fessura * 0.34) * sale_quanto * smoothstep(alta + 0.08, alta + 0.32, posto.y);
	if (risale.y > 0.0) {
		float umido = smoothstep(risale.y, 0.0, posto.y - risale.x + (larga.g - 0.5) * 1.2 + (m.b - 0.5) * 0.4);
		quanto += (0.38 * umido * umido + 0.10 * umido * cavo) * (1.0 - smoothstep(0.6, 0.9, fw.y)) * sale_quanto;
	}
	quanto *= 1.0 - smoothstep(-0.10, -0.30, d); // sul fondo, sott'acqua, il sale si scioglie
	float trama = m2.g * 0.45 + fine * 0.30 + m.r * 0.40;
	float crosta = smoothstep(0.90 - quanto, 1.02 - quanto, trama);
	if (crosta > 0.01) {
		vec4 g1 = macchia(posto * 1.0 + 0.5, fw, 0.16);
		vec4 g2 = macchia(posto + 0.5 + vec3(0.004, 0.004, -0.004), fw, 0.16);
		s.colore = mix(s.colore, SALE * (0.80 + 0.34 * g1.g), crosta * 0.93);
		vec3 gonfio = normalize(fw + vec3(1.0, 1.0, -1.0) * (g1.g - g2.g) * 2.2 * vicino * 2.0);
		s.normale = normalize(mix(s.normale, gonfio, crosta * 0.75));
		s.ruvido = mix(s.ruvido, 0.72, crosta);
		s.lucido = mix(s.lucido, 0.5, crosta);
		s.ombra = mix(s.ombra, 1.0, crosta * 0.7);
	}
	// in fondo alle conche resta un dito d'acqua
	float acqua = smoothstep(0.80, 0.95, conca) * smoothstep(0.9, 0.98, fw.y);
	s.colore *= 1.0 - 0.45 * acqua;
	s.normale = normalize(mix(s.normale, vec3(0.0, 1.0, 0.0), acqua * 0.95));
	s.ruvido = mix(s.ruvido, 0.07, acqua);

	ALBEDO = s.colore;
	NORMAL = normalize((VIEW_MATRIX * vec4(s.normale, 0.0)).xyz);
	ROUGHNESS = s.ruvido;
	SPECULAR = mix(s.lucido, 0.22, smoothstep(0.15, 0.4, giu));
	AO = s.ombra;
	AO_LIGHT_AFFECT = 0.4;
}
