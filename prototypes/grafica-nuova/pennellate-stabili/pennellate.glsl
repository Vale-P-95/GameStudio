#[vertex]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// Un triangolo che copre lo schermo, senza buffer di vertici.
void main() {
	vec2 uv = vec2((gl_VertexIndex << 1) & 2, gl_VertexIndex & 2);
	gl_Position = vec4(uv * 2.0 - 1.0, 0.0, 1.0);
}

#[fragment]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// Pennellate frattali ancorate alle superfici. Letture per pixel:
// cielo e vicino: 1 (profondita'); lontano: profondita', normale e 2..6 del foglio.
// Il colore non si legge: esce un moltiplicatore e lo applica la fusione, anche con MSAA.

layout(location = 0) out vec4 uscita;
layout(set = 0, binding = 1) uniform sampler2D profondita;
layout(set = 0, binding = 2) uniform sampler2D normali;
layout(set = 0, binding = 3) uniform sampler2D foglio;

layout(set = 0, binding = 4, std140) uniform Dati {
	mat4 inversa;       // lente -> vista
	mat4 camera;        // vista -> mondo
	vec4 schermo;       // larghezza, altezza, pixel a 1 m, lato del foglio a 1 m
	vec4 distanze;      // inizio, salita, nebbia, taglio minimo
	vec4 luce;          // tinta in luce, forza
	vec4 ombra;         // tinta in ombra, forza della tinta
	vec4 modi;          // modo, peso del fianco, incollate allo schermo
	vec4 sole;          // verso il sole (mondo), azimut in radianti del disegno al suolo
} d;

vec3 in_vista(vec2 pixel, float z) {
	vec4 p = d.inversa * vec4(pixel / d.schermo.xy * 2.0 - 1.0, z, 1.0);
	return p.xyz / p.w;
}

float letture = 0.0;

// Due ottave di un piano del foglio. `uv`, `dx`, `dy` in metri; `lato` in metri.
// Rende (valore, fianco) in -1..1.
vec2 due_ottave(vec2 uv, vec2 dx, vec2 dy, float lato, bool steso) {
	float livello = log2(lato);
	float i = floor(livello);
	float f = livello - i;
	vec2 s[2];
	for (int k = 0; k < 2; k++) {
		float o = i + float(k);
		float passo = exp2(-o);
		// Ogni ottava ha il suo spostamento, per non ripetere lo stesso disegno.
		vec2 sposta = fract(vec2(o * 0.7548776662, o * 0.5698402909));
		vec4 t = textureGrad(foglio, uv * passo + sposta, dx * passo, dy * passo);
		s[k] = steso ? t.ba : t.rg;
		letture += 1.0;
	}
	return (mix(s[0], s[1], f) - 0.5) * 2.0;
}

void main() {
	ivec2 px = ivec2(gl_FragCoord.xy);
	float z = texelFetch(profondita, px, 0).r;
	int modo = int(d.modi.x + 0.5);
	if (z <= 0.0) { // cielo
		discard;
	}
	vec2 centro = vec2(px) + 0.5;
	vec3 vista = in_vista(centro, z);
	float distanza = length(vista);
	float quanto = smoothstep(d.distanze.x, d.distanze.x + d.distanze.y, distanza);
	quanto *= exp(-d.distanze.z * distanza);
	if (quanto <= 0.001 && modo == 0) {
		discard;
	}
	vec3 n_vista = normalize(texelFetch(normali, px, 0).xyz * 2.0 - 1.0);
	mat3 base = mat3(d.camera);
	vec3 n = normalize(base * n_vista);
	vec3 raggio = base * vista; // dalla camera al punto, assi del mondo
	vec3 p = d.camera[3].xyz + raggio;
	vec3 verso = raggio / distanza;

	// Derivate di schermo del punto sul suo piano tangente: nessuna lettura dei vicini.
	// Il piano e' piegato verso la camera quando e' quasi di taglio.
	vec3 nn = n;
	float taglio = dot(nn, -verso);
	if (taglio < 0.25) {
		nn = normalize(nn - verso * (0.25 - taglio));
	}
	vec3 rx = base * in_vista(centro + vec2(1.0, 0.0), z);
	vec3 ry = base * in_vista(centro + vec2(0.0, 1.0), z);
	float cima = dot(raggio, nn);
	vec3 dpx = rx * (cima / min(dot(rx, nn), -1e-5)) - raggio;
	vec3 dpy = ry * (cima / min(dot(ry, nn), -1e-5)) - raggio;

	// Il lato dipende solo dalla distanza: ruotare la camera non cambia le ottave.
	float lato = d.schermo.w * distanza;
	float suolo = smoothstep(0.55, 0.82, n.y);
	float v = 0.0;

	if (d.modi.z > 0.5) {
		// Controllo negativo: foglio incollato allo schermo.
		vec2 uv = centro / (d.schermo.w / d.schermo.z);
		v = (textureLod(foglio, uv, 0.0).r - 0.5) * 2.0;
		letture += 1.0;
	} else {
		if (suolo > 0.001) {
			// Di taglio il suolo si schiaccia: si allarga il lato per non ridurlo a righe.
			float largo = lato / sqrt(max(abs(verso.y), d.distanze.w));
			// L'asse u del disegno punta verso il sole: il fianco in luce e' sempre quello.
			mat2 gira = mat2(cos(d.sole.w), -sin(d.sole.w), sin(d.sole.w), cos(d.sole.w));
			vec2 s = due_ottave(gira * p.xz, gira * dpx.xz, gira * dpy.xz, largo, true);
			v += suolo * (s.x + s.y * d.modi.y * length(d.sole.xz));
		}
		if (suolo < 0.999) {
			// Due piani verticali; la potenza alta ne lascia quasi sempre uno solo.
			vec2 w = n.xz * n.xz;
			w = w * w * w;
			w /= max(w.x + w.y, 1e-6);
			w = max(w - 0.04, 0.0);
			w = (w.x + w.y > 0.0) ? w / (w.x + w.y) : vec2(0.0, 1.0);
			float ritto = 0.0;
			if (w.x > 0.0) {
				vec2 s = due_ottave(vec2(p.z, -p.y), vec2(dpx.z, -dpx.y), vec2(dpy.z, -dpy.y), lato, false);
				ritto += w.x * (s.x + s.y * d.modi.y * d.sole.z);
			}
			if (w.y > 0.0) {
				vec2 s = due_ottave(vec2(p.x, -p.y), vec2(dpx.x, -dpx.y), vec2(dpy.x, -dpy.y), lato, false);
				ritto += w.y * (s.x + s.y * d.modi.y * d.sole.x);
			}
			v += (1.0 - suolo) * ritto;
		}
	}
	v = clamp(v * 1.35, -1.0, 1.0);

	if (modo == 1) { // dati per le misure: valore, distanza / 1000, letture, peso
		uscita = vec4(v * 0.5 + 0.5, distanza / 1000.0, (letture + 2.0) / 10.0, 1.0);
		return;
	}
	if (modo == 2) {
		uscita = vec4(n * 0.5 + 0.5, 1.0);
		return;
	}
	float a = v * quanto;
	vec3 tono = mix(vec3(1.0), a > 0.0 ? d.luce.rgb : d.ombra.rgb, min(abs(a) * d.ombra.w, 1.0));
	uscita = vec4(tono * max(1.0 + a * d.luce.w, 0.0), 1.0);
}
