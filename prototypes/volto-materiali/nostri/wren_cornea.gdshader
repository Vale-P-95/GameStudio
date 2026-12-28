/* Cornea e velo umido: aggiunge solo i riflessi, senza coprire l'iride. */
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_back, shadows_disabled;
void fragment() {
	ALBEDO = vec3(0.0);
	ROUGHNESS = 0.05;
	SPECULAR = 0.42;
	ALPHA = 1.0;
}
