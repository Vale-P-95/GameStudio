/* Orlo bagnato delle palpebre: chiude la fessura fra pelle e bulbo. Colore e trasparenza stanno nei vertici (59_palpebre_ciglia.py). */
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled;
void fragment() {
	ALBEDO = COLOR.rgb * vec3(0.92, 0.80, 0.78);
	ALPHA = COLOR.a;
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
	vec3 su = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
	AO = 0.05 + 0.34 * smoothstep(0.15, 0.6, dot(NORMAL, VIEW)) * smoothstep(0.16, 0.30, COLOR.r);
	SPECULAR *= smoothstep(0.10, 0.45, abs(dot(NORMAL, VIEW)));	// palpebra e ciglia coprono il cielo in alto
	AO_LIGHT_AFFECT = 0.0;
}
