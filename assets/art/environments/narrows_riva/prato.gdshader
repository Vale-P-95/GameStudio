shader_type spatial;
// Zolla corta di scogliera e terra battuta. Colore dei vertici: rosso = battuto, verde = quanto è verde, blu = orlo verso la roccia.
uniform sampler2D macchie : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D prato_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D prato_normali : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sentiero_colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sentiero_normali : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 posto;
varying vec3 faccia;

void vertex() {
	posto = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faccia = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec2 p = posto.xz;
	vec4 m1 = texture(macchie, p / 5.3);
	vec4 m2 = texture(macchie, p / 1.1 + 0.3);
	// lo stesso foglio due volte, girato e a un'altra misura: la ripetizione non si legge
	vec2 g = vec2(p.x * 0.80 - p.y * 0.60, p.x * 0.60 + p.y * 0.80);
	vec3 er = mix(texture(prato_colore, p / 1.7).rgb, texture(prato_colore, g / 2.6 + 0.4).rgb, smoothstep(0.35, 0.65, m1.g));
	vec3 en = texture(prato_normali, p / 1.7).xyz;
	float chiara = dot(er, vec3(0.33)) / 0.42;
	float verde = clamp(COLOR.g * 0.9 + (m1.r - 0.5) * 0.7 + (m2.b - 0.5) * 0.3, 0.0, 1.0);
	er = mix(vec3(0.200, 0.158, 0.085), vec3(0.082, 0.108, 0.034), verde) * mix(0.45, 1.25, clamp(chiara, 0.0, 1.3));
	vec3 te = mix(texture(sentiero_colore, p / 1.9).rgb, texture(sentiero_colore, g / 3.1).rgb, smoothstep(0.4, 0.6, m1.b)) * vec3(0.72, 0.66, 0.58);
	vec3 tn = texture(sentiero_normali, p / 1.9).xyz;
	float b = smoothstep(0.32, 0.68, COLOR.r + COLOR.b * 0.42 * m1.b + (m2.g - 0.5) * 0.55 + (0.5 - chiara) * 0.18);
	vec3 n = mix(en, tn, b);
	vec2 s = (n.xy * 2.0 - 1.0) * mix(1.5, 1.2, b);
	ALBEDO = mix(er, te, b);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(normalize(faccia) + vec3(s.x, 0.0, -s.y)), 0.0)).xyz);
	ROUGHNESS = 0.94;
	SPECULAR = 0.3;
	AO = n.z;
	AO_LIGHT_AFFECT = 0.35;
}
