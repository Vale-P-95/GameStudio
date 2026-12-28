/* Cornea e velo umido: aggiunge solo i riflessi, senza coprire l'iride. In alto palpebra e ciglia coprono il cielo. */
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_back, shadows_disabled;
void fragment() {
	ALBEDO = vec3(0.0);
	ROUGHNESS = 0.09;
	// raggio riflesso verso l'alto: lo fermano l'arcata, la palpebra e le ciglia
	vec3 su = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
	float coperto = max(smoothstep(0.05, 0.55, su.y), smoothstep(0.40, 0.26, UV.y));
	AO = mix(1.0, 0.18, coperto);
	SPECULAR = 0.42;
	ALPHA = 1.0;
}
