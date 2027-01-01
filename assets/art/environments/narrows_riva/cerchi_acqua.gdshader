shader_type spatial;
render_mode blend_premul_alpha, cull_disabled, depth_draw_never;
// Dove il getto entra nell'acqua: cerchi che si allargano e, in mezzo, bolle che nascono e spariscono.
// Sta sopra lo specchio della pozza, e sparisce dove sotto non c'e' acqua.
uniform sampler2D fondo : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D macchie : filter_linear_mipmap, repeat_enable;
// Quanto e' largo il disco: UV2.x del modello (m).

void fragment() {
	float raggio = UV2.x;
	vec2 p = (UV * 2.0 - 1.0) * raggio;
	float d = length(p);
	vec2 via = p / max(d, 0.001);
	float storto = texture(macchie, p * 1.7 + TIME * vec2(0.05, 0.03)).g - 0.5;
	float fase = d * 150.0 - TIME * 26.0 + storto * 7.0;
	float fase2 = d * 88.0 - TIME * 19.0 - storto * 9.0;
	float forza = smoothstep(raggio, raggio * 0.35, d) * (0.35 + 0.65 * smoothstep(0.02, 0.07, d));
	float salita = (cos(fase) + 0.8 * cos(fase2)) * 0.19 * forza;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, textureLod(fondo, SCREEN_UV, 0.0).r, 1.0);
	float sotto = smoothstep(0.004, 0.03, VERTEX.z - v.z / v.w);
	// bolle a grappoli, non coriandoli: lette sfocate, fitte solo sotto il getto
	float ribolle = texture(macchie, p * 5.0 - via * TIME * 0.30, 1.5).b * 0.6 + texture(macchie, p * 8.0 + vec2(TIME * 0.4, -TIME * 0.3), 1.5).g * 0.6;
	float schiuma = smoothstep(0.46, 1.0, ribolle + 0.25 * smoothstep(0.08, 0.01, d)) * smoothstep(0.13, 0.02, d + storto * 0.06) * sotto;
	vec3 n = normalize(vec3(-via.x * salita, 1.0, -via.y * salita));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = vec3(0.60, 0.64, 0.65) * schiuma * 0.7;
	SPECULAR = 0.5 * forza * sotto;
	ROUGHNESS = 0.06 + 0.4 * schiuma;
	ALPHA = clamp(schiuma * 0.75 + abs(salita) * 0.5 * sotto, 0.0, 1.0);
}
