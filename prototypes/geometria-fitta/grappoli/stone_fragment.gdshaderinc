// PROTOTYPE - NOT FOR PRODUCTION
void fragment() {
	float open = COLOR.r;
	float tint = COLOR.g;
	vec3 stone = mix(vec3(0.30, 0.27, 0.24), vec3(0.47, 0.42, 0.34), smoothstep(0.15, 1.0, tint));
	stone = mix(vec3(0.23, 0.21, 0.18), stone, step(0.1, tint));
	stone *= 0.86 + 0.28 * grain(UV * 26.0) * (0.7 + 0.6 * grain(UV * 90.0));
	stone *= mix(0.42, 1.0, open);
	ALBEDO = stone;
	ROUGHNESS = 0.88;
	SPECULAR = 0.3;
	AO = mix(0.45, 1.0, open);
	if (debug_view == 1) {
		ALBEDO = vec3(0.0);
		EMISSION = vec3(1.0);
		AO = 1.0;
	} else if (debug_view == 2) {
		ALBEDO = 0.25 + 0.75 * fract(vec3(0.61, 0.37, 0.83) * COLOR.b * 91.7 + vec3(0.1, 0.5, 0.8));
	}
}
