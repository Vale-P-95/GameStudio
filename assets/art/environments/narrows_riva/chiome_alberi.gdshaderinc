// Chiome piene degli alberi del porto (corbezzolo, leccio, Hawserwood). Vertici: rosso = meta' del tono, verde = quanto le
// muove il vento, blu = eta' (Hawserwood: a quanto vento la foglia si gira), alfa = luce che arriva (0 nel cuore).
// Il taglio e' netto e senza trasparenza: le foglie entrano nella passata di sola profondita' e ognuna si colora una volta.
#include "res://assets/art/shaders/wind.gdshaderinc"
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
#ifndef LONTANO
uniform sampler2D normali : filter_linear_mipmap_anisotropic, repeat_disable;
#endif
uniform vec3 secca : source_color = vec3(0.55, 0.36, 0.12);
uniform float oscilla = 0.09;
uniform float lucida = 0.28;
uniform float ruvida = 0.42;
// Con FSR 2 il motore legge gia' da solo le immagini piu' fini: li' vale 0, altrimenti 1 (ShorePlants).
global uniform float leaf_sharpness;
#ifdef DUE_FACCE
uniform vec3 rame : source_color = vec3(0.68, 0.36, 0.20);
// di quanto il rame copre l'argento con la brezza ferma: poco, quel tanto che lo fa indovinare
uniform float rame_minimo = 0.05;
varying float forza;
#endif

// Chi include questo file chiede world_vertex_coords: i vertici arrivano gia' nel mondo, come la spinta del vento.
void vertex() {
#ifndef LONTANO
	VERTEX += wind_offset(NODE_POSITION_WORLD, VERTEX, COLOR.g * COLOR.g, oscilla, TIME);
#endif
#ifdef DUE_FACCE
	// L'onda della raffica corre sulla chioma nel verso del vento: dove passa, le foglie si girano. Il conto e' lo stesso a
	// ogni distanza, cosi' il cambio di livello non cambia colore.
	float corsa = dot(VERTEX.xz, wind_field.xy);
	float onda = sin(corsa * 0.85 - TIME * 2.1 + VERTEX.y * 0.35) * 0.6 + sin(corsa * 2.1 - TIME * 3.7) * 0.25;
	float vento = clamp((wind_field.z - 0.75) * 0.62, rame_minimo, 0.85);
	forza = vento + onda * (0.10 + 0.22 * wind_field.w) * min(wind_field.z, 1.5);
#endif
}

void fragment() {
	float nitida = -0.6 * leaf_sharpness;
	vec4 c = texture(colore, UV, nitida);
	// da lontano il disegno si assottiglia: il taglio si allarga con il livello di mipmap, e la chioma resta piena
	vec2 px = UV * vec2(textureSize(colore, 0));
	float liv = max(nitida + 0.5 * log2(max(dot(dFdx(px), dFdx(px)), dot(dFdy(px), dFdy(px)))), 0.0);
	ALPHA = c.a * (1.0 + liv * 0.14);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
#ifdef LONTANO
	float passa = 0.5;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
#else
	vec4 t = texture(normali, UV, nitida);
	vec2 n = t.xy * 2.0 - 1.0;
	// la normale e' quella della chioma, uguale sulle due facce: una fronda vista da dietro non diventa scura
	vec3 chioma = FRONT_FACING ? NORMAL : -NORMAL;
	NORMAL = normalize(TANGENT * n.x + BINORMAL * n.y + chioma);
	float passa = t.z;
	float sua = mix(COLOR.b, t.a, 0.6); // ogni foglia ha il suo momento
#endif
	float fondo = mix(0.28, 1.0, COLOR.a);
#ifdef DUE_FACCE
#ifdef LONTANO
	// da lontano le foglie non si distinguono: la fronda prende il rame in proporzione a quante si sono girate
	float girata = clamp((forza - 0.4 * COLOR.b - 0.06) / 0.54, 0.0, 1.0);
#else
	float girata = smoothstep(sua - 0.06, sua + 0.06, forza);
#endif
	vec3 tinta = mix(c.rgb, rame * dot(c.rgb, vec3(0.9, 1.5, 0.6)), girata * 0.92);
#else
	vec3 tinta = mix(c.rgb, secca * dot(c.rgb, vec3(0.7, 1.3, 0.7)) * 3.0, COLOR.b);
#endif
	tinta *= COLOR.r * 2.0 * fondo;
#ifdef LONTANO
	tinta *= 1.12; // il disegno piccolo e' piu' scuro di quello grande: alla stessa distanza si leggono uguali
#endif
	ALBEDO = tinta;
	ROUGHNESS = ruvida;
	SPECULAR = lucida * fondo;
	BACKLIGHT = tinta * passa * 0.42;
	AO = fondo;
	AO_LIGHT_AFFECT = 0.45;
}
