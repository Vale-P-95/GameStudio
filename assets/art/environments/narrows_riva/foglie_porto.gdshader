shader_type spatial;
render_mode cull_disabled;
// Foglie, fiori e muschio dei muri. Vertici: rosso = meta' del tono, verde = quanto la muove il vento,
// blu = eta' (0 fresca, 1 secca), alfa = luce che arriva (0 in fondo al cespo).
#include "res://assets/art/shaders/wind.gdshaderinc"
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normali : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 secca : source_color = vec3(0.50, 0.34, 0.18);
uniform float oscilla = 0.014;

void vertex() {
	vec3 mondo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 spinta = wind_offset(NODE_POSITION_WORLD, mondo, COLOR.g, oscilla, TIME);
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
	ALPHA = clamp((c.a * (1.0 + liv * 0.10) - 0.5) / max(fwidth(c.a), 0.0001) + 0.5, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	float fondo = mix(0.22, 1.0, COLOR.a);
	vec3 tinta = mix(c.rgb, secca * dot(c.rgb, vec3(0.7, 1.3, 0.7)) * 3.2, COLOR.b) * COLOR.r * 2.0 * fondo;
	ALBEDO = tinta;
	ROUGHNESS = 0.44;
	SPECULAR = 0.32 * fondo;
	BACKLIGHT = tinta * t.z * 0.70 * (1.0 - 0.6 * COLOR.b);
	AO = fondo;
	AO_LIGHT_AFFECT = 0.45;
}
