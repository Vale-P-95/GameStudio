// Vertici che scivolano: ogni vertice sa dove finisce nel livello seguente e ci arriva, in funzione della sola
// distanza dalla camera principale, prima che Godot cambi indice di LOD. Va chiamata in vertex() di ogni passata:
// prepass, colore e ombre usano la stessa funzione e la stessa camera, quindi la stessa forma.
//
//   void vertex() {
//       quanto = scivola(VERTEX, NORMAL, UV, CUSTOM0, CUSTOM1, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
//   }

uniform vec3 origine; // angolo della griglia a 16 bit dell'oggetto intero
uniform vec3 passo; // lato di una cella della griglia
uniform float chiave[9]; // errore (m) a cui si passa al livello k
uniform float diametro[9]; // quanto lontano può stare un vertice dal punto più vicino del suo pezzo
uniform float fine = 0.995; // lo scivolamento si chiude appena prima dello scambio
uniform float pixel_metro = 1247.0; // pixel per metro a un metro / soglia di LOD * lod_bias: come li calcola Godot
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
float scivola(inout vec3 vertice, inout vec3 normale, inout vec2 uv, vec4 c0, vec4 c1, mat4 modello, vec3 camera) {
	// La griglia intera evita differenze di un bit fra la posizione propria e la meta decodificata.
	vec3 q = round((vertice - origine) / passo);
	vertice = origine + q * passo;
	uint k = uint(c0.x < 0.0) | uint(c0.y < 0.0) << 1u | uint(c0.z < 0.0) << 2u;
	if (k == 7u) {
		return 0.0; // resta fino all'ultimo livello
	}
	float scala = sqrt(max(dot(modello[0].xyz, modello[0].xyz), max(dot(modello[1].xyz, modello[1].xyz), dot(modello[2].xyz, modello[2].xyz))));
	float d = distance((modello * vec4(vertice, 1.0)).xyz, camera) / (pixel_metro * scala);
	float termine = chiave[k + 1u] * fine;
	// non prima che tutto il pezzo sia passato al livello k (condizione per non avere crepe), poi il più tardi possibile
	float inizio = max(k == 0u ? 0.0 : chiave[k] + diametro[k] / pixel_metro, termine * (1.0 - fascia));
	float quanto = clamp((d - inizio) / (termine - inizio), 0.0, 1.0) * scorre;
	if (quanto > 0.0) {
		uvec3 b = uvec3(abs(c0.xyz) + 0.5) - 1u;
		vec3 q1 = vec3(b & uvec3(65535u));
		vec3 n1 = da_ottaedro(uvec2((b.x >> 16u) | ((b.z >> 16u) & 15u) << 8u, (b.y >> 16u) | ((b.z >> 20u) & 15u) << 8u));
		uvec4 w = uvec4(c1 * 255.0 + 0.5);
		vec2 uv1 = vec2(uvec2(w.x | w.y << 8u, w.z | w.w << 8u)) / 65535.0;
		if (quanto >= 1.0) { // esatto: stessi numeri interi del vertice del livello seguente
			q = q1;
			normale = n1;
			uv = uv1;
		} else {
			q = mix(q, q1, quanto);
			normale = normalize(mix(normale, n1, quanto) + 1e-6);
			uv = mix(uv, uv1, quanto);
		}
		vertice = origine + q * passo;
	}
	return quanto;
}
