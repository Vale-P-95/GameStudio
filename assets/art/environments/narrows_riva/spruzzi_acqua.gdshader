shader_type spatial;
render_mode blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled;
// Goccioline lanciate dal getto quando arriva: ognuna sale, ricade e ricomincia altrove.
// UV l'angolo del quadretto; UV2 due numeri a caso della goccia.
uniform float alto = 1.5;
uniform float largo = 0.62;
uniform float grossa = 0.0032;
varying float viva;

float caso(float n) {
	return fract(sin(n * 91.345) * 47453.545);
}

void vertex() {
	float dura = 0.16 + 0.14 * UV2.x;
	float giro = TIME / dura + UV2.y * 17.0;
	float volta = floor(giro) + UV2.x * 53.0;
	float t = fract(giro) * dura;
	float verso = caso(volta) * 6.283;
	float spinta = caso(volta + 7.3);
	vec3 lancio = vec3(cos(verso) * largo * (0.3 + spinta), dura * 4.9 * mix(0.6, alto, spinta), sin(verso) * largo * (0.3 + spinta));
	// il quadretto nasce largo 0,6 m perche' il modello abbia una misura: qui torna un punto
	vec3 centro = VERTEX - vec3((UV.x * 2.0 - 1.0) * 0.3, 0.0, (UV.y * 2.0 - 1.0) * 0.3);
	centro += lancio * t - vec3(0.0, 4.9 * t * t, 0.0);
	vec3 corsa = (VIEW_MATRIX * vec4(lancio - vec3(0.0, 9.8 * t, 0.0), 0.0)).xyz;
	vec2 lungo = normalize(corsa.xy + vec2(0.0001));
	vec2 q = UV * 2.0 - 1.0;
	float mezza = grossa * (0.5 + caso(volta + 3.1));
	vec3 v = (MODELVIEW_MATRIX * vec4(centro, 1.0)).xyz;
	v.xy += (lungo * q.y * (1.0 + 0.9 * length(corsa.xy)) + vec2(-lungo.y, lungo.x) * q.x) * mezza;
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(v, 1.0)).xyz;
	viva = smoothstep(1.0, 0.75, t / dura);
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float d = dot(q, q);
	float goccia = smoothstep(1.0, 0.6, d) * viva;
	NORMAL = normalize(vec3(q, sqrt(max(1.0 - d, 0.05))));
	// una goccia e' una lente: chiara in un punto, scura sull'orlo, quasi niente in mezzo
	float orlo = smoothstep(0.35, 0.9, d);
	float lume = smoothstep(0.35, 0.0, length(q - vec2(-0.25, -0.35)));
	ALBEDO = vec3(0.60, 0.64, 0.66) * goccia * (0.10 + 0.55 * lume);
	SPECULAR = 0.5 * goccia;
	ROUGHNESS = 0.12;
	ALPHA = goccia * (0.12 + 0.30 * orlo);
}
