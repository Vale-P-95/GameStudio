shader_type spatial;
// Le superfici nuove del porto. Due immagini per materiale (colore e altezza; normale, ruvidità e
// occlusione), una trama fitta e due maschere comuni a tutti. Ciò che cambia da un posto all'altro
// (vernice caduta, licheni, muschio, colature, sole, marea, denti di cane) si decide dal posto nel
// mondo, così due muri dello stesso materiale non sono mai uguali e nessuno ha un'immagine in più.
//
// Colore dei vertici: la tinta del pezzo, come negli altri materiali. Alfa dei vertici: 1 asciutto,
// 0 bagnato.

uniform sampler2D ca : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grana : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D segni : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black;
uniform sampler2D scaglie : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black;

uniform vec3 tinta : source_color = vec3(1.0);
uniform float rilievo : hint_range(0.0, 2.0) = 1.0;
uniform float ruvido : hint_range(0.3, 1.5) = 1.0;
// Quanto metallo c'è dove l'alfa del colore è alta: solo per il ferro.
uniform float metallo : hint_range(0.0, 1.0) = 0.0;
// Quante volte la trama fitta sta in una ripetizione, e quanto si sente.
uniform float grana_volte = 4.0;
uniform float grana_forza : hint_range(0.0, 1.5) = 0.7;
// Per le superfici continue (muri, roccia, fango): mescola due punti dell'immagine, la ripetizione sparisce.
uniform bool mescola = false;

// Per i pezzi che viaggiano (la zattera): le macchie restano attaccate al pezzo invece di scorrergli addosso;
// la marea segue sempre l'altezza nel mondo.
uniform bool viaggia = false;

group_uniforms vernice;
uniform vec3 vernice : source_color = vec3(0.7, 0.4, 0.35);
// Quanta ne resta: 0 niente vernice, 1 intera.
uniform float vernice_resta : hint_range(0.0, 1.6) = 0.0;
// Come cade: 0 a placche (intonaco), 1 a scaglie lungo la vena (legno).
uniform float vernice_legno : hint_range(0.0, 1.0) = 0.0;
uniform float vernice_ruvida : hint_range(0.0, 1.0) = 0.8;
// Metri coperti da una ripetizione delle scaglie, e metri coperti dal materiale.
uniform float lato = 1.0;

group_uniforms tempo;
uniform float licheni : hint_range(0.0, 1.0) = 0.0;
uniform float muschio : hint_range(0.0, 2.0) = 0.0;
uniform float colature : hint_range(0.0, 1.0) = 0.25;
uniform float macchie : hint_range(0.0, 1.0) = 0.3;
// Scolorito dal sole e dal sale, di più sulle facce che guardano in alto.
uniform float sole : hint_range(0.0, 2.0) = 0.2;
uniform float bagnato : hint_range(0.0, 1.0) = 0.0;

group_uniforms mare;
// Altezza nel mondo (m) a cui arriva la marea; sotto è scuro, umido e verde. Molto in basso: spenta.
uniform float marea = -100.0;
uniform float denti : hint_range(0.0, 1.0) = 0.0;
uniform sampler2D denti_ca : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_transparent;
uniform sampler2D denti_nr : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_black;

const float SEGNI_LATO = 2.5;
const float SCAGLIE_LATO = 1.25;
const float DENTI_LATO = 0.4;
const vec3 LICHENE_GRIGIO = vec3(0.185, 0.195, 0.160);
const vec3 LICHENE_GIALLO = vec3(0.165, 0.110, 0.032);
const vec3 MUSCHIO_SCURO = vec3(0.022, 0.032, 0.007);
const vec3 MUSCHIO_CHIARO = vec3(0.072, 0.088, 0.022);
const vec3 ALGA = vec3(0.030, 0.038, 0.012);

varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (viaggia) {
		posto.xz = VERTEX.xz;
	}
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

// La pelle del mondo: metri lungo la faccia, con V verso il basso sulle pareti, così l'acqua scende.
vec2 pelle(vec3 p, vec3 n) {
	vec3 a = abs(n);
	if (a.y > 0.72) {
		return p.xz;
	}
	return a.x > a.z ? vec2(p.z, -p.y) : vec2(p.x, -p.y);
}

// Inclina la normale secondo un'altezza in metri nota solo nel fotogramma (Mikkelsen).
vec3 gobba(vec3 v, vec3 n, float alto) {
	vec3 dx = dFdx(v);
	vec3 dy = dFdy(v);
	vec3 r1 = cross(dy, n);
	vec3 r2 = cross(n, dx);
	float det = dot(dx, r1);
	vec3 sale = sign(det) * (dFdx(alto) * r1 + dFdy(alto) * r2);
	return normalize(max(abs(det), 1e-9) * n - sale);
}

