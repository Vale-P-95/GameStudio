// Le fasce della marea, uguali per muro, massi e banco: tutto si decide dalla quota sul mare, così la linea
// passa dritta da una pietra all'altra. Contro il muro in ombra sale di più, sui massi al sole di meno.
uniform sampler2D macchie : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D balani_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D balani_normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D licheni_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D licheni_normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float quota_muro = 0.92;
uniform float quota_massi = 0.52;
uniform float muro_z = 0.0;
uniform float licheni_quanti : hint_range(0.0, 1.0) = 0.62;

float linea_alghe(float z) {
	return mix(quota_muro, quota_massi, smoothstep(0.15, 1.6, z - muro_z));
}

struct Riva {
	vec3 colore;
	vec3 normale; // nel mondo
	float ruvido;
	float ombra;
	float lucido;
};

// Un foglio steso sul mondo dai tre lati; si legge solo il lato che conta.
void stendi(sampler2D foto, sampler2D rilievo, vec3 p, vec3 n, float metri, out vec4 c, out vec3 spinta, out float ombra) {
	vec3 w = pow(abs(n), vec3(8.0));
	w /= w.x + w.y + w.z;
	c = vec4(0.0);
	spinta = vec3(0.0);
	ombra = 0.0;
	vec3 q = p / metri;
	vec3 dx = dFdx(q), dy = dFdy(q);
	if (w.x > 0.06) {
		vec2 uv = vec2(q.z + 0.37, -q.y);
		vec4 t = textureGrad(foto, uv, vec2(dx.z, -dx.y), vec2(dy.z, -dy.y));
		vec3 r = textureGrad(rilievo, uv, vec2(dx.z, -dx.y), vec2(dy.z, -dy.y)).xyz;
		c += t * w.x; spinta += vec3(0.0, r.y * 2.0 - 1.0, r.x * 2.0 - 1.0) * w.x; ombra += r.z * w.x;
	}
	if (w.y > 0.06) {
		vec2 uv = vec2(q.x, q.z + 0.71);
		vec4 t = textureGrad(foto, uv, dx.xz, dy.xz);
		vec3 r = textureGrad(rilievo, uv, dx.xz, dy.xz).xyz;
		c += t * w.y; spinta += vec3(r.x * 2.0 - 1.0, 0.0, 1.0 - r.y * 2.0) * w.y; ombra += r.z * w.y;
	}
	if (w.z > 0.06) {
		vec2 uv = vec2(q.x, -q.y);
		vec4 t = textureGrad(foto, uv, vec2(dx.x, -dx.y), vec2(dy.x, -dy.y));
		vec3 r = textureGrad(rilievo, uv, vec2(dx.x, -dx.y), vec2(dy.x, -dy.y)).xyz;
		c += t * w.z; spinta += vec3(r.x * 2.0 - 1.0, r.y * 2.0 - 1.0, 0.0) * w.z; ombra += r.z * w.z;
	}
	float tot = dot(w, step(vec3(0.06), w));
	c /= tot; spinta /= tot; ombra /= tot;
}

// Le macchie dai tre lati: con un solo lato di sbieco, sulle facce inclinate diventano strisce.
vec4 macchia(vec3 p, vec3 n, float metri) {
	vec3 w = max(pow(abs(n), vec3(4.0)) - 0.03, 0.0);
	w /= w.x + w.y + w.z;
	vec3 q = p / metri;
	vec3 dx = dFdx(q), dy = dFdy(q);
	vec4 c = vec4(0.0);
	if (w.x > 0.0) {
		c += textureGrad(macchie, q.zy + 0.37, dx.zy, dy.zy) * w.x;
	}
	if (w.y > 0.0) {
		c += textureGrad(macchie, q.xz + 0.71, dx.xz, dy.xz) * w.y;
	}
	if (w.z > 0.0) {
		c += textureGrad(macchie, q.xy, dx.xy, dy.xy) * w.z;
	}
	return c;
}

// Le stesse macchie senza orli, per cio' che deve sfumare: una copia ridotta del foglio, morbida anche da vicino.
vec4 velo(vec3 p, vec3 n, float metri) {
	vec3 w = pow(abs(n), vec3(4.0));
	vec3 q = p / metri;
	return (textureLod(macchie, q.zy + 0.37, 5.0) * w.x + textureLod(macchie, q.xz + 0.71, 5.0) * w.y + textureLod(macchie, q.xy, 5.0) * w.z) / (w.x + w.y + w.z);
}

