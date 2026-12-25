// PROTOTYPE - NOT FOR PRODUCTION
// The light of Wren, after the paint of the creatures (creature_paint): full sun stays as it is,
// full shade keeps its colours instead of falling to black. Skin lets the light wrap around it and
// warms where it turns into shade; hair carries a band of shine that runs across the locks.
// Include after declaring `render_mode` and before the fragment of each shader.
// As today (oggi/wren_light.gdshaderinc) but for the lines marked BOUNCE.
#include "res://shaders/bounce_light.gdshaderinc"
group_uniforms shade;
uniform float bounce_trade : hint_range(0.0, 1.0) = 1.0;
// What the sun leaves in full shade.
uniform vec3 shade_tint : source_color = vec3(0.72, 0.65, 0.70);
// The same for the hair of a surface that holds both hair and skin.
uniform vec3 hair_shade_tint : source_color = vec3(0.72, 0.65, 0.70);
// The side away from the light, compared with the side that faces it.
uniform float shade_turn : hint_range(0.0, 1.0) = 0.6;
// How far the light wraps past the terminator (skin).
uniform float wrap : hint_range(0.0, 1.0) = 0.0;
// Warm band where light turns into shade: blood under the skin.
uniform vec3 blush_edge : source_color = vec3(0.0, 0.0, 0.0);
group_uniforms;

varying float v_occlusion;
varying vec3 v_bounce;
varying float v_bounce_share;
// Hair only: direction of the strands in view space and how much hair this pixel is.
varying vec3 v_strand;
varying float v_hair;
varying float v_strand_shift;
// 0 at the crown, where the strands have no one direction.
varying float v_strand_fade;
varying vec3 v_albedo;

float strand_lobe(vec3 normal, vec3 half_way, float shift, float power) {
	vec3 strand = normalize(v_strand + normal * shift);
	float along = dot(strand, half_way);
	return pow(sqrt(max(1.0 - along * along, 0.0)), power);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float around = mix(wrap, 0.15, v_hair);
	float wrapped = clamp((facing + around) / (1.0 + around), 0.0, 1.0);
	float sun = wrapped * ATTENUATION;
	vec3 tone = vec3(sun);
	if (LIGHT_IS_DIRECTIONAL) {
		float turned = mix(shade_turn, 1.0, facing * 0.5 + 0.5);
		vec3 floor_tone = mix(shade_tint, hair_shade_tint, v_hair) * turned * mix(0.6, 1.0, v_occlusion);
		floor_tone *= 1.0 - v_bounce_share;  // BOUNCE
		tone = sqrt(tone * tone + floor_tone * floor_tone * max(1.0 - sun * sun, 0.0));
		tone += v_bounce * mix(0.5, 1.0, v_occlusion);  // BOUNCE
	}
	tone += blush_edge * 4.0 * sun * max(1.0 - sun, 0.0) * (1.0 - v_hair);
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
		// Narrow soft strokes of light, also seen (fainter) in the shade.
		float reach = mix(0.2, 1.0, lit) * smoothstep(-0.1, 0.6, dot(NORMAL, VIEW)) * v_strand_fade;
		float first = strand_lobe(NORMAL, middle, v_strand_shift - 0.08, 120.0);
		float second = strand_lobe(NORMAL, middle, v_strand_shift + 0.2, 40.0);
		vec3 gloss = vec3(0.9, 0.84, 0.78) * first * 0.022 + sqrt(v_albedo) * second * 0.035;
		SPECULAR_LIGHT += LIGHT_COLOR * gloss * reach * v_hair * (1.0 / PI) * 2.0;
		// The sun from behind draws the edge of the hair, as on the concept.
		float rim = pow(1.0 - max(dot(NORMAL, VIEW), 0.0), 4.0) * clamp(0.3 - dot(LIGHT, VIEW), 0.0, 1.0);
		SPECULAR_LIGHT += LIGHT_COLOR * sqrt(v_albedo) * rim * 0.2 * ATTENUATION * v_hair;
	}
}

// The painted skin is a little orange under the warm sun of the lands: toward the concept.
vec3 natural_skin(vec3 colour) {
	float value = dot(colour, vec3(0.2126, 0.7152, 0.0722));
	return mix(vec3(value), colour, 0.8) * vec3(1.04, 1.1, 1.13);
}
