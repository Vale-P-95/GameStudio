shader_type spatial;
render_mode cull_disabled;
// Fronde bagnate: lucide, con la luce che le attraversa. Vertici: rosso = tono, verde = 0 radice / 1 punta, blu = fase.
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normali : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float bagnate : hint_range(0.0, 1.0) = 0.8;

void fragment() {
	vec4 c = texture(colore, UV, -0.9);
	vec3 t = texture(normali, UV, -0.5).xyz;
	vec2 n = (t.xy * 2.0 - 1.0) * 1.2;
	bool rossa = UV.x > 0.813; // l'alga rossa e' la piu' lucida: pare laccata, con la lamina liscia
	n *= rossa ? 0.45 : 1.0;
	NORMAL = normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL);
	// da lontano il ritaglio si assottiglia: si compensa con il livello di mipmap
	vec2 px = UV * vec2(textureSize(colore, 0));
	float liv = max(-0.9 + 0.5 * log2(max(dot(dFdx(px), dFdx(px)), dot(dFdy(px), dFdy(px)))), 0.0);
	ALPHA = clamp((c.a * (1.0 + liv * 0.04) - 0.5) / max(fwidth(c.a), 0.0001) + 0.5, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	float fondo = mix(0.35, 1.0, smoothstep(0.0, 0.45, COLOR.g)); // vicino all'attacco le altre fronde fanno ombra
	ALBEDO = c.rgb * COLOR.r * fondo;
	ROUGHNESS = min(mix(0.75, 0.30, bagnate) + liv * 0.07, 0.8); // da lontano mille lampi diventano un velo
	SPECULAR = 0.30 * fondo;
	if (rossa) {
		ROUGHNESS -= 0.10;
		SPECULAR = 0.22 * fondo;
		ALBEDO *= 0.72;
	}
	BACKLIGHT = c.rgb * t.z * 0.50 * fondo;
	AO = fondo;
	AO_LIGHT_AFFECT = 0.4;
}
