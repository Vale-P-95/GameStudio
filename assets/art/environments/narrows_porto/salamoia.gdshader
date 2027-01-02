shader_type spatial;
render_mode cull_back, depth_draw_never;
// L'acqua delle vasche: bassa, ferma, piu' densa di vasca in vasca. Il fondo e' piano e si sa quanto sta sotto: niente letture
// dello schermo, costa come un vetro. Colore dei vertici: rosso quanto sale (0 mare, 1 satura), verde quanto e' fonda (m).
uniform sampler2D macchie : hint_default_white, filter_linear_mipmap, repeat_enable;
// Dal mare verde-azzurro al rosa delle alghe che vivono nella salamoia forte.
uniform vec3 mare : source_color = vec3(0.16, 0.37, 0.37);
uniform vec3 mezza : source_color = vec3(0.27, 0.41, 0.33);
uniform vec3 forte : source_color = vec3(0.60, 0.40, 0.34);
uniform float torbida = 1.7;
uniform float vento = 1.0;
varying vec3 posto;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float onde(vec2 p) {
	return texture(macchie, p / 2.3 + TIME * vec2(0.021, 0.013) * vento).g * 0.6 + texture(macchie, p.yx / 0.9 - TIME * vec2(0.017, 0.024) * vento).g * 0.4;
}

void fragment() {
	float a = onde(posto.xz);
	vec2 pende = vec2(onde(posto.xz + vec2(0.03, 0.0)) - a, onde(posto.xz + vec2(0.0, 0.03)) - a);
	vec3 nw = normalize(vec3(-pende.x * 0.55, 1.0, -pende.y * 0.55));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	float sale = COLOR.r;
	vec3 tinta = sale < 0.45 ? mix(mare, mezza, sale / 0.45) : mix(mezza, forte, smoothstep(0.45, 0.68, sale));
	float visto = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	// nell'acqua la vista si raddrizza: il cammino non supera mai una volta e mezza il fondo
	float cammino = COLOR.g / sqrt(1.0 - (1.0 - visto * visto) * 0.56);
	float velo = 1.0 - exp(-cammino * torbida * (1.0 + 1.1 * sale));
	float f = 0.02 + 0.98 * pow(1.0 - visto, 5.0);
	ALBEDO = tinta * 0.62;
	ALPHA = clamp(velo + f * (1.0 - velo), 0.0, 1.0);
	ROUGHNESS = 0.06;
	SPECULAR = 0.5;
}
