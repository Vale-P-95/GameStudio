// storybook_world.gdshader
// Materiale unico del mondo e delle creature ("libro illustrato vivo", D-026, variante c).
// - rampa a tre toni, morbida, con la luce direzionale e le ombre del motore
// - rim dorato (fresnel) che si intensifica con la pagina intera
// Una sola forma per creatura: quella intera (D-046). Gli stati della pagina (tagliata, redatta, corretta, inchiostro)
// sono stati rimossi: vivono nella storia git (PR 101 e precedenti) se servissero di nuovo.
// Obiettivo: Forward+, GTX 1660 Super 6 GB; nessun campionamento aggiuntivo.
// Il materiale resta opaco: non scrive ALPHA, così non passa alla pipeline trasparente (ombre e SSAO restano).
shader_type spatial;
render_mode cull_back;

group_uniforms surface;
uniform vec4 albedo_color : source_color = vec4(1.0);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float pigment_variation : hint_range(0.0, 0.5) = 0.07;
uniform float pigment_scale : hint_range(0.1, 8.0) = 1.3;
// Saturazione dell'albedo: 1 = invariato. Valori sopra 1 avvicinano il colore ai render Higgsfield/Blender (22/12/2026)
uniform float albedo_saturation : hint_range(0.5, 1.8) = 1.25;

group_uniforms ramp;
// Rampa riaccordata il 21/12/2026: le ombre restano fredde ma più chiare e colorate, le luci superano 1 e compensano il resto
uniform vec3 shadow_tint : source_color = vec3(0.64, 0.62, 0.84);
uniform vec3 mid_tint : source_color = vec3(1.0, 0.97, 0.94);
uniform vec3 light_tint : source_color = vec3(1.12, 1.05, 0.92);
uniform float band_low : hint_range(0.0, 1.0) = 0.12;
uniform float band_high : hint_range(0.0, 1.0) = 0.55;
uniform float band_softness : hint_range(0.001, 0.3) = 0.06;

group_uniforms gloss;
// Riflesso a macchia morbida (stile smalto dipinto): 0 spento. Le creature lo alzano da script
uniform float spec_strength : hint_range(0.0, 1.0) = 0.12;
uniform float spec_threshold : hint_range(0.8, 0.999) = 0.965;

group_uniforms rim;
uniform vec3 rim_color : source_color = vec3(0.85, 0.64, 0.25);
uniform float rim_power : hint_range(0.5, 8.0) = 3.0;
uniform float rim_strength : hint_range(0.0, 2.0) = 0.35;

varying vec3 v_local;
varying vec3 v_world;

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float value_noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(mix(hash13(i), hash13(i + vec3(1, 0, 0)), f.x), mix(hash13(i + vec3(0, 1, 0)), hash13(i + vec3(1, 1, 0)), f.x), f.y);
	float b = mix(mix(hash13(i + vec3(0, 0, 1)), hash13(i + vec3(1, 0, 1)), f.x), mix(hash13(i + vec3(0, 1, 1)), hash13(i + vec3(1, 1, 1)), f.x), f.y);
	return mix(a, b, f.z);
}

void vertex() {
	v_local = VERTEX;
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 base = texture(albedo_tex, UV).rgb * albedo_color.rgb;
	// Pigmento: variazione di valore a bassa frequenza, stabile nello spazio del mondo
	float pig = value_noise(v_world * pigment_scale) - 0.5;
	base *= 1.0 + pig * pigment_variation * 2.0;

	// Saturazione: allontana il colore dal grigio della sua luminanza
	float base_luma = dot(base, vec3(0.299, 0.587, 0.114));
	base = clamp(mix(vec3(base_luma), base, albedo_saturation), 0.0, 1.0);

	vec3 emission = vec3(0.0);

	ALBEDO = base;
	ROUGHNESS = 1.0;
	METALLIC = 0.0;
	SPECULAR = 0.0;

	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), rim_power);
	emission += rim_color * fres * rim_strength;
	EMISSION = emission;
}

void light() {
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * seen;
	float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
	float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
	vec3 tone = mix(shadow_tint, mid_tint, t1);
	tone = mix(tone, light_tint, t2);
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
	// Riflesso a macchia: soglia netta ma con bordo morbido, solo dove la luce arriva
	float nh = clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0);
	float glint = smoothstep(spec_threshold - 0.012, spec_threshold + 0.012, nh) * step(0.05, lit);
	SPECULAR_LIGHT += LIGHT_COLOR * glint * spec_strength * ATTENUATION;
}
