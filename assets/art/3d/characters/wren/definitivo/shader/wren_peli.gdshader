/* Ciglia e sopracciglia di Wren. Un pelo e' piu' sottile di un pixel: disegnato come triangolo pieno diventa una fila di
   puntini, anche con MSAA, perche' la pelle con diffusione passa da un'immagine a parte. Qui il filo non scende mai sotto
   un pixel e mezzo di larghezza e, quanto lo si allarga, tanto lo si rende trasparente: il bordo resta continuo.
   UV.x = lato del filo, UV.y = radice-punta, UV2.x = mezza larghezza in decimi di millimetro (39_peli_sguardo.py). */
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, specular_disabled;
uniform vec3 tinta : source_color = vec3(0.115, 0.085, 0.068);
uniform float minimo_pixel : hint_range(0.5, 3.0) = 1.5;
uniform float densita = 2.6;
varying float copertura;
void vertex() {
	vec3 p = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float pixel = 2.0 * max(-p.z, 0.01) / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float vera = UV2.x * 0.0001;
	float larga = max(vera, pixel * minimo_pixel * 0.5);
	copertura = clamp(vera / larga, 0.0, 1.0);
	VERTEX += (TANGENT / max(length(TANGENT), 1e-9)) * (larga - vera) * (UV.x * 2.0 - 1.0);
}
void fragment() {
	float bordo = 1.0 - abs(UV.x * 2.0 - 1.0);
	ALBEDO = tinta;
	ROUGHNESS = 0.9;
	// il profilo a triangolo copre meta' della striscia: si rialza per non perdere densita'
	ALPHA = clamp(copertura * densita * smoothstep(0.0, 0.7, bordo) * (1.0 - 0.45 * UV.y), 0.0, 1.0);
}
