// storybook_world.gdshader
// Materiale unico del mondo e delle creature ("libro illustrato vivo", D-026, variante c).
// - rampa a tre toni, morbida, con la luce direzionale e le ombre del motore
// - rim dorato (fresnel) che si intensifica con la pagina intera
// - stato della pagina: 0 intera, 1 tagliata, 2 redatta, 3 corretta, 4 inchiostro (D-045: creatura che si fa conoscere)
//   (design/art/art-direction.md, sezione 4; design/art/stati-pagina-proposte.md)
// Maschera nei colori dei vertici (il bianco predefinito = nessun effetto, quindi una mesh senza maschera resta intera):
//   R = 0  parte dimenticata dalla pagina (diventa carta quando lo stato è "tagliata")
//   B = 0  parte coperta dalle barre quando lo stato è "redatta"
//   G      ordine di rivelazione nello stato "inchiostro": una parte si forma quando page_knowledge >= 1 - G
//          (G = 1 si forma subito, il bianco predefinito; la regola della trama: prima ciò che fa paura, per ultimo il volto)
// Obiettivo: Forward+, GTX 1660 Super 6 GB; nessun campionamento aggiuntivo, ramo scelto da un uniform (costo da misurare).
// Il materiale resta opaco: non scrive ALPHA, così non passa alla pipeline trasparente (ombre e SSAO restano).
shader_type spatial;
render_mode cull_back;

group_uniforms surface;
uniform vec4 albedo_color : source_color = vec4(1.0);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float pigment_variation : hint_range(0.0, 0.5) = 0.12;
uniform float pigment_scale : hint_range(0.1, 8.0) = 1.3;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.50, 0.54, 0.68);
uniform vec3 mid_tint : source_color = vec3(0.86, 0.82, 0.78);
uniform vec3 light_tint : source_color = vec3(1.0, 0.96, 0.88);
uniform float band_low : hint_range(0.0, 1.0) = 0.12;
uniform float band_high : hint_range(0.0, 1.0) = 0.55;
uniform float band_softness : hint_range(0.001, 0.3) = 0.06;

group_uniforms rim;
uniform vec3 rim_color : source_color = vec3(0.85, 0.64, 0.25);
uniform float rim_power : hint_range(0.5, 8.0) = 3.0;
uniform float rim_strength : hint_range(0.0, 2.0) = 0.35;

group_uniforms page;
uniform int page_state : hint_range(0, 4) = 0;
// 0..1: grado di conoscenza della creatura (solo stato 4): 0 massa d'inchiostro, 1 forma intera a colori
uniform float page_knowledge : hint_range(0.0, 1.0) = 0.0;
uniform float ink_gloss_power : hint_range(2.0, 64.0) = 18.0;
uniform float ink_sag : hint_range(0.0, 0.1) = 0.03;
// 0..1: l'inchiostro che torna sulle parti tagliate (solo stato 1)
uniform float page_progress : hint_range(0.0, 1.0) = 0.0;
uniform vec3 paper_color : source_color = vec3(0.969, 0.953, 0.918);
uniform vec3 ink_color : source_color = vec3(0.169, 0.114, 0.078);
uniform vec3 gold_ink : source_color = vec3(0.851, 0.643, 0.255);
uniform vec3 censor_color : source_color = vec3(0.043, 0.043, 0.043);
uniform vec3 chancery_grey : source_color = vec3(0.357, 0.420, 0.478);
uniform vec3 proof_red : source_color = vec3(0.698, 0.227, 0.180);
uniform float hatch_frequency : hint_range(4.0, 120.0) = 46.0;
uniform float tear_noise_scale : hint_range(1.0, 20.0) = 7.0;
uniform float bar_frequency : hint_range(2.0, 40.0) = 11.0;

varying vec3 v_local;
varying vec3 v_world;
varying float v_cut;
varying float v_redact;
varying float v_unknown;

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
	v_cut = 1.0 - COLOR.r;
	v_redact = 1.0 - COLOR.b;
	// Stato "inchiostro": 1 = parte ancora non conosciuta (massa), 0 = formata
	float reveal_at = 1.0 - COLOR.g;
	v_unknown = page_state == 4 ? 1.0 - smoothstep(reveal_at - 0.06, reveal_at + 0.06, page_knowledge) : 0.0;
	// La massa non formata cede verso il basso, come inchiostro che cola (solo spostamento in y, silhouette poco leggibile)
	VERTEX.y -= v_unknown * ink_sag * (0.5 + value_noise(VERTEX * 3.0));
}

