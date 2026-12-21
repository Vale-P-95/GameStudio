// paper_post.gdshader
// Un solo passaggio a schermo intero per la "resa leggera 04": pigmento che si accumula nelle ombre,
// grana di carta fissa sullo schermo, tinta carta nelle luci e vignettatura morbida.
// Riaccordato il 21/12/2026 (grana, tinta carta e vignetta ridotte: la carta non deve spegnere i colori).
// Uso: ColorRect a schermo intero in un CanvasLayer con un ShaderMaterial. Obiettivo: <= 1,5 ms a 1080p su GTX 1660 Super.
shader_type canvas_item;

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform float pigment : hint_range(0.0, 1.0) = 0.30;
uniform float grain_strength : hint_range(0.0, 0.3) = 0.035;
uniform float grain_size : hint_range(1.0, 8.0) = 2.0;
uniform vec3 paper_tint : source_color = vec3(1.0, 0.965, 0.88);
uniform float paper_mix : hint_range(0.0, 1.0) = 0.07;
uniform float vignette : hint_range(0.0, 1.0) = 0.12;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float grain_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1, 0)), f.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec3 c = textureLod(screen_tex, SCREEN_UV, 0.0).rgb;
	float luma = dot(c, vec3(0.299, 0.587, 0.114));
	// Pigmento: nelle ombre il colore si addensa e si satura
	c = mix(c, c * c * 1.25, pigment * (1.0 - luma));
	// Grana: due scale di rumore, ferma sullo schermo come un foglio sotto la scena
	vec2 p = FRAGCOORD.xy / grain_size;
	float g = grain_noise(p) * 0.6 + grain_noise(p * 0.31 + 17.0) * 0.4;
	c *= 1.0 + (g - 0.5) * grain_strength * 2.0;
	c = mix(c, c * paper_tint, paper_mix);
	vec2 q = (SCREEN_UV - 0.5) * vec2(SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x, 1.0);
	c *= 1.0 - vignette * smoothstep(0.35, 0.95, length(q));
	COLOR = vec4(c, 1.0);
}
