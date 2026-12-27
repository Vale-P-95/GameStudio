// PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
// Vertici che scivolano: ogni vertice sa dove finisce nel livello seguente e ci arriva, in funzione della sola
// distanza dalla camera principale, prima che Godot cambi indice di LOD. Va chiamata in vertex() di ogni passata:
// prepass, colore e ombre usano la stessa funzione e la stessa camera, quindi la stessa forma.
//
//   void vertex() {
//       quanto = scivola(VERTEX, NORMAL, TANGENT, BINORMAL, UV, CUSTOM0, CUSTOM1, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
//   }
//
// CUSTOM0 = 3 float usati come sacchi di 30 bit piu un segno, CUSTOM1 = uv meta 2x16 bit (vedi scivola.cpp).

uniform vec3 origine; // angolo della griglia a 16 bit dell'oggetto intero
uniform vec3 passo; // lato di una cella della griglia
uniform vec2 uv_origine = vec2(0.0); // riquadro delle UV
uniform vec2 uv_lato = vec2(1.0);
uniform float chiave[9]; // errore (m) a cui si passa al livello k
uniform float diametro[9]; // quanto lontano può stare un vertice dal punto più vicino del suo pezzo
uniform float fine = 0.995; // lo scivolamento si chiude appena prima dello scambio
uniform float pixel_metro = 1247.0; // pixel per metro a un metro / soglia di LOD: come li calcola Godot
instance uniform vec2 taratura = vec2(1.0); // per oggetto: lod_bias usato, e quanto la rotazione allarga le scatole dei pezzi
uniform float fascia : hint_range(0.05, 1.0) = 0.45; // larghezza massima dello scivolamento, in frazione della distanza di scambio
uniform float scorre = 1.0; // 0 = scambio secco, per confronto

vec3 da_ottaedro(uvec2 o) {
	vec2 f = vec2(o) / 4095.0 * 2.0 - 1.0;
	vec3 n = vec3(f, 1.0 - abs(f.x) - abs(f.y));
	float t = max(-n.z, 0.0);
	n.xy += mix(vec2(t), vec2(-t), greaterThanEqual(n.xy, vec2(0.0)));
	return normalize(n);
}

// Restituisce quanto è scivolato il vertice, 0..1.
float scivola(inout vec3 vertice, inout vec3 normale, inout vec3 tangente, inout vec3 binormale, inout vec2 uv, vec4 c0, vec4 c1, mat4 modello, vec3 camera) {
	// La griglia intera evita differenze di un bit fra la posizione propria e la meta decodificata.
	vec3 q = round((vertice - origine) / passo);
	vertice = origine + q * passo;
	uv = uv_origine + uv * uv_lato;
	uvec3 b = floatBitsToUint(c0.xyz);
	uint k = b.x >> 31u | (b.y >> 31u) << 1u | (b.z >> 31u) << 2u;
	if (k == 7u) {
		return 0.0; // resta fino all'ultimo livello
	}
	float scala = sqrt(max(dot(modello[0].xyz, modello[0].xyz), max(dot(modello[1].xyz, modello[1].xyz), dot(modello[2].xyz, modello[2].xyz))));
	float pm = pixel_metro * taratura.x;
	float d = distance((modello * vec4(vertice, 1.0)).xyz, camera) / (pm * scala);
	float termine = chiave[k + 1u] * fine;
	// non prima che tutto il pezzo sia passato al livello k (condizione per non avere crepe), poi il più tardi possibile
	float inizio = max(k == 0u ? 0.0 : chiave[k] + diametro[k] * taratura.y / pm, termine * (1.0 - fascia));
	float quanto = clamp((d - inizio) / (termine - inizio), 0.0, 1.0) * scorre;
	if (quanto > 0.0) {
		b = (b & uvec3(0x7fffffffu)) - uvec3(64u << 23u);
		vec3 q1 = vec3(b & uvec3(65535u));
		uvec3 alto = (b >> uvec3(16u)) & uvec3(255u);
		uint n24 = alto.x | alto.y << 8u | alto.z << 16u;
		vec3 n1 = da_ottaedro(uvec2(n24 & 4095u, n24 >> 12u));
		uvec3 cima = b >> uvec3(24u);
		uint gradi = cima.x | cima.y << 6u | cima.z << 12u;
		// tangente meta: angolo attorno a n1 nella base di Duff e altri 2017, la stessa del costruttore
		float a = (float(gradi & 65535u) / 65535.0 - 0.5) * TAU, lato = n1.z >= 0.0 ? 1.0 : -1.0, h = -1.0 / (lato + n1.z), m = n1.x * n1.y * h;
		vec3 t1 = vec3(1.0 + lato * n1.x * n1.x * h, lato * m, -lato * n1.x) * cos(a) + vec3(m, lato + n1.y * n1.y * h, -n1.y) * sin(a);
		vec3 b1 = cross(n1, t1) * ((gradi >> 16u) == 0u ? 1.0 : -1.0);
		uvec4 w = uvec4(c1 * 255.0 + 0.5);
		vec2 uv1 = uv_origine + vec2(uvec2(w.x | w.y << 8u, w.z | w.w << 8u)) / 65535.0 * uv_lato;
		if (quanto >= 1.0) { // esatto: stessi numeri interi del vertice del livello seguente
			q = q1;
			normale = n1;
			tangente = t1;
			binormale = b1;
			uv = uv1;
		} else {
			q = mix(q, q1, quanto);
			normale = normalize(mix(normale, n1, quanto) + 1e-6);
			tangente = normalize(mix(tangente, t1, quanto) + 1e-6);
			binormale = normalize(mix(binormale, b1, quanto) + 1e-6);
			uv = mix(uv, uv1, quanto);
		}
		vertice = origine + q * passo;
	}
	return quanto;
}
