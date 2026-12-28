/* Denti, gengive e lingua: a bocca chiusa la luce non entra, quindi il filo di denti fra le labbra resta scuro.
   "aperta" va da 0 a 1 insieme all'espressione jawOpen. */
shader_type spatial;
uniform vec3 tinta : source_color = vec3(0.8);
uniform float ruvido : hint_range(0.0, 1.0) = 0.2;
instance uniform float aperta : hint_range(0.0, 1.0) = 0.0;
void fragment() {
	float luce = mix(0.07, 1.0, smoothstep(0.0, 0.35, aperta));
	ALBEDO = tinta * luce;
	ROUGHNESS = ruvido;
	SPECULAR = 0.5 * luce;
	AO = luce;
}
