/* Pelle viva di Wren. Deriva da skin_shader di Human Shaders (c) 2025 MatMADNESS, licenza MIT (HumanShaders/LICENSE),
   a sua volta su GodotStandardLightShader di RustyRoboticsBV. Che cosa cambia rispetto all'originale:
   - le normali sfumate per rosso, verde e blu si leggono una volta per pixel, non una volta per luce;
   - l'occlusione non si moltiplica piu' a ogni luce; la luce che passa dalle orecchie rispetta le ombre;
   - niente rumore che cambia nel tempo: la pelle non sfarfalla senza TAA;
   - la diffusione non si spegne oltre un metro: cala con la distanza fino alla camera di gioco;
   - fra "piena" e "spenta" metri ogni effetto cala fino a coincidere con wren_pelle_lontana: li' il cambio non si vede;
   - riflesso a due lobi che non aggiunge energia; pori solo dove si possono vedere. */
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx, sss_mode_skin;

uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rugosita : hint_roughness_g, filter_linear_mipmap, repeat_enable;
// R occlusione, G occlusione con i capelli, B quanto passa la luce (orecchie, ali del naso)
uniform sampler2D mappe : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform bool luce_vertici = false;	// mani: le dita si sovrappongono nella mappa, la loro luce sta nell'alfa dei vertici
uniform sampler2D pori : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tinta : source_color = vec4(1.0);
uniform float rilievo : hint_range(0.0, 3.0) = 1.4;
uniform float scala_pori : hint_range(1.0, 200.0) = 60.0;
uniform float forza_pori : hint_range(0.0, 1.0) = 0.28;
uniform float lucido : hint_range(0.3, 1.5) = 0.86;
uniform float speculare : hint_range(0.0, 1.0) = 0.42;
uniform float diffusione : hint_range(0.0, 1.0) = 0.30;
uniform float morbidezza : hint_range(0.0, 8.0) = 2.5;
uniform vec3 avvolge = vec3(0.27, 0.16, 0.11);
uniform float passa_luce : hint_range(0.0, 4.0) = 0.34;
// distanze del passaggio: sotto la prima tutto acceso, oltre la seconda uguale al materiale leggero
uniform float piena = 1.8;
uniform float spenta = 3.0;
uniform vec3 sangue : source_color = vec3(0.86, 0.33, 0.19);

varying vec3 n_r;
varying vec3 n_g;
varying vec3 n_b;
varying float chiuso;
varying float sottile;
varying float ruv;
varying float resta;

vec3 da_mappa(vec2 xy, mat3 base, float forza) {
	vec2 n = (xy * 2.0 - 1.0) * forza;
	return normalize(base * vec3(n, sqrt(max(1.0 - dot(n, n), 0.05))));
}

