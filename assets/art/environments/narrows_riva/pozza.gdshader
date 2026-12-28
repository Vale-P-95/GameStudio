shader_type spatial;
render_mode cull_back, depth_draw_never;
// Acqua ferma e bassa: si vede il fondo, piegato; il cielo e le pietre si specchiano di più a filo d'acqua.
uniform sampler2D schermo : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D fondo : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D macchie : filter_linear_mipmap, repeat_enable;
uniform vec3 assorbe = vec3(1.5, 0.60, 0.80);
uniform vec3 torbido : source_color = vec3(0.09, 0.11, 0.08);
varying vec3 posto;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float profondo(vec2 uv, mat4 inv) {
	vec4 v = inv * vec4(uv * 2.0 - 1.0, textureLod(fondo, uv, 0.0).r, 1.0);
	return v.z / v.w;
}

void fragment() {
	float a = texture(macchie, posto.xz / 0.55 + TIME * vec2(0.012, 0.008)).g - texture(macchie, posto.xz / 0.55 + vec2(0.02, 0.0) + TIME * vec2(0.012, 0.008)).g;
	float b = texture(macchie, posto.xz / 0.55 + TIME * vec2(0.012, 0.008)).g - texture(macchie, posto.xz / 0.55 + vec2(0.0, 0.02) + TIME * vec2(0.012, 0.008)).g;
	vec3 nw = normalize(vec3(a * 0.05, 1.0, b * 0.05));
	vec3 n = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	float z = profondo(SCREEN_UV, INV_PROJECTION_MATRIX);
	float spessore = max(VERTEX.z - z, 0.0);
	vec2 uv = SCREEN_UV + n.xz * vec2(1.0, 0.0) * 0.010 * min(spessore * 6.0, 1.0);
	float z2 = profondo(uv, INV_PROJECTION_MATRIX);
	if (z2 > VERTEX.z) { uv = SCREEN_UV; z2 = z; }
	float cammino = max(VERTEX.z - z2, 0.0) * 1.2;
	vec3 sotto = textureLod(schermo, uv, 0.0).rgb;
	vec3 luce = exp(-assorbe * cammino);
	vec3 dentro = sotto * luce + torbido * (1.0 - luce) * 0.45;
	float f = clamp(0.05 + 1.25 * pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 3.0), 0.0, 1.0);
	float riva = smoothstep(0.0, 0.035, spessore);
	// riflesso: un raggio cammina sullo schermo finché trova una pietra; se non la trova resta il cielo della scena
	vec3 r = reflect(-VIEW, n);
	vec3 p = VERTEX;
	float passo = 0.05;
	vec3 specchio = vec3(0.0);
	float trovato = 0.0;
	for (int i = 0; i < 28; i++) {
		p += r * passo;
		passo *= 1.17;
		vec4 q = PROJECTION_MATRIX * vec4(p, 1.0);
		vec2 s = q.xy / q.w * 0.5 + 0.5;
		if (s.x < 0.0 || s.x > 1.0 || s.y < 0.0 || s.y > 1.0) break;
		float d = profondo(s, INV_PROJECTION_MATRIX);
		if (p.z < d && d - p.z < passo * 2.2 + 0.05) {
			specchio = textureLod(schermo, s, 0.0).rgb;
			vec2 bordo = smoothstep(vec2(0.0), vec2(0.08), s) * smoothstep(vec2(1.0), vec2(0.92), s);
			trovato = bordo.x * bordo.y;
			break;
		}
	}
	// il cielo si specchia quanto dice f: come metallo, la riflessione vale esattamente quel colore
	ALBEDO = vec3(f * (1.0 - trovato) * riva);
	METALLIC = 1.0;
	ROUGHNESS = 0.02;
	NORMAL = n;
	EMISSION = mix(sotto * mix(1.0, 0.72, riva), dentro * (1.0 - f) + specchio * f * trovato, riva);
}