void fragment() {
	vec2 pos = pelle(posto, faccia);
	float lontano = -VERTEX.z;
	vec4 m = texture(segni, pos / SEGNI_LATO);
	// le stesse macchie, sette volte più larghe: decidono dove il tempo ha lavorato di più
	float zona = textureLod(segni, pos / (SEGNI_LATO * 7.0) + 0.37, 2.0).a;

	vec4 c;
	vec4 n;
	if (mescola) {
		vec2 dx = dFdx(UV);
		vec2 dy = dFdy(UV);
		float k = zona * 6.0 + m.a * 0.5;
		float i = floor(k);
		float f = smoothstep(0.30, 0.70, fract(k));
		vec2 da = UV + sin(vec2(3.0, 7.0) * i);
		vec2 a = UV + sin(vec2(3.0, 7.0) * (i + 1.0));
		c = vec4(0.0);
		n = vec4(0.0);
		if (f < 1.0) {
			c += textureGrad(ca, da, dx, dy) * (1.0 - f);
			n += textureGrad(nr, da, dx, dy) * (1.0 - f);
		}
		if (f > 0.0) {
			c += textureGrad(ca, a, dx, dy) * f;
			n += textureGrad(nr, a, dx, dy) * f;
		}
	} else {
		c = texture(ca, UV);
		n = texture(nr, UV);
	}
	vec3 colore = c.rgb * tinta; // la tinta è del materiale, non della vernice che lo copre
	float alto = c.a;
	vec2 piega = (n.xy * 2.0 - 1.0) * rilievo;
	float liscio = n.b * ruvido;
	float ombra = n.a;
	float nudo = metallo * alto;

	float vicino = grana_forza * (1.0 - smoothstep(5.0, 11.0, lontano));
	if (vicino > 0.0) {
		vec3 g = texture(grana, UV * grana_volte).xyz;
		colore *= 1.0 + (g.b - 0.5) * vicino * 1.3;
		piega += (g.xy * 2.0 - 1.0) * vicino;
	}

	// strati: quanto sporgono, in metri, per piegare la luce sui bordi
	float sopra = 0.0;
	if (vernice_resta > 0.0) {
		// sul legno le scaglie seguono la vena del pezzo; sul muro il posto, e una seconda lettura molto più
		// larga e girata decide le placche grandi: il disegno non torna mai uguale
		vec4 s = texture(scaglie, mix(pos, UV * lato, vernice_legno) / SCAGLIE_LATO);
		float larga = texture(scaglie, pos.yx / (SCAGLIE_LATO * 4.3) + 0.21).r;
		float cede = mix(0.5 + (s.r - 0.5) * 0.50 + (larga - 0.5) * 0.80, s.g + (larga - 0.5) * 0.45, vernice_legno);
		// cade prima sulle creste, e di più in certe zone e in basso sul muro
		float resta = vernice_resta + (zona - 0.5) * 0.40 - (alto - 0.5) * 0.35;
		float q = 1.0 - smoothstep(resta - 0.018, resta + 0.018, cede);
		float orlo = q * smoothstep(resta - 0.11, resta, cede);
		vec3 v = vernice * (0.86 + 0.28 * m.a) * (0.90 + 0.20 * s.a) * mix(1.0, 0.55, s.b * (1.0 - vernice_legno));
		v = mix(v, v * 0.5 + vec3(0.33, 0.31, 0.28), orlo * 0.35);
		v *= 0.80 + 0.40 * dot(c.rgb, vec3(0.333)) / 0.40 * 0.5;
		colore = mix(colore, v, q);
		piega *= mix(1.0, 0.50, q);
		liscio = mix(liscio, vernice_ruvida, q);
		ombra = mix(ombra * mix(0.75, 1.0, smoothstep(resta, resta + 0.08, cede)), 1.0, q);
		sopra += q * mix(0.0035, 0.0009, vernice_legno);
		nudo *= 1.0 - q;
	}
	colore *= COLOR.rgb;

	float su = faccia.y;
	// sole e sale: schiariscono e tolgono colore
	float cotto = sole * clamp(0.45 + 0.55 * su + (zona - 0.5) * 0.9 + (alto - 0.5) * 0.4, 0.0, 1.0);
	float g0 = dot(colore, vec3(0.30, 0.59, 0.11));
	colore = mix(colore, vec3(g0) * vec3(1.03, 1.0, 0.95) * 1.35 + 0.02, min(cotto * 0.65, 0.92));
	colore *= 1.0 - macchie * 0.55 * smoothstep(0.55, 0.95, m.a);
	float cola = colature * smoothstep(0.25, 0.85, m.b) * (1.0 - smoothstep(0.4, 0.8, abs(su)));
	colore *= 1.0 - 0.62 * cola;

	float asciutto = COLOR.a * (1.0 - bagnato);
	float sotto = 1.0 - smoothstep(marea - 0.12, marea + 0.10, posto.y + (m.b - 0.5) * 0.22);
	if (sotto > 0.0) {
		float velo = smoothstep(0.25, 0.75, m.g * 0.7 + m.a * 0.3);
		colore = mix(colore * 0.50, ALGA * (0.6 + alto), velo * 0.62 * sotto) * sotto + colore * (1.0 - sotto);
		asciutto *= 1.0 - 0.75 * sotto;
	}
	// riga bianca del sale dove la marea si ferma
	colore = mix(colore, vec3(0.52, 0.51, 0.48), 0.13 * smoothstep(0.16, 0.05, abs(posto.y - marea - 0.20 + (m.b - 0.5) * 0.2)) * m.a);

	if (licheni > 0.0) {
		float soglia = 1.0 - licheni * (0.60 + 1.0 * zona) * (0.95 + 0.35 * max(su, 0.0)) * (1.0 - sotto);
		float q = smoothstep(soglia, soglia + 0.10, m.r + (alto - 0.5) * 0.08);
		vec3 l = mix(LICHENE_GRIGIO, LICHENE_GIALLO, smoothstep(0.42, 0.60, fract(m.a * 2.3 + zona)));
		colore = mix(colore, l * (0.55 + 0.75 * m.r), q * 0.88);
		piega *= 1.0 - 0.55 * q;
		liscio = mix(liscio, 0.95, q);
		sopra += q * 0.0016 * (0.6 + m.r);
		nudo *= 1.0 - q;
	}
	if (muschio > 0.0) {
		float soglia = 1.0 - muschio * clamp(0.40 + 0.60 * su + (zona - 0.5) * 0.8 + (0.5 - alto) * 0.5 + 0.25 * cola, 0.0, 1.0);
		float q = smoothstep(soglia, soglia + 0.12, m.g);
		colore = mix(colore, mix(MUSCHIO_SCURO, MUSCHIO_CHIARO, smoothstep(soglia, 1.05, m.g + 0.15 * (m.a - 0.5))), q);
		piega *= 1.0 - 0.8 * q;
		liscio = mix(liscio, 0.98, q);
		sopra += q * (0.004 + 0.012 * max(m.g - soglia, 0.0));
		nudo *= 1.0 - q;
	}

	// acqua: scura dove il materiale beve, lucida dove resta in superficie
	float acqua = 1.0 - asciutto;
	float pieno = clamp(acqua * 1.25 - (alto - 0.4) * 0.5 * (1.0 - acqua), 0.0, 1.0);
	colore *= mix(1.0, 0.52, pieno);
	liscio = mix(liscio, 0.20 + 0.25 * alto, pieno);
	piega *= mix(1.0, 0.65, pieno);

	if (denti > 0.0 && posto.y < marea) {
		vec4 d = texture(denti_ca, pos / DENTI_LATO);
		float giu = marea - posto.y;
		float folti = denti * smoothstep(0.0, 0.22, giu) * (1.0 - 0.6 * smoothstep(0.8, 1.6, giu));
		// a colonie: macchie larghe, poi ciuffi da un palmo, e ai bordi balani sparsi
		float rada = m.a * 0.35 + m.g * 0.35 + zona * 0.30 + (1.0 - folti) * 0.45 - d.a * 0.10;
		float q = smoothstep(0.02, 0.25, d.a) * smoothstep(0.53, 0.47, rada);
		if (q > 0.0) {
			vec4 e = texture(denti_nr, pos / DENTI_LATO);
			colore = mix(colore, d.rgb * (0.28 + 0.30 * m.b), q);
			liscio = mix(liscio, 0.72, q);
			ombra = mix(ombra, e.a, q);
			piega *= 1.0 - q;
			sopra += q * d.a * 0.006;
			nudo *= 1.0 - q;
		}
	}

	vec3 su_xy = vec3(piega, sqrt(max(1.0 - dot(piega, piega), 0.02)));
	vec3 nv = normalize(TANGENT * su_xy.x + BINORMAL * su_xy.y + NORMAL * su_xy.z);
	float fuoco = 1.0 - smoothstep(6.0, 16.0, lontano);
	if (sopra > 0.0 || vernice_resta > 0.0 || licheni + muschio + denti > 0.0) {
		nv = normalize(mix(nv, gobba(VERTEX, nv, sopra), fuoco));
	}
	ALBEDO = clamp(colore, vec3(0.0), vec3(0.9));
	NORMAL = nv;
	ROUGHNESS = clamp(liscio, 0.08, 1.0);
	METALLIC = nudo * asciutto;
	SPECULAR = 0.45;
	AO = ombra;
	AO_LIGHT_AFFECT = 0.35;
}