void fragment() {
	resta = 1.0 - smoothstep(piena, spenta, length(VERTEX));
	mat3 base = mat3(TANGENT, BINORMAL, NORMAL);
	vec3 m = texture(mappe, UV).rgb;
	if (luce_vertici) { m.r = max(COLOR.a * COLOR.a, 0.12); }
	chiuso = m.r * mix(1.0, m.g, 0.55);
	// sotto una certa soglia (labbro, base del naso) la luce non passa
	sottile = smoothstep(0.30, 0.95, m.b);
	vec2 n0 = texture(normale, UV).xy;
	// pori: solo dove un poro e' piu' grande di un pixel
	float passo = length(fwidth(UV)) * scala_pori * 24.0;
	float vicino = 1.0 - smoothstep(0.6, 2.2, passo);
	vec3 p = vec3(0.5, 0.5, 0.5);
	if (vicino > 0.0) {
		p = mix(vec3(0.5), texture(pori, UV * scala_pori).xyz, vicino * forza_pori);
	}
	vec2 fine = n0 + (p.xy - 0.5);
	// il rosso entra di piu' sotto la pelle: la sua normale e' piu' liscia
	n_r = da_mappa(mix(textureLod(normale, UV, morbidezza).xy, fine, 0.30), base, rilievo);
	n_g = da_mappa(mix(textureLod(normale, UV, morbidezza * 0.7).xy, fine, 0.78), base, rilievo);
	n_b = da_mappa(mix(textureLod(normale, UV, morbidezza * 0.5).xy, fine, 0.95), base, rilievo);
	vec3 c = texture(colore, UV).rgb * tinta.rgb;
	c *= mix(1.0, p.z * 2.0, 0.35 * vicino);
	// nelle pieghe la luce rimbalza fra pelle e pelle e torna calda (occlusione a piu' rimbalzi, Jimenez 2016)
	vec3 rimb = max(vec3(chiuso), ((chiuso * (2.0404 * c - 0.3324) + (-4.7951 * c + 0.6417)) * chiuso + (2.7552 * c + 0.6903)) * chiuso);
	ALBEDO = c * mix(vec3(1.0), rimb / max(rimb.r, 1e-3), resta * step(1e-3, rimb.r));
	NORMAL_MAP = vec3(fine, 1.0);
	NORMAL_MAP_DEPTH = rilievo;
	ruv = clamp(texture(rugosita, UV).g * lucido, 0.28, 0.85);
	ROUGHNESS = ruv;
	SPECULAR = speculare * mix(0.35, 1.0, chiuso);
	// rimbalzo caldo nelle pieghe invece del grigio
	AO = mix(chiuso, rimb.r, resta);
	AO_LIGHT_AFFECT = 0.0;
	SSS_STRENGTH = diffusione * resta * mix(0.5, 1.0, chiuso);
}

float ggx(float nh, float nl, float nv, float a) {
	float a2 = a * a;
	float d = 1.0 + (a2 - 1.0) * nh * nh;
	return a2 / (PI * d * d) * 0.5 / max(mix(2.0 * nl * nv, nl + nv, a), 1e-3);
}

void light() {
	vec3 crudo = vec3(dot(n_r, LIGHT), dot(n_g, LIGHT), dot(n_b, LIGHT));
	vec3 giro = clamp((crudo + avvolge) / (1.0 + avvolge), 0.0, 1.0);
	giro *= mix(giro, vec3(1.0), 0.45);
	giro = mix(vec3(max(dot(NORMAL, LIGHT), 0.0)), giro, resta);
	vec3 pieghe = pow(vec3(max(chiuso, 0.02)), vec3(0.52, 0.66, 0.72) * resta);
	// bordo dell'ombra appena rosso
	vec3 ombra = pow(vec3(ATTENUATION), mix(vec3(1.0), vec3(0.86, 1.0, 1.04), resta));
	DIFFUSE_LIGHT += giro * ombra * pieghe * LIGHT_COLOR / PI;
	if (sottile * resta > 0.01) {
		float dietro = pow(clamp(dot(VIEW, -normalize(LIGHT + NORMAL * 0.35)), 0.0, 1.0), 2.5) + 0.18 * clamp(-crudo.r, 0.0, 1.0);
		DIFFUSE_LIGHT += sangue * dietro * sottile * passa_luce * resta * mix(ATTENUATION, 1.0, 0.35 * sottile) * LIGHT_COLOR / PI;
	}
	float nl = max(dot(NORMAL, LIGHT), 0.0);
	if (nl * ATTENUATION > 0.0) {
		vec3 h = normalize(VIEW + LIGHT);
		float nv = max(dot(NORMAL, VIEW), 1e-3);
		float nh = max(dot(NORMAL, h), 0.0);
		float a = ruv * ruv;
		float f0 = 0.16 * speculare * speculare;
		float f = f0 + (1.0 - f0) * pow(1.0 - max(dot(LIGHT, h), 0.0), 5.0);
		float lobi = ggx(nh, nl, nv, a);
		if (resta > 0.0) {
			lobi = mix(lobi, mix(ggx(nh, nl, nv, min(a * 2.1, 1.0)), ggx(nh, nl, nv, a * 0.75), 0.35), resta);
		}
		SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * nl * lobi * f * mix(1.0, mix(0.3, 1.0, chiuso), resta);
	}
}
