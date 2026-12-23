// The light of Wren, after the paint of the creatures (creature_paint): full sun stays as it is,
// full shade keeps its colours instead of falling to black. Skin lets the light wrap around it and
// warms where it turns into shade; hair carries a band of shine that runs across the locks.
// Include after declaring `render_mode` and before the fragment of each shader.
group_uniforms shade;
// What the sun leaves in full shade.
uniform vec3 shade_tint : source_color = vec3(0.72, 0.65, 0.70);
// The side away from the light, compared with the side that faces it.
uniform float shade_turn : hint_range(0.0, 1.0) = 0.6;
// How far the light wraps past the terminator (skin).
uniform float wrap : hint_range(0.0, 1.0) = 0.0;
// Warm band where light turns into shade: blood under the skin.
uniform vec3 blush_edge : source_color = vec3(0.0, 0.0, 0.0);
group_uniforms;

varying float v_occlusion;
// Hair only: direction of the strands in view space and how much hair this pixel is.
varying vec3 v_strand;
varying float v_hair;
varying float v_strand_shift;
varying vec3 v_albedo;

float strand_lobe(vec3 normal, vec3 half_way, float shift, float power) {
	vec3 strand = normalize(v_strand + normal * shift);
	float along = dot(strand, half_way);
	return pow(sqrt(max(1.0 - along * along, 0.0)), power);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float wrapped = clamp((facing + wrap) / (1.0 + wrap), 0.0, 1.0);
	float sun = wrapped * ATTENUATION;
	vec3 tone = vec3(sun);
	if (LIGHT_IS_DIRECTIONAL) {
		float turned = mix(shade_turn, 1.0, facing * 0.5 + 0.5);
		vec3 floor_tone = shade_tint * turned * mix(0.6, 1.0, v_occlusion);
		tone = sqrt(tone * tone + floor_tone * floor_tone * max(1.0 - sun * sun, 0.0));
	}
	tone += blush_edge * 4.0 * sun * max(1.0 - sun, 0.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
	vec3 middle = normalize(LIGHT + VIEW);
	float lit = max(facing, 0.0) * ATTENUATION;
	if (lit > 0.0) {
		float a = max(ROUGHNESS * ROUGHNESS, 0.002);
		float along = max(dot(NORMAL, middle), 0.0);
		float spread = along * along * (a * a - 1.0) + 1.0;
		float lobe = a * a / (PI * spread * spread);
		float seen = max(dot(NORMAL, VIEW), 1e-3);
		float hidden = 0.5 / max(mix(2.0 * lit * seen, lit + seen, a), 1e-3);
		float edge = 0.04 + 0.96 * pow(1.0 - max(dot(LIGHT, middle), 0.0), 5.0);
		SPECULAR_LIGHT += LIGHT_COLOR * lit * lobe * hidden * edge * SPECULAR_AMOUNT * (1.0 - v_hair);
	}
	if (v_hair > 0.0) {
		// Also seen in the shade, softer: the locks stay readable under the trees.
		float reach = mix(0.22, 1.0, lit) * smoothstep(-0.2, 0.5, dot(NORMAL, VIEW));
		float first = strand_lobe(NORMAL, middle, v_strand_shift - 0.08, 90.0);
		float second = strand_lobe(NORMAL, middle, v_strand_shift + 0.22, 24.0);
		vec3 gloss = vec3(1.0, 0.86, 0.66) * first * 0.085 + sqrt(v_albedo) * second * 0.085;
		SPECULAR_LIGHT += LIGHT_COLOR * gloss * reach * v_hair * (1.0 / PI) * 2.0;
		// The sun from behind draws the edge of the hair, as on the concept.
		float rim = pow(1.0 - max(dot(NORMAL, VIEW), 0.0), 3.0) * clamp(0.35 - dot(LIGHT, VIEW), 0.0, 1.0);
		SPECULAR_LIGHT += LIGHT_COLOR * sqrt(v_albedo) * rim * 0.35 * ATTENUATION * v_hair;
	}
}
