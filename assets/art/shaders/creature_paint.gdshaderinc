// The paint of the creatures: their own textures, with a shade that keeps its colours.
// The lands are painted with three tones of light (storybook_ramp.gdshaderinc) and never fall to
// black; a creature with the plain material did, and under the trees it was a dark cut-out.
// In the sun nothing changes: same light, same relief, same shine as the plain material.
// Written once for the two shaders that include it: closed bodies and thin double-sided ones.
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D skin_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float relief : hint_range(0.0, 4.0) = 1.0;
// R = occlusion, G = roughness.
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float roughness : hint_range(0.0, 1.0) = 1.0;
// 0 when R holds no occlusion.
uniform float occlusion : hint_range(0.0, 1.0) = 0.0;

group_uniforms shade;
// What the sun leaves in full shade. Warmer than on the trees, or moss and wool turn to grey.
uniform vec3 shade_tint : source_color = vec3(0.66, 0.60, 0.68);
// The side away from the light, compared with the side that faces it.
uniform float shade_turn : hint_range(0.0, 1.0) = 0.55;

varying float v_occlusion;

// The living variants (creature_paint_living*.gdshader) swing with the pose memory.
#ifdef LIVING
#include "res://assets/art/shaders/living_motion.gdshaderinc"

void vertex() {
	living_deform(VERTEX, NORMAL, BONE_INDICES, BONE_WEIGHTS, CUSTOM0);
}
#endif

void fragment() {
	vec3 orm = texture(orm_tex, UV).rgb;
	ALBEDO = texture(skin_tex, UV).rgb * tint.rgb;
	NORMAL_MAP = texture(relief_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	ROUGHNESS = orm.g * roughness;
	SPECULAR = 0.5;
	v_occlusion = mix(1.0, orm.r, occlusion);
	AO = v_occlusion;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float sun = max(facing, 0.0) * ATTENUATION;
	vec3 tone = vec3(sun);
	if (LIGHT_IS_DIRECTIONAL) {
		float turned = mix(shade_turn, 1.0, facing * 0.5 + 0.5);
		// A maximum with a soft knee: full shade is `shade_tint`, full sun is left as it is.
		vec3 floor_tone = shade_tint * turned * mix(0.6, 1.0, v_occlusion);
		tone = sqrt(tone * tone + floor_tone * floor_tone * (1.0 - sun * sun));
	}
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
	// The shine of the plain material: GGX with the reflectance of skin, horn and water.
	if (sun > 0.0) {
		vec3 middle = normalize(LIGHT + VIEW);
		float a = max(ROUGHNESS * ROUGHNESS, 0.002);
		float along = max(dot(NORMAL, middle), 0.0);
		float spread = along * along * (a * a - 1.0) + 1.0;
		float lobe = a * a / (PI * spread * spread);
		float seen = max(dot(NORMAL, VIEW), 1e-3);
		float hidden = 0.5 / max(mix(2.0 * facing * seen, facing + seen, a), 1e-3);
		float edge = 0.04 + 0.96 * pow(1.0 - max(dot(LIGHT, middle), 0.0), 5.0);
		SPECULAR_LIGHT += LIGHT_COLOR * sun * lobe * hidden * edge * SPECULAR_AMOUNT;
	}
}
