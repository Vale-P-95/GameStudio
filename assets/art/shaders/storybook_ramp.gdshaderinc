// The three-tone light of the storybook lands: violet shadow, warm paper middle, golden light.
// Include it in a spatial shader that has no light() of its own.
uniform vec3 shadow_tint : source_color = vec3(0.60, 0.56, 0.74);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 light_tint = vec3(1.36, 1.27, 1.10);

void light() {
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * seen;
	vec3 tone = mix(shadow_tint, mid_tint, smoothstep(0.10, 0.32, lit));
	tone = mix(tone, light_tint, smoothstep(0.48, 0.78, lit));
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
