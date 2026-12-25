// PROTOTYPE - NOT FOR PRODUCTION
// The colours of TavolozzaSuolo (tavolozza.gd). Defaults are the same.
uniform vec3 terra : source_color = vec3(0.52, 0.42, 0.33);
uniform vec3 sentiero : source_color = vec3(0.63, 0.53, 0.43);
uniform vec3 sasso_caldo : source_color = vec3(0.62, 0.54, 0.45);
uniform vec3 sasso_freddo : source_color = vec3(0.58, 0.56, 0.52);
uniform vec3 lichene : source_color = vec3(0.68, 0.70, 0.55);
uniform vec3 foglia_ruggine : source_color = vec3(0.66, 0.43, 0.27);
uniform vec3 foglia_ocra : source_color = vec3(0.78, 0.63, 0.40);
uniform vec3 foglia_bruna : source_color = vec3(0.50, 0.38, 0.29);
uniform vec3 foglia_oliva : source_color = vec3(0.60, 0.59, 0.38);
uniform vec3 corteccia_scura : source_color = vec3(0.44, 0.35, 0.28);
uniform vec3 corteccia_chiara : source_color = vec3(0.70, 0.60, 0.50);
uniform vec3 trifoglio : source_color = vec3(0.36, 0.52, 0.27);
uniform vec3 filo : source_color = vec3(0.52, 0.57, 0.28);

// Dry leaf by chance: a slow walk through four colours, then lighter and darker ones.
vec3 leaf_colour(float chance) {
	float pick = chance * 4.0;
	vec3 paint = mix(foglia_ruggine, foglia_ocra, smoothstep(0.3, 1.2, pick));
	paint = mix(paint, foglia_bruna, smoothstep(1.3, 2.2, pick));
	paint = mix(paint, foglia_oliva, smoothstep(3.4, 3.8, pick));
	return paint * (0.74 + 0.46 * fract(chance * 17.0));
}
