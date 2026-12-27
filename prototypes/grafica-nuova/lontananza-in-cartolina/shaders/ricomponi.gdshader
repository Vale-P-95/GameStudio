// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled, blend_mix, shadows_disabled;
// Ricompone la cache lontana dietro la scena vicina, con parallasse corretta dalla profondita'.
// Nebbia gia' nella cache (fog_disabled), tonemapping applicato una volta dalla camera principale.

uniform sampler2DArray c_colore : filter_linear, repeat_disable;
uniform sampler2DArray c_dist : filter_nearest, repeat_disable;
uniform sampler2D prof : hint_depth_texture, filter_nearest;
uniform int n_settori = 8;
uniform vec4 s_o[16];
uniform vec4 s_r[16];
uniform vec4 s_u[16];
uniform vec4 s_f[16];
uniform vec2 tan_mezzo;
uniform vec2 dim_cache;
uniform float raggio = 150.0;
uniform float fascia = 20.0;
uniform float ang_pixel = 0.0026;
uniform int iterazioni = 3;
uniform bool mostra_settori = false;

const float CIELO = 59000.0;

void vertex() {
	POSITION = vec4(VERTEX.xy, 0.5, 1.0);
}

// Legge la cache lungo il raggio O + d*t. Aggiorna t con il punto trovato e ritorna
// lo scarto angolare (radianti) fra quel punto e il raggio; negativo = cielo/fuori.
float cerca(vec3 O, vec3 d, inout float t, out vec3 uvk) {
	vec3 rel = O + d * min(t, 20000.0);
	float passo = TAU / float(n_settori);
	vec3 guida = rel - O;
	int k = int(mod(floor(atan(guida.x, -guida.z) / passo + 0.5), float(n_settori)));
	vec3 q = rel - s_o[k].xyz;
	float z = dot(q, s_f[k].xyz);
	vec2 n = vec2(dot(q, s_r[k].xyz), dot(q, s_u[k].xyz)) / (z * tan_mezzo);
	uvk = vec3(n.x * 0.5 + 0.5, 0.5 - n.y * 0.5, float(k));
	if (z <= 0.0 || any(greaterThan(abs(n), vec2(1.0)))) return -1.0;
	float s = textureLod(c_dist, uvk, 0.0).r;
	if (s > CIELO) { t = 60000.0; return -1.0; }
	vec3 h = s_o[k].xyz + (s_f[k].xyz + s_r[k].xyz * n.x * tan_mezzo.x + s_u[k].xyz * n.y * tan_mezzo.y) * s - O;
	t = dot(h, d);
	return length(h - d * t) / max(t, 1.0);
}

vec4 bicubico(vec3 uvk) {
	// Catmull-Rom in 5 letture bilineari.
	vec2 p = uvk.xy * dim_cache;
	vec2 c = floor(p - 0.5) + 0.5;
	vec2 f = p - c;
	vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f));
	vec2 w1 = 1.0 + f * f * (-2.5 + 1.5 * f);
	vec2 w2 = f * (0.5 + f * (2.0 - 1.5 * f));
	vec2 w3 = f * f * (-0.5 + 0.5 * f);
	vec2 w12 = w1 + w2;
	vec2 a = (c - 1.0) / dim_cache;
	vec2 b = (c + w2 / w12) / dim_cache;
	vec2 e = (c + 2.0) / dim_cache;
	float k = uvk.z;
	vec4 r = textureLod(c_colore, vec3(b.x, a.y, k), 0.0) * (w12.x * w0.y)
		+ textureLod(c_colore, vec3(a.x, b.y, k), 0.0) * (w0.x * w12.y)
		+ textureLod(c_colore, vec3(b.x, b.y, k), 0.0) * (w12.x * w12.y)
		+ textureLod(c_colore, vec3(e.x, b.y, k), 0.0) * (w3.x * w12.y)
		+ textureLod(c_colore, vec3(b.x, e.y, k), 0.0) * (w12.x * w3.y);
	float tot = w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y;
	return max(r / tot, vec4(0.0));
}

void fragment() {
	float pr = textureLod(prof, SCREEN_UV, 0.0).r;
	float zn = 1e9;
	if (pr > 0.0) {
		vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, pr, 1.0);
		zn = -v.z / v.w;
		if (zn < raggio - fascia) discard;
	}
	vec4 vr = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 1.0, 1.0);
	vec3 dv = normalize(vr.xyz / vr.w);
	vec3 d = normalize(mat3(INV_VIEW_MATRIX) * dv);
	vec3 O = CAMERA_POSITION_WORLD;

	// Due partenze (vicina e lontana): a un bordo di sagoma vince il punto piu' vicino valido.
	float passo = TAU / float(n_settori);
	int k0 = int(mod(floor(atan(d.x, -d.z) / passo + 0.5), float(n_settori)));
	bool fermo = distance(O, s_o[k0].xyz) / raggio < ang_pixel * 0.25;
	float t = -1.0;
	vec3 uvk = vec3(0.0);
	float t_scorta = -1.0;
	vec3 uv_scorta = vec3(0.0);
	for (int avvio = 0; avvio < (fermo ? 1 : 2); avvio++) {
		float ti = avvio == 0 ? raggio : raggio * 6.0;
		vec3 ui;
		float scarto = -1.0;
		int giri = fermo ? 1 : iterazioni;
		for (int i = 0; i < giri; i++) scarto = cerca(O, d, ti, ui);
		if (scarto < 0.0) continue;
		if (fermo || scarto < ang_pixel * 1.5) {
			if (t < 0.0 || ti < t) { t = ti; uvk = ui; }
		}
		if (ti > t_scorta) { t_scorta = ti; uv_scorta = ui; }
	}
	// Disocclusione: nessun punto coerente, si stira lo sfondo piu' lontano.
	if (t < 0.0) { t = t_scorta; uvk = uv_scorta; }
	if (t < 0.0) discard;

	float peso = 1.0;
	if (pr > 0.0) {
		// Fascia di dissolvenza: solo se la cache vede la stessa superficie della scena.
		if (abs(t * -dv.z - zn) > zn * 0.02 + 1.0) discard;
		peso = smoothstep(raggio - fascia, raggio - fascia * 0.2, zn);
	}
	vec4 c = bicubico(uvk);
	if (c.a < 0.004) discard;
	ALBEDO = c.rgb / c.a;
	if (mostra_settori) ALBEDO *= 0.5 + 0.5 * cos(uvk.z * 2.4 + vec3(0.0, 2.0, 4.0));
	ALPHA = clamp(c.a, 0.0, 1.0) * peso;
}
