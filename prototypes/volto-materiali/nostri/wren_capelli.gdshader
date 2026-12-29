/* Ciocche di Wren: variazione per capello, due riflessi lungo il capello (quello bianco e quello del colore) e luce che
   attraversa le punte. */
shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha;
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D dati : filter_linear_mipmap, repeat_disable;
uniform float saturazione = 0.95;
uniform vec3 centro_testa = vec3(0.0, 1.679, -0.021);
uniform float tondo : hint_range(0.0, 1.0) = 0.65;
varying vec3 fuori;
varying float varia;
varying vec3 lungo;
varying vec3 tono;
// quanta luce passa fra le ciocche in ombra: da lontano di piu', perche' l'ombra non distingue piu' i fili
varying float filtra;
varying float lontano;
float caso(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float rumore(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(caso(i), caso(i + vec2(1.0, 0.0)), f.x), mix(caso(i + vec2(0.0, 1.0)), caso(i + vec2(1.0, 1.0)), f.x), f.y);
}
void vertex() {
	fuori = normalize(VERTEX - centro_testa);
	float distanza = distance(CAMERA_POSITION_WORLD, (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
	lontano = smoothstep(1.2, 3.0, distanza);
	filtra = mix(0.24, 0.60, lontano);
}
void fragment() {
	vec4 t = texture(colore, UV);
	vec3 d = texture(dati, UV).rgb;
	varia = d.g;
	float striscia = mix(0.30, 1.25, clamp((rumore(UV * vec2(150.0, 2.2)) - 0.20) / 0.60, 0.0, 1.0));
	vec3 c = t.rgb;
	c = mix(vec3(max(c.r, max(c.g, c.b))), c, saturazione) * mix(0.85, 1.6, d.g) * striscia * COLOR.rgb * 1.10 * vec3(0.90, 0.78, 0.68);
	// da lontano spariscono i riflessi sottili che da vicino schiariscono la massa: li rende il colore
	c *= mix(1.0, 1.6, lontano);
	ALBEDO = c;
	tono = c;
	// la massa prende luce come un volume, non come strisce piatte
	vec3 volume = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(fuori, 0.0)).xyz);
	NORMAL = normalize(mix(NORMAL * sign(dot(NORMAL, volume) + 1e-4), volume, tondo));
	lungo = normalize(BINORMAL);
	ROUGHNESS = 0.55;
	SPECULAR = 0.12;
	// da lontano le mipmap assottigliano i fili: l'alfa si rialza col livello, cosi' la ciocca non si consuma ai bordi
	float livello = max(0.0, textureQueryLod(colore, UV).x);
	// la radice si assottiglia: tagliata netta, alle tempie sembrava un bastoncino nero appoggiato sulla pelle
	float radice = smoothstep(0.0, 0.07, UV.y);
	ALPHA = clamp(t.a * (1.0 + livello * 0.18) * radice, 0.0, 1.0);
}
float lobo(vec3 t, vec3 h, float p) { float a = dot(t, h); return pow(sqrt(max(1.0 - a * a, 0.0)), p); }
void light() {
	float nl = dot(NORMAL, LIGHT);
	float d = clamp((nl + 0.35) / 1.35, 0.0, 1.0);
	// un poco di luce filtra fra le ciocche in ombra
	DIFFUSE_LIGHT += d * mix(filtra, 1.0, ATTENUATION) * LIGHT_COLOR / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float s = (varia - 0.5) * 0.25;
	vec3 primo = vec3(0.006) * lobo(normalize(lungo + NORMAL * (s - 0.10)), h, 90.0);
	vec3 secondo = pow(max(tono, vec3(0.0)), vec3(0.75)) * 0.05 * lobo(normalize(lungo + NORMAL * (s + 0.16)), h, 22.0);
	float dietro = pow(clamp(dot(VIEW, -LIGHT), 0.0, 1.0), 4.0);
	SPECULAR_LIGHT += (primo + secondo) * smoothstep(-0.2, 0.5, nl) * ATTENUATION * LIGHT_COLOR;
	SPECULAR_LIGHT += sqrt(max(tono, vec3(0.0))) * dietro * 0.10 * ATTENUATION * LIGHT_COLOR;
}