void marea(inout Riva s, vec3 p, vec3 faccia, float forza) {
	vec4 m1 = macchia(p, faccia, 2.9);
	vec4 m2 = macchia(p + 0.25, faccia, 0.83);
	float e = p.y - linea_alghe(p.z) + (velo(p, faccia, 2.9).g - 0.5) * 0.30 + (m2.g - 0.5) * 0.05;
	float fine = m2.b * 0.6 + m1.b * 0.4;
	vec4 v = velo(p, faccia, 2.9);
	vec4 v2 = velo(p + 0.25, faccia, 1.3);
	// la pietra comanda gli orli: nelle fessure l'umido sale, sugli spigoli asciutti si ferma prima
	float cavo = clamp((0.92 - s.ombra) * 1.6, 0.0, 1.0);
	float poro = 0.5 - clamp(dot(s.colore, vec3(0.45, 0.45, 0.1)) * 2.4, 0.0, 1.0);
	e -= cavo * 0.16;
	// sotto la linea: pellicola di alga, pietra bagnata
	float sotto = smoothstep(0.06, -0.10, e) * forza;
	float verde = sotto * smoothstep(0.35, 0.75, m1.r * 0.6 + fine * 0.5);
	s.colore = mix(s.colore, s.colore * vec3(0.52, 0.48, 0.36), sotto * 0.85);
	s.colore = mix(s.colore, vec3(0.060, 0.066, 0.020) * (0.6 + fine), verde * 0.45);
	s.ruvido = mix(s.ruvido, 0.34 + 0.25 * fine, sotto);
	// lo spruzzo tiene scura la pietra anche piu' su, sempre meno: nessun orlo netto fra bagnato e asciutto
	float spruzzo = smoothstep(1.05, -0.05, p.y - linea_alghe(p.z) + (v.r - 0.5) * 0.8 + (v2.r - 0.5) * 0.35 + (fine - 0.5) * 0.12 - cavo * 0.30) * forza;
	s.colore *= mix(vec3(1.0), vec3(0.34, 0.33, 0.28), spruzzo * 0.90);
	// fascia nera: lichene a crosta dove arrivano solo gli spruzzi
	float alto = e + (v.g - 0.5) * 0.60 + (v2.g - 0.5) * 0.35 + (m2.b - 0.5) * 0.08 - cavo * 0.35 - poro * 0.06; // l'orlo di sopra sale e scende, dove lo spruzzo arriva di piu'
	float nera = smoothstep(-0.14, 0.06, e) * smoothstep(0.95, 0.02, alto);
	nera = smoothstep(0.15, 1.15, nera + (fine - 0.5) * 0.30 + (v2.b - 0.5) * 0.5) * forza;
	s.colore = mix(s.colore, vec3(0.026, 0.026, 0.022) * (0.55 + 0.9 * m2.a) + s.colore * 0.12, nera * 0.80);
	s.ruvido = mix(s.ruvido, 0.85, nera);
	s.lucido = mix(s.lucido, 0.10, nera);
	// balani: fitti sulla linea, radi sotto
	float folti = (smoothstep(-0.22, -0.04, e) * smoothstep(0.30, 0.0, e) * 0.70 + 0.10 * sotto) * smoothstep(0.30, 0.75, mix(v.b, v2.g, 0.5) + (fine - 0.5) * 0.12) * forza;
	if (folti > 0.03) {
		vec4 c; vec3 r; float o;
		stendi(balani_colore, balani_normali, p, faccia, 0.42, c, r, o);
		float orlo = 0.10 + min(fwidth(c.a) * 1.2, 0.45); // da lontano ogni guscio e' meno di un pixel: sfuma
		float ci = smoothstep(1.0 - folti - orlo, 1.0 - folti + orlo, c.a) * step(0.12, c.a);
		s.colore = mix(s.colore * mix(1.0, 0.72, folti), mix(s.colore, c.rgb * 0.46, 0.85), ci);
		s.normale = normalize(mix(s.normale, faccia, ci * 0.5) + r * ci * 1.0);
		s.ruvido = mix(s.ruvido, 0.72, ci);
		s.lucido = mix(s.lucido, 0.35, ci);
		s.ombra *= mix(1.0, o, ci);
	}
	// licheni: all'asciutto, più fitti dove la pietra guarda il cielo
	float asciutto = smoothstep(0.34, 0.72, e) * licheni_quanti * (0.55 + 0.45 * smoothstep(-0.2, 0.7, faccia.y)) * smoothstep(0.32, 0.62, m1.r * 0.62 + m1.g * 0.42) * forza;
	if (asciutto > 0.03) {
		vec4 c; vec3 r; float o;
		stendi(licheni_colore, licheni_normali, p, faccia, 0.95, c, r, o);
		float ci = smoothstep(1.0 - asciutto - 0.03, 1.0 - asciutto + 0.03, c.a) * step(0.12, c.a);
		s.colore = mix(s.colore, c.rgb * 0.92, ci * 0.94);
		s.normale = normalize(s.normale + r * ci * 0.8);
		s.ruvido = mix(s.ruvido, 0.95, ci);
		s.ombra *= mix(1.0, o, ci);
	}
}
