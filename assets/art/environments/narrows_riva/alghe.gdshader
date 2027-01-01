shader_type spatial;
render_mode cull_disabled;
// Fronde bagnate: lucide, con la luce che le attraversa. Vertici: rosso = tono, verde = 0 radice / 1 punta,
// blu = fase, alfa = 1 appena uscita dall'acqua / 0 asciugata dal sole. Sul foglio: fuco, poi ulva, poi alga rossa.
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normali : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float bagnate : hint_range(0.0, 1.0) = 0.8;
uniform float riflesso = 1.0; // quanto riflettono rispetto al fuco

void fragment() {
	vec4 c = texture(colore, UV, -0.9);
	vec3 t = texture(normali, UV, -0.5).xyz;
	vec2 n = (t.xy * 2.0 - 1.0) * 1.2;
	bool rossa = UV.x > 0.813; // l'alga rossa e' la piu' lucida: pare laccata, con la lamina liscia
	bool ulva = UV.x > 0.6255 && !rossa; // una lamina sottile come un velo, tesa e bagnata
	n *= rossa ? 0.45 : (ulva ? 0.55 : 0.75);
	NORMAL = normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL);
	// da lontano il ritaglio si assottiglia: si compensa con il livello di mipmap
	vec2 px = UV * vec2(textureSize(colore, 0));
	float liv = max(-0.9 + 0.5 * log2(max(dot(dFdx(px), dFdx(px)), dot(dFdy(px), dFdy(px)))), 0.0);
	ALPHA = clamp((c.a * (1.0 + liv * 0.04) - 0.5) / max(fwidth(c.a), 0.0001) + 0.5, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	float fondo = mix(0.35, 1.0, smoothstep(0.0, 0.45, COLOR.g)); // vicino all'attacco le altre fronde fanno ombra
	float acqua = bagnate * COLOR.a;
	ALBEDO = c.rgb * COLOR.r * fondo * mix(2.3, 1.0, COLOR.a); // da asciutta schiarisce
	ROUGHNESS = min(mix(0.78, 0.16, acqua) + liv * 0.035, 0.8); // da lontano mille lampi diventano un velo
	SPECULAR = mix(0.20, 0.27, COLOR.a) * fondo * riflesso;
	if (rossa) {
		ROUGHNESS = 0.20 + liv * 0.05;
		SPECULAR = 0.22 * fondo;
		ALBEDO *= 0.72;
	}
	if (ulva) {
		// sotto la bocca dello scolo il cielo non si vede: piu' lucida di cosi' lo specchiava, e pareva azzurra
		ROUGHNESS = 0.30 + liv * 0.05;
		SPECULAR = 0.10;
		// un velo solo lascia vedere la sabbia bagnata sotto; dove e' doppia resta verde
		ALBEDO = mix(ALBEDO, vec3(0.060, 0.056, 0.036), 0.42 * t.z);
	}
	BACKLIGHT = c.rgb * t.z * (ulva ? 0.50 : 0.35) * fondo;
	AO = fondo;
	AO_LIGHT_AFFECT = 0.4;
}
