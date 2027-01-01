shader_type spatial;
render_mode cull_back, depth_draw_never;
// Un getto che cade: corda di vetro liscia in alto, che si strozza e si spezza scendendo.
// UV.y = tempo di caduta (s): chi guarda TIME - UV.y segue la stessa acqua mentre accelera.
// UV2 = quanta caduta e' passata (0-1), raggio (m).
uniform sampler2D schermo : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D macchie : filter_linear_mipmap, repeat_enable;
// Strozzature al secondo: oltre la meta' dei fotogrammi sembrerebbero ferme o salire.
uniform float battiti = 13.0;
// Da che punto della caduta il filo comincia a spezzarsi, e dove e' tutto gocce.
uniform vec2 rottura = vec2(0.35, 1.25);
varying float acqua;
varying float rotto;
varying float pancia;

float onda(float q) {
	return 0.5 * sin(q * 6.283) + 0.3 * sin(q * 9.71 + 1.3) + 0.2 * sin(q * 15.3 + 4.1);
}

void vertex() {
	acqua = TIME - UV.y;
	float q = acqua * battiti + MODEL_MATRIX[3].x;
	rotto = smoothstep(rottura.x, rottura.y, UV2.x);
	pancia = onda(q);
	float quanto = mix(0.07, 1.15, rotto);
	float grosso = max(1.0 + quanto * pancia, 0.12);
	VERTEX += NORMAL * UV2.y * (grosso - 1.0);
	// l'aria e il labbro di pietra la fanno oscillare appena
	VERTEX.xz += UV2.x * UV2.x * 0.011 * vec2(sin(acqua * 23.0), cos(acqua * 31.0 + 1.0));
}

void fragment() {
	// costole lungo il filo: scorrono con l'acqua e girano piano attorno
	vec2 dove = vec2(UV.x * 2.0 + UV.y * 0.5, acqua * 1.9);
	float a = texture(macchie, dove).g - texture(macchie, dove + vec2(0.05, 0.0)).g;
	float b = texture(macchie, dove).b - texture(macchie, dove + vec2(0.0, 0.05)).b;
	vec3 n = normalize(NORMAL + (vec3(1.0, 0.0, 0.0) * a + vec3(0.0, 1.0, 0.0) * b) * mix(0.9, 2.2, rotto));
	float fronte = clamp(dot(n, VIEW), 0.0, 1.0);
	float f = 0.02 + 0.98 * pow(1.0 - fronte, 5.0);
	// un cilindro d'acqua e' una lente: dietro si vede rovesciato, e ai bordi si vede lontano
	vec2 piega = -n.xy * (0.035 + 0.05 * (1.0 - fronte)) / max(-VERTEX.z * 0.5, 0.5);
	vec3 dietro = textureLod(schermo, clamp(SCREEN_UV + piega * vec2(1.0, -1.0), vec2(0.001), vec2(0.999)), 1.0).rgb;
	// aria dentro l'acqua, dove il filo si strappa
	float aria = rotto * smoothstep(0.50, 0.80, texture(macchie, vec2(UV.x, acqua * 2.6)).g + 0.20 * pancia);
	float orlo = smoothstep(0.0, 0.30, fronte);
	ALBEDO = mix(vec3(f), vec3(0.82, 0.86, 0.87), aria * 0.55);
	METALLIC = 1.0 - aria * 0.55;
	ROUGHNESS = mix(0.06, 0.35, aria);
	NORMAL = n;
	EMISSION = dietro * mix(0.62, 0.94, orlo) * (1.0 - f) * (1.0 - aria * 0.55);
	ALPHA = mix(1.0, smoothstep(-0.95, -0.55, pancia), rotto);
}
