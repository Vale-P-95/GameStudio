/* Bulbo di Wren: iride incavata nella forma, luce raccolta dalla cornea sul lato opposto.
   La cornea e' una superficie a parte (wren_cornea). */
shader_type spatial;
uniform sampler2D colore : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float raggio_iride = 0.262;
uniform float raccolta : hint_range(0.0, 3.0) = 0.9;
varying float iride;
void fragment() {
	vec2 q = UV - 0.5;
	float r = length(q);
	iride = 1.0 - smoothstep(raggio_iride * 0.92, raggio_iride * 1.04, r);
	vec3 c = texture(colore, UV).rgb;
	// bordo scuro dell'iride e ombra delle palpebre sul bianco
	c *= mix(1.0, 0.72, smoothstep(0.75, 1.0, r / raggio_iride) * iride);
	c *= mix(vec3(1.0), vec3(0.78, 0.68, 0.64), smoothstep(0.30, 0.56, r) * (1.0 - iride));
	c *= mix(vec3(0.84, 0.82, 0.80), vec3(1.0), iride);
	// il bulbo sta in fondo alle palpebre: la luce del cielo cala verso l'orlo, di piu' in alto
	float orlo = q.y < 0.0 ? -q.y / 0.25 : q.y / 0.32;
	float chiuso = 1.0 - 0.72 * smoothstep(0.35, 1.0, max(orlo, abs(q.x) / 0.47));
	AO = chiuso * 0.82;
	AO_LIGHT_AFFECT = 0.7;
	ALBEDO = c;
	ROUGHNESS = mix(0.38, 0.6, iride);
	SPECULAR = 0.25 * (1.0 - iride);
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float d = clamp((nl + 0.25) / 1.25, 0.0, 1.0);
	float opposto = clamp(1.0 - nl, 0.0, 1.0) * clamp(dot(VIEW, LIGHT) + 0.6, 0.0, 1.0);
	DIFFUSE_LIGHT += (mix(d, clamp(nl, 0.0, 1.0) + opposto * raccolta * 0.5, iride)) * ATTENUATION * LIGHT_COLOR / PI;
}
