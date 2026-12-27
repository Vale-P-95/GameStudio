// PROTOTYPE - NOT FOR PRODUCTION
// Trunks and mannequin of the test scene: nothing to do with the technique.
shader_type spatial;
uniform vec3 dark : source_color = vec3(0.36, 0.26, 0.19);
uniform vec3 pale : source_color = vec3(0.62, 0.50, 0.39);
void fragment() {
	ALBEDO = mix(dark, pale, COLOR.r);
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
}
