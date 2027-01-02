shader_type spatial;
// Sale marino: grani bianchi che luccicano a pochi per volta, appena rosato dove la salamoia era rossa. Nessuna immagine sua.
uniform sampler2D macchie : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D grana_normali : filter_linear_mipmap_anisotropic, repeat_enable, hint_normal;
uniform vec3 bianco : source_color = vec3(0.90, 0.885, 0.865);
uniform vec3 umido : source_color = vec3(0.80, 0.72, 0.70);
varying vec3 posto;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float caso(vec3 p) {
	return fract(sin(dot(p, vec3(12.99, 78.23, 37.72))) * 43758.55);
}

void fragment() {
	vec2 uv = posto.xz + posto.y * vec2(0.7, 0.4);
	float lontano = smoothstep(4.0, 14.0, -VERTEX.z);
	vec4 m = texture(macchie, uv / 1.7);
	float fine = texture(macchie, uv / 0.13).g;
	vec3 c = mix(umido, bianco, smoothstep(0.80, 0.98, COLOR.r + (m.g - 0.5) * 0.22));
	ALBEDO = c * (1.0 - 0.22 * (1.0 - fine) * (1.0 - lontano)) * mix(0.90, 1.0, COLOR.r);
	vec3 g = texture(grana_normali, uv / 0.35).xyz * 2.0 - 1.0;
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(g.x, 0.0, -g.y, 0.0)).xyz * 0.55 * (1.0 - 0.7 * lontano));
	// i cristalli: uno su tanti guarda il sole giusto
	vec3 cella = floor(posto * 260.0);
	float luccica = step(0.985, caso(cella)) * (1.0 - smoothstep(2.0, 7.0, -VERTEX.z));
	ROUGHNESS = mix(0.78, 0.18, luccica);
	SPECULAR = mix(0.45, 1.0, luccica);
	BACKLIGHT = vec3(0.10, 0.095, 0.09);
}
