shader_type spatial;
render_mode cull_disabled;
// Swell wrack, l'alga inventata del molo vecchio (D-132): di giorno un fuco qualunque, di notte si accende dove l'onda
// la muove, come il mare fosforescente vero. Segue le stesse onde del mare del gioco e il livello della marea.
// Fronde bagnate: lucide, con la luce che le attraversa. Vertici: rosso = tono, verde = 0 radice / 1 punta,
// blu = fase, alfa = 1 appena uscita dall'acqua / 0 asciugata dal sole. Sul foglio: fuco, poi ulva, poi alga rossa.
#include "res://assets/art/shaders/harbour_waves.gdshaderinc"
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normali : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float bagnate : hint_range(0.0, 1.0) = 0.8;
uniform float chiara = 2.4;
uniform float riflesso = 1.0; // quanto riflettono rispetto al fuco

// Quanto e' notte: lo dice old_mole.gd.
uniform float notte : hint_range(0.0, 1.0) = 0.0;
uniform vec3 luce : source_color = vec3(0.10, 0.62, 1.0);
uniform float luce_forza = 2.6;
varying float acceso;

void vertex() {
	vec3 mondo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 qui = sea_at(mondo.xz);
	float giri;
	float pelo = sea_level + swell_height(mondo.xz, qui, giri);
	// l'onda passa: sott'acqua le fronde vanno e vengono, fuori pendono ferme
	float sotto = smoothstep(-0.10, 0.25, pelo - mondo.y);
	float fase = giri * WAVE_TAU + COLOR.b * 1.6;
	VERTEX += vec3(sin(fase), 0.35 * cos(fase * 1.3), cos(fase * 0.8)) * 0.055 * COLOR.g * COLOR.g * sotto;
	// brilla la fascia che l'onda sta bagnando, di piu' quando l'acqua corre
	float fascia = smoothstep(0.30, 0.03, abs(mondo.y - pelo + 0.06));
	float corre = 0.35 + 0.65 * abs(sin(giri * WAVE_TAU));
	acceso = notte * fascia * corre * (0.4 + 0.6 * clamp(qui.g * swell / 0.10, 0.0, 1.5));
}

void fragment() {
	vec4 c = texture(colore, UV, -0.9);
	vec3 t = texture(normali, UV, -0.5).xyz;
	vec2 n = (t.xy * 2.0 - 1.0) * 1.2;
	bool rossa = UV.x > 0.813; // l'alga rossa e' la piu' lucida: pare laccata, con la lamina liscia
	bool ulva = UV.x > 0.6255 && !rossa; // una lamina sottile come un velo, tesa e bagnata
	n *= rossa ? 0.45 : (ulva ? 0.55 : 0.75);
	NORMAL = normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL);
	// da lontano il ritaglio si assottiglia: si compensa con il livello di mipmap
	vec2 px = UV * vec2(textureSize(colore, 0));
	float liv = max(-0.9 + 0.5 * log2(max(dot(dFdx(px), dFdx(px)), dot(dFdy(px), dFdy(px)))), 0.0);
	ALPHA = clamp((c.a * (1.0 + liv * 0.04) - 0.5) / max(fwidth(c.a), 0.0001) + 0.5, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	float fondo = mix(0.35, 1.0, smoothstep(0.0, 0.45, COLOR.g)); // vicino all'attacco le altre fronde fanno ombra
	float acqua = bagnate * COLOR.a;
	ALBEDO = c.rgb * chiara * COLOR.r * fondo * mix(2.3, 1.0, COLOR.a); // da asciutta schiarisce
	ROUGHNESS = min(mix(0.78, 0.16, acqua) + liv * 0.035, 0.8); // da lontano mille lampi diventano un velo
	SPECULAR = mix(0.20, 0.27, COLOR.a) * fondo * riflesso;
	if (rossa) {
		ROUGHNESS = 0.20 + liv * 0.05;
		SPECULAR = 0.22 * fondo;
		ALBEDO *= 0.72;
	}
	if (ulva) {
		// sotto la bocca dello scolo il cielo non si vede: piu' lucida di cosi' lo specchiava, e pareva azzurra
		ROUGHNESS = 0.30 + liv * 0.05;
		SPECULAR = 0.10;
		// un velo solo lascia vedere la sabbia bagnata sotto; dove e' doppia resta verde
		ALBEDO = mix(ALBEDO, vec3(0.060, 0.056, 0.036), 0.42 * t.z);
	}
	BACKLIGHT = c.rgb * t.z * (ulva ? 0.50 : 0.35) * fondo;
	AO = fondo;
	AO_LIGHT_AFFECT = 0.4;
	if (acceso > 0.0) {
		// le vescicole, piu' chiare sul foglio, sono lanterne; la fronda ne prende il riflesso
		float vescica = smoothstep(0.05, 0.16, dot(c.rgb, vec3(0.33)));
		EMISSION = luce * luce_forza * acceso * COLOR.g * (0.10 + 0.90 * vescica);
	}
}
