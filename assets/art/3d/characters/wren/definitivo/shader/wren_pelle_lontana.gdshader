/* Pelle di Wren a distanza di gioco: stesse mappe e stessi valori di wren_pelle_viva, senza diffusione sotto la pelle.
   Oltre la distanza "spenta" i due materiali danno la stessa immagine, quindi si scambiano senza che si veda, e la scheda
   video salta il passaggio a schermo intero della diffusione. */
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rugosita : hint_roughness_g, filter_linear_mipmap, repeat_enable;
uniform sampler2D mappe : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform bool luce_vertici = false;	// mani: le dita si sovrappongono nella mappa, la loro luce sta nell'alfa dei vertici
uniform float lucido : hint_range(0.3, 1.5) = 0.86;
uniform float speculare : hint_range(0.0, 1.0) = 0.42;

void fragment() {
	vec2 m = texture(mappe, UV).rg;
	if (luce_vertici) { m.r = max(COLOR.a * COLOR.a, 0.12); }
	float chiuso = m.r * mix(1.0, m.g, 0.55);
	ALBEDO = texture(colore, UV).rgb;
	NORMAL_MAP = vec3(texture(normale, UV).xy, 1.0);
	ROUGHNESS = clamp(texture(rugosita, UV).g * lucido, 0.28, 0.85);
	SPECULAR = speculare * mix(0.35, 1.0, chiuso);
	AO = chiuso;
	AO_LIGHT_AFFECT = 0.0;
}
