// Foglie, fiori e muschio dei muri. Vertici: rosso = meta' del tono, verde = quanto la muove il vento,
// blu = eta' (0 fresca, 1 secca), alfa = luce che arriva (0 in fondo al cespo).
#include "res://assets/art/shaders/wind.gdshaderinc"
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normali : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 secca : source_color = vec3(0.50, 0.34, 0.18);
uniform float oscilla = 0.014;
uniform float lucida = 0.32;
// quanto il ritaglio si allarga da lontano: poco per aghi e spine, che altrimenti diventano una paletta piena
uniform float infittisce = 0.10;
#ifdef AGHI
// Fra gli opachi la chioma dei pini riceve anche l'occlusione calcolata sullo schermo, che la scurisce di quasi meta':
// queste due la riportano al tono di quando era fra i trasparenti.
uniform float chiarezza = 1.0;
uniform float buio_al_sole = 0.45;
#endif

void vertex() {
	vec3 mondo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
#ifdef FERME
	// Pendono come col vento fermo a un istante: senza TIME il motore le disegna una volta sola, e da qui lo scarto e' un punto.
	const float ora = 0.0;
#else
	float ora = TIME;
#endif
	vec3 spinta = wind_offset(NODE_POSITION_WORLD, mondo, COLOR.g, oscilla, ora);
	VERTEX += (inverse(MODEL_MATRIX) * vec4(spinta, 0.0)).xyz;
}

void fragment() {
	vec4 c = texture(colore, UV, -0.7);
	vec3 t = texture(normali, UV, -0.4).xyz;
	vec2 n = t.xy * 2.0 - 1.0;
	NORMAL = normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL);
	// da lontano il ritaglio si assottiglia: si compensa con il livello di mipmap
	vec2 px = UV * vec2(textureSize(colore, 0));
	float liv = max(-0.7 + 0.5 * log2(max(dot(dFdx(px), dFdx(px)), dot(dFdy(px), dFdy(px)))), 0.0);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
#ifdef BORDI_SFUMATI
	// i bordi prendono i campioni parziali dell'antialias: gli aghi contro il cielo sfumano invece di scalettare
	ALPHA = clamp(c.a * (1.0 + liv * infittisce), 0.0, 1.0);
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = px;
#else
	ALPHA = clamp((c.a * (1.0 + liv * infittisce) - 0.5) / max(fwidth(c.a), 0.0001) + 0.5, 0.0, 1.0);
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
	BACKLIGHT = tinta * t.z * 0.70 * (1.0 - 0.6 * COLOR.b);
	AO = fondo;
#ifdef AGHI
	ALBEDO *= chiarezza;
	BACKLIGHT *= chiarezza;
	AO_LIGHT_AFFECT = buio_al_sole;
#else
	AO_LIGHT_AFFECT = 0.45;
#endif
}
