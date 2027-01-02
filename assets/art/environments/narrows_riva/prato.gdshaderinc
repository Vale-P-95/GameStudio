// La zolla del porto, usata dal prato e dalla sua terra che sale ai piedi di muri e rocce (orlo_terreno).
// battuto = sentiero, verde_qui = quanto e' verde, orlo = terra verso la roccia.
uniform sampler2D macchie : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D prato_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D prato_normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sentiero_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sentiero_normali : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

vec2 girato(vec2 p) {
	return vec2(p.x * 0.80 - p.y * 0.60, p.x * 0.60 + p.y * 0.80);
}

float chiaro(vec3 feltro) {
	return dot(feltro, vec3(0.33)) / 0.42;
}

// Le quattro letture che bastano a sapere quanto e' alto il feltro: la grana decide dove la terra resta e dove si vede
// sotto, i fili e i sassi chiari coprono per ultimi.
float grana(out vec4 m1, out vec4 m2, out vec3 feltro) {
	vec2 p = posto.xz;
	m1 = texture(macchie, p / 5.3);
	m2 = texture(macchie, p / 1.1 + 0.3);
	// lo stesso foglio due volte, girato e a un'altra misura: la ripetizione non si legge
	feltro = mix(texture(prato_colore, p / 1.7).rgb, texture(prato_colore, girato(p) / 2.6 + 0.4).rgb, smoothstep(0.35, 0.65, m1.g));
	return (m2.g - 0.5) * 0.9 + (m1.b - 0.5) * 0.5 + (0.5 - chiaro(feltro)) * 0.25;
}

// Le altre sei, con cio' che ha letto grana().
void zolla(float battuto, float verde_qui, float orlo, vec4 m1, vec4 m2, vec3 feltro, out vec3 colore, out vec3 nel_mondo, out float ombra) {
	vec2 p = posto.xz;
	vec2 g = girato(p);
	vec3 er = feltro;
	vec3 en = texture(prato_normali, p / 1.7).xyz;
	vec3 te = mix(texture(sentiero_colore, p / 1.9).rgb, texture(sentiero_colore, g / 3.1).rgb, smoothstep(0.4, 0.6, m1.b)) * vec3(0.72, 0.66, 0.58);
	vec3 tn = texture(sentiero_normali, p / 1.9).xyz;
	float chiara = chiaro(feltro);
	// ogni filo ha la sua eta': verdi in basso, paglia sopra, a macchie grandi e piccole
	float fili = texture(prato_colore, g / 0.93 + 0.7).g;
	float verde = clamp(verde_qui * 0.75 - 0.12 + (m1.r - 0.5) * 0.55 + (m2.b - 0.5) * 0.6, 0.0, 1.0);
	float vivo = smoothstep(0.62 - verde * 0.62, 0.80 - verde * 0.45, 1.0 - fili) * smoothstep(0.02, 0.35, verde);
	vec3 paglia = er * er * vec3(0.98, 0.84, 0.58) * 0.80 + er * vec3(0.10, 0.075, 0.035);
	vec3 erba = mix(vec3(0.050, 0.066, 0.020), vec3(0.120, 0.128, 0.042), clamp(chiara - 0.35, 0.0, 1.0)) * (0.6 + 0.7 * fili);
	er = mix(paglia, erba, vivo * 0.88);
	// aghi di pino caduti: un tappeto ruggine, a chiazze
	float aghi = smoothstep(0.45, 0.95, m1.a * 0.55 + m2.r * 0.45) * (1.0 - vivo * 0.7);
	er = mix(er, vec3(0.118, 0.070, 0.038) * mix(0.30, 1.5, clamp(chiara, 0.0, 1.2)), aghi * 0.62);
	// terra nuda fra le zolle, dove il feltro e' piu' basso
	float nuda = smoothstep(0.60, 0.74, m2.g * 0.55 + m1.b * 0.45 + (0.6 - chiara) * 0.35);
	float b = smoothstep(0.32, 0.68, battuto + orlo * 0.42 * m1.b + (m2.g - 0.5) * 0.55 + (0.5 - chiara) * 0.18);
	b = max(b, nuda * 0.85);
	te *= mix(vec3(1.0), vec3(0.62, 0.55, 0.47), nuda * (1.0 - battuto));
	vec3 n = mix(en, tn, b);
	vec2 s = (n.xy * 2.0 - 1.0) * mix(1.5, 1.2, b);
	colore = mix(er, te, b);
	nel_mondo = normalize(normalize(faccia) + vec3(s.x, 0.0, -s.y));
	ombra = n.z;
}
