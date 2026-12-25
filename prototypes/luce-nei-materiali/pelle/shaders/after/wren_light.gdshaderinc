// PROTOTYPE - NOT FOR PRODUCTION
// The light of Wren, after the paint of the creatures (creature_paint): full sun stays as it is,
// full shade keeps its colours instead of falling to black. In the skin the light spreads
// (flesh_light.gdshaderinc); hair carries a band of shine that runs across the locks.
// Include after declaring `render_mode` and before the fragment of each shader.
#include "res://shaders/after/flesh_light.gdshaderinc"
group_uniforms shade;
// What the sun leaves in full shade.
uniform vec3 shade_tint : source_color = vec3(0.72, 0.65, 0.70);
// The same for the hair of a surface that holds both hair and skin.
uniform vec3 hair_shade_tint : source_color = vec3(0.72, 0.65, 0.70);
// The side away from the light, compared with the side that faces it.
uniform float shade_turn : hint_range(0.0, 1.0) = 0.6;
group_uniforms;

varying float v_occlusion;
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

// The red length the bake was made with, in millimetres.
uniform float bake_length = 1.05;

void light() {
	float facing = dot(NORMAL, LIGHT);
	// Hair keeps its small wrap: its light is another story.
	float strands_sun = clamp((facing + 0.15) / 1.15, 0.0, 1.0) * ATTENUATION;
	vec3 reach = flesh_length * flesh_scale;
	// At the edge of a triangle the anti-aliasing reads past the vertices.
	vec2 matter = clamp(v_flesh, vec2(0.0), vec2(1.0));
	vec3 bend = matter.y * FLESH_BEND * reach;
	vec3 spread = flesh_model == 0 ? flesh_diffusion(facing, bend) : flesh_diffusion_sg(facing, bend);
	vec3 skin_sun = max(spread, vec3(0.0)) * flesh_shadow(ATTENUATION, facing);
	vec3 sun = mix(skin_sun, vec3(strands_sun), v_hair);
	// The storybook shade works on the amount of light alone; the colour that diffusion gives to
	// the edge is added as it is, or the shade would swallow it.
	float amount = dot(sun, vec3(0.2126, 0.7152, 0.0722));
	vec3 tone = sun;
	if (LIGHT_IS_DIRECTIONAL) {
		float turned = mix(shade_turn, 1.0, facing * 0.5 + 0.5);
		vec3 floor_tone = mix(shade_tint, hair_shade_tint, v_hair) * turned * mix(0.6, 1.0, v_occlusion);
		tone = sqrt(vec3(amount * amount) + floor_tone * floor_tone * max(1.0 - amount * amount, 0.0)) + sun - amount;
	}
	// Light that came in on the far side and crossed the flesh.
	float entering = max(dot(normalize(v_far), LIGHT), 0.0);
	vec3 crossed = flesh_through(matter.x, FLESH_DEPTH * bake_length, reach);
	tone += crossed * entering * ATTENUATION * (1.0 - v_hair);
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
