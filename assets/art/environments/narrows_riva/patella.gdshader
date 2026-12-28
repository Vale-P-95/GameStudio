shader_type spatial;
render_mode cull_disabled;
// Guscio di patella: il colore di ogni costola sta nei vertici, la grana viene dalla pietra del porto.
uniform sampler2D grana : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	ALBEDO = COLOR.rgb * mix(0.6, 1.5, texture(grana, UV).g);
	ROUGHNESS = 0.75;
	SPECULAR = 0.3;
}
