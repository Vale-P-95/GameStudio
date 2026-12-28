shader_type spatial;
render_mode cull_disabled, depth_draw_never;
// Il filo che esce dallo scolo: trasparente al centro, bianco dove si rompe.
uniform sampler2D macchie : filter_linear_mipmap, repeat_enable;

void fragment() {
	float giu = 1.0 - UV.y;
	float t = TIME * 1.5;
	float corda = texture(macchie, vec2(UV.x * 0.42 + 0.1, sqrt(giu + 0.02) * 0.30 - t * 0.32)).b;
	float corda2 = texture(macchie, vec2(UV.x * 0.9 + 0.5, sqrt(giu + 0.02) * 0.55 - t * 0.55)).g;
	float bordo = smoothstep(0.0, 0.28, UV.x) * smoothstep(1.0, 0.72, UV.x);
	float bianco = smoothstep(0.52, 0.95, corda * 0.6 + corda2 * 0.45 + giu * 0.18);
	float rotto = smoothstep(0.15 + 0.35 * giu, 0.55 + 0.25 * giu, corda * 0.55 + corda2 * 0.5 + bordo * 0.35);
	ALBEDO = mix(vec3(0.30, 0.34, 0.33), vec3(0.92, 0.95, 0.96), bianco);
	ALPHA = clamp(bordo * rotto * (0.22 + 0.70 * bianco), 0.0, 1.0);
	ROUGHNESS = 0.08;
	NORMAL = normalize(NORMAL + vec3((corda - 0.5) * 1.2, (corda2 - 0.5) * 0.5, 0.0));
}