void fragment() {
	vec3 base = texture(albedo_tex, UV).rgb * albedo_color.rgb;
	// Pigmento: variazione di valore a bassa frequenza, stabile nello spazio del mondo
	float pig = value_noise(v_world * pigment_scale) - 0.5;
	base *= 1.0 + pig * pigment_variation * 2.0;

	vec3 emission = vec3(0.0);
	vec3 albedo = base;

	if (page_state == 1) {
		// Tagliata: il bordo strappato segue un rumore, così non è una linea netta
		float tear = value_noise(v_local * tear_noise_scale) * 0.30 - 0.15;
		float cut_field = v_cut + tear;
		float inside = smoothstep(0.48, 0.52, cut_field);
		// Fronte dell'inchiostro che torna: sulle parti tagliate la carta lascia il posto al colore
		float front = value_noise(v_local * 2.5) * 0.7 + clamp(v_local.z * 0.15 + 0.5, 0.0, 1.0) * 0.3;
		float still_paper = inside * step(page_progress * 1.02, front);
		// Tratteggio fitto sulla carta, così il bianco non è mai solo colore (idea I-39)
		float line = abs(fract((v_local.y + v_local.z * 0.35) * hatch_frequency * 0.25) - 0.5);
		float hatch = 1.0 - smoothstep(0.03, 0.09, line);
		vec3 paper = mix(paper_color, ink_color, hatch * 0.28);
		// Bordo strappato e cucitura tratteggiata appena dentro il bordo
		float edge_dist = abs(cut_field - 0.5);
		float tear_line = 1.0 - smoothstep(0.004, 0.016, edge_dist);
		float stitch_band = 1.0 - smoothstep(0.018, 0.026, abs(cut_field - 0.42));
		float dashes = step(0.5, fract((v_local.x * 3.0 + v_local.y * 3.0 + v_local.z * 3.0) * 12.0));
		paper = mix(paper, ink_color, max(tear_line, stitch_band * dashes) * 0.85);
		albedo = mix(base, paper, still_paper);
		float ink_front = (1.0 - smoothstep(0.0, 0.05, abs(front - page_progress))) * inside * step(0.001, page_progress) * step(page_progress, 0.999);
		emission += gold_ink * ink_front * 1.2;
	} else if (page_state == 2) {
		// Redatta: barre nere piatte a strisce orizzontali, con lunghezze diverse
		float bar_id = floor(v_world.y * bar_frequency);
		float bar_rand = hash13(vec3(bar_id, 3.0, 7.0));
		float in_bar = step(0.2, fract(v_world.y * bar_frequency)) * step(0.12, bar_rand);
		float length_cut = step(fract(v_world.x * 0.7 + v_world.z * 0.7 + bar_rand), 0.55 + bar_rand * 0.45);
		float bar = v_redact * in_bar * length_cut;
		albedo = mix(base, censor_color, bar);
	} else if (page_state == 3) {
		// Corretta: forme che restano, colore ripulito verso il grigio della Cancelleria, segni a matita rossa
		float luma = dot(base, vec3(0.299, 0.587, 0.114));
		albedo = mix(base, chancery_grey * (0.55 + luma * 0.8), 0.85);
		float mark = step(0.985, value_noise(v_world * 9.0));
		albedo = mix(albedo, proof_red, mark);
	}

	if (page_state == 4) {
		// Inchiostro vivo: nero lucido con riflesso a banda; le parti formate restano a colori (nitide) e senza colature
		float gloss = pow(clamp(dot(reflect(-VIEW, NORMAL), normalize(vec3(-0.3, 0.8, 0.5))), 0.0, 1.0), ink_gloss_power);
		albedo = mix(base, ink_color * 0.35, v_unknown);
		emission += vec3(1.0, 0.95, 0.85) * gloss * v_unknown * 0.8;
		// Filo d'oro sul bordo della parte che si sta formando
		float forming = v_unknown * (1.0 - v_unknown) * 4.0;
		emission += gold_ink * forming * 0.6;
	}

	ALBEDO = albedo;
	ROUGHNESS = 1.0;
	METALLIC = 0.0;
	SPECULAR = 0.0;

	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), rim_power);
	float rim_scale = page_state == 0 ? 1.0 : (page_state == 1 ? 0.5 : (page_state == 4 ? 1.0 - v_unknown : 0.0));
	emission += rim_color * fres * rim_strength * rim_scale;
	EMISSION = emission;
}

void light() {
	float lit = clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION;
	float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
	float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
	vec3 tone = mix(shadow_tint, mid_tint, t1);
	tone = mix(tone, light_tint, t2);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
}
