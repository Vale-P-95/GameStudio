// PROTOTYPE - NOT FOR PRODUCTION
// The paint of the creatures: their own textures, with a shade that keeps its colours.
// The lands are painted with three tones of light (storybook_ramp.gdshaderinc) and never fall to
// black; a creature with the plain material did, and under the trees it was a dark cut-out.
// In the sun nothing changes: same light, same relief, same shine as the plain material.
// Written once for the two shaders that include it: closed bodies and thin double-sided ones.
#include "res://shaders/after/flesh_light.gdshaderinc"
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
varying vec3 v_shape;
// 1 where the surface is skin, 0 on fur, horn plates and scales that keep the plain light.
uniform float flesh : hint_range(0.0, 1.0) = 1.0;
// The red length the bake was made with, in millimetres.
uniform float bake_length = 1.05;


void vertex() {
	v_far = flesh_far(CUSTOM0.xy, MODELVIEW_MATRIX, NORMAL, TANGENT, BINORMAL);
	v_flesh = CUSTOM0.zw;
}

void fragment() {
	v_shape = NORMAL;
	vec3 orm = texture(orm_tex, UV).rgb;
	ALBEDO = texture(skin_tex, UV).rgb * tint.rgb;
	NORMAL_MAP = texture(relief_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	ROUGHNESS = orm.g * roughness;
	SPECULAR = 0.5;
	v_occlusion = mix(1.0, orm.r, occlusion);
	AO = v_occlusion;
	LIGHT_VERTEX = flesh_shadow_point(VERTEX, NORMAL, VIEW_MATRIX);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float sun = max(facing, 0.0) * ATTENUATION;
	vec3 reach = flesh_length * flesh_scale;
	// At the edge of a triangle the anti-aliasing reads past the vertices.
	vec2 matter = clamp(v_flesh, vec2(0.0), vec2(1.0));
	vec3 bend = matter.y * FLESH_BEND * reach;
	// Small relief is blurred by the light under it, red most of all: it sees the shape beneath.
	vec3 smooth_part = 1.0 - exp(-reach * 1.2);
	float shape = dot(normalize(v_shape), LIGHT);
	vec3 seen_by = mix(vec3(facing), vec3(shape), smooth_part);
	vec3 a2 = bend * bend;
	vec3 q = 7.0 * a2 / (1.0 + 13.656 * a2);
	vec3 spread = 0.5 * seen_by * (1.0 - q) + sqrt(0.07928 * q + (0.25 - q / (1.870 + 2.077 * q)) * seen_by * seen_by);
	vec3 light_in = mix(vec3(sun), max(spread, vec3(0.0)) * flesh_shadow(ATTENUATION, facing), flesh);
	float amount = dot(light_in, vec3(0.2126, 0.7152, 0.0722));
	vec3 tone = light_in;
	if (LIGHT_IS_DIRECTIONAL) {
		float turned = mix(shade_turn, 1.0, facing * 0.5 + 0.5);
		// A maximum with a soft knee: full shade is `shade_tint`, full sun is left as it is.
		vec3 floor_tone = shade_tint * turned * mix(0.6, 1.0, v_occlusion);
		tone = sqrt(vec3(amount * amount) + floor_tone * floor_tone * (1.0 - amount * amount)) + light_in - amount;
	}
	float entering = max(dot(normalize(v_far), LIGHT), 0.0);
	tone += flesh_through(matter.x, FLESH_DEPTH * bake_length, reach) * entering * ATTENUATION * flesh;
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
