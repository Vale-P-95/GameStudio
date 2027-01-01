shader_type spatial;
render_mode blend_premul_alpha, cull_back, depth_draw_never;
// Un velo sottile che scende aderente alla pietra: la scurisce, e si vede solo dove luccica.
// UV.x da un fianco all'altro, UV.y metri percorsi; UV2.x metri dal mezzo, UV2.y quanto manca in fondo (0-1).
uniform sampler2D macchie : filter_linear_mipmap, repeat_enable;
// Mezza larghezza dell'acqua che corre (m): il resto e' pietra bagnata.
uniform float corre = 0.085;
// Quanta aria porta: bianco sulle creste, per un trabocco abbondante in piena luce.
uniform float aria : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	float piano = texture(macchie, vec2(UV2.x * 1.3, UV.y * 0.55)).r - 0.5;
	float serpe = (texture(macchie, vec2(0.37, UV.y * 0.45)).g - 0.5) * 0.10;
	float lato = abs(UV2.x + serpe);
	float orlo = corre * (0.75 + 1.1 * (texture(macchie, vec2(UV2.x * 0.2 + 0.6, UV.y * 0.9 - TIME * 0.03)).b - 0.3));
	float acqua = smoothstep(orlo, orlo * 0.55, lato);
	float umido = smoothstep(0.95, 0.30, abs(UV.x * 2.0 - 1.0) + piano * 1.1) * smoothstep(1.0, 0.70, abs(UV.x * 2.0 - 1.0)) * smoothstep(0.0, 0.05, UV.y);
	// increspature che scendono in fretta, allungate nel verso della corsa
	vec2 q = vec2(UV2.x * 4.5, UV.y * 1.1 - TIME * 0.75);
	vec2 q2 = vec2(UV2.x * 2.2 + 0.3, UV.y * 0.6 - TIME * 0.5);
	float a = texture(macchie, q, 1.5).g - texture(macchie, q + vec2(0.06, 0.0), 1.5).g + texture(macchie, q2, 1.5).b - texture(macchie, q2 + vec2(0.06, 0.0), 1.5).b;
	float b = texture(macchie, q, 1.5).g - texture(macchie, q + vec2(0.0, 0.06), 1.5).g + texture(macchie, q2, 1.5).b - texture(macchie, q2 + vec2(0.0, 0.06), 1.5).b;
	vec3 giu = normalize((VIEW_MATRIX * vec4(0.0, -1.0, 0.0, 0.0)).xyz);
	vec3 fianco = normalize(cross(NORMAL, giu));
	NORMAL = normalize(NORMAL + (fianco * a + giu * b) * mix(0.25, 0.9, acqua));
	// fili d'aria lunghi e morbidi, non macchie
	float cresta = smoothstep(0.44, 0.80, texture(macchie, vec2(UV2.x * 4.0, UV.y * 0.45 - TIME * 0.38), 2.0).g * 0.6 + texture(macchie, vec2(UV2.x * 2.3 + 0.4, UV.y * 0.25 - TIME * 0.22), 2.0).b * 0.55);
	float bianco = aria * acqua * (0.10 + 0.90 * cresta);
	ALBEDO = vec3(0.72, 0.77, 0.78) * bianco;
	SPECULAR = mix(0.25, 0.5, acqua) * max(umido, acqua);
	ROUGHNESS = mix(0.30, 0.13, acqua);
	ALPHA = max(max(umido * 0.42, acqua * 0.34), bianco);
	float piede = smoothstep(1.0, 0.90, UV2.y); // in fondo si perde, senza un taglio
	ALPHA *= piede;
	ALBEDO *= piede;
	SPECULAR *= piede;
}
