// Foglie, fiori e muschio dei muri. Vertici: rosso = meta' del tono, verde = quanto la muove il vento,
// blu = eta' (0 fresca, 1 secca), alfa = luce che arriva (0 in fondo al cespo).
#include "res://assets/art/shaders/wind.gdshaderinc"
#ifndef BORDI_SFUMATI
#ifndef AGHI
#ifndef INTERE
// I pini sono pochi: li segue LevelBlend, uno a uno.
#define PASSA
#include "res://assets/art/environments/narrows_riva/passaggio.gdshaderinc"
#endif
#endif
#endif
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normali : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 secca : source_color = vec3(0.50, 0.34, 0.18);
uniform float oscilla = 0.014;
uniform float lucida = 0.32;
// quanto il ritaglio si allarga da lontano: poco per aghi e spine, che altrimenti diventano una paletta piena
uniform float infittisce = 0.10;
// Con FSR 2 il motore legge gia' da solo le immagini piu' fini: li' vale 0, altrimenti 1 (ShorePlants).
global uniform float leaf_sharpness;
#ifdef OROLOGIO
// l'orologio dell'acqua, che HarbourSea porta avanti
global uniform float water_time;
#endif
#ifdef AGHI
// Fra gli opachi la luce diffusa del cielo sugli aghi passa anche per l'occlusione calcolata sullo schermo, che conta ogni
// fessura della chioma e la scurisce di quasi meta'. Queste due la riportano al tono che aveva fra i trasparenti, misurato
// sulle immagini della pineta: quanto si schiarisce il cielo, e quanto il sole.
uniform float cielo = 1.2;
uniform float sole = 1.0;
varying float riparo;
#endif

// Chi include questo file chiede world_vertex_coords: i vertici arrivano gia' nel mondo, e la spinta del vento si somma senza
// riportarla nel modello con una matrice inversa per ogni vertice.
void vertex() {
#ifdef PASSA
	presenza = passaggio(NODE_POSITION_WORLD, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
#endif
#ifdef FERME
	// Pendono come col vento fermo a un istante: senza TIME il motore le disegna una volta sola, e da qui lo scarto e' un punto.
	const float ora = 0.0;
#elif defined(OROLOGIO)
	// Con TIME il motore calcola due volte ogni vertice, per dire a FSR 2 di quanto si e' mosso: qui e' meno di un quinto di
	// punto a fotogramma, e non si vede.
	float ora = water_time;
#else
	float ora = TIME;
#endif
	VERTEX += wind_offset(NODE_POSITION_WORLD, VERTEX, COLOR.g, oscilla, ora);
}

void fragment() {
	float nitida = -0.7 * leaf_sharpness;
	vec4 c = texture(colore, UV, nitida);
	// da lontano il ritaglio si assottiglia: si compensa con il livello di mipmap
	vec2 px = UV * vec2(textureSize(colore, 0));
	float liv = max(nitida + 0.5 * log2(max(dot(dFdx(px), dFdx(px)), dot(dFdy(px), dFdy(px)))), 0.0);
#ifdef LISCE
	// Dal secondo livello il rilievo della foglia e' piu' piccolo di un punto: resta la luce che l'attraversa, letta sgranata.
	float passa = textureLod(normali, UV, max(liv, 4.0)).z;
#else
	vec3 t = texture(normali, UV, -0.4 * leaf_sharpness).xyz;
	vec2 n = t.xy * 2.0 - 1.0;
	NORMAL = normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL);
	float passa = t.z;
#endif
	ALPHA_SCISSOR_THRESHOLD = 0.5;
#ifdef BORDI_SFUMATI
	// i bordi prendono i campioni parziali dell'antialias: gli aghi contro il cielo sfumano invece di scalettare
	ALPHA = clamp(c.a * (1.0 + liv * infittisce), 0.0, 1.0);
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = px;
#else
	ALPHA = clamp((c.a * (1.0 + liv * infittisce) - 0.5) / max(fwidth(c.a), 0.0001) + 0.5, 0.0, 1.0);
#endif
#ifdef PASSA
	// Dopo l'ultima lettura: un punto tolto prima guasterebbe le derivate di quelli accanto.
	if (manca(FRAGCOORD.xy)) {
		discard;
	}
#endif
	float fondo = mix(0.22, 1.0, COLOR.a);
	vec3 tinta = mix(c.rgb, secca * dot(c.rgb, vec3(0.7, 1.3, 0.7)) * 3.2, COLOR.b) * COLOR.r * 2.0 * fondo;
	ALBEDO = tinta;
	// le foglioline della felce marina sono spesse e lucide come cuoio bagnato
	bool felce = UV.x < 0.375 && UV.y > 0.25 && UV.y < 0.44;
	ROUGHNESS = felce ? 0.24 : 0.44;
	// i petali sono di velluto: senza riflesso il cielo non li tinge di lilla
	float petalo = smoothstep(1.4, 2.0, c.r / max(c.g, 0.001)) * step(0.1, c.r);
	ROUGHNESS = mix(ROUGHNESS, 0.95, petalo);
	SPECULAR = lucida * fondo * (1.0 - 0.9 * petalo);
	BACKLIGHT = tinta * passa * 0.70 * (1.0 - 0.6 * COLOR.b);
	AO = fondo;
#ifdef AGHI
	ALBEDO *= cielo;
	riparo = mix(1.0, fondo, 0.45);
#else
	AO_LIGHT_AFFECT = 0.45;
#endif
}

#ifdef AGHI
float schlick(float u) {
	float m = 1.0 - u;
	return m * m * m * m * m;
}

// La luce di Godot (Burley, GGX e controluce), senza lo schiarimento dato al cielo.
void light() {
	vec3 h = normalize(VIEW + LIGHT);
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float nv = max(dot(NORMAL, VIEW), 0.0001);
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float lh = clamp(dot(LIGHT, h), 0.0, 1.0);
	float f90 = 2.0 * lh * lh * ROUGHNESS - 0.5;
	float diffusa = (1.0 + f90 * schlick(nv)) * (1.0 + f90 * schlick(nl)) * nl / PI;
	vec3 arriva = LIGHT_COLOR * ATTENUATION * riparo * sole;
	DIFFUSE_LIGHT += arriva * (diffusa + (1.0 / PI - diffusa) * BACKLIGHT) / cielo;
	float a = ROUGHNESS * ROUGHNESS;
	float q = (nh * a - nh) * nh + 1.0;
	float d = a * a / (PI * q * q);
	float g = 0.5 / mix(2.0 * nl * nv, nl + nv, a);
	float f0 = 0.16 * lucida * lucida;
	SPECULAR_LIGHT += arriva * nl * d * g * (f0 + (clamp(f0 * 16.5, 0.0, 1.0) - f0) * schlick(lh)) * SPECULAR_AMOUNT;
}
#endif
