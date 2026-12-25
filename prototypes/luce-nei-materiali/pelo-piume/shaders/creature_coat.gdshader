// PROTOTYPE - NOT FOR PRODUCTION
// A creature with a coat. Same textures, same shade and same skin as creature_paint; where there
// is fur the light goes in (coat_light.gdshaderinc) instead of stopping at the surface.
// CUSTOM0, CUSTOM1: strumenti/bake_coat.py, eight bytes a vertex.
shader_type spatial;
render_mode cull_disabled;

#include "res://shaders/coat_light.gdshaderinc"

uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D skin_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float relief : hint_range(0.0, 4.0) = 1.0;
// R = occlusion, G = roughness.
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float roughness : hint_range(0.0, 1.0) = 1.0;
uniform float occlusion : hint_range(0.0, 1.0) = 0.0;

group_uniforms shade;
uniform vec3 shade_tint : source_color = vec3(0.66, 0.60, 0.68);
uniform float shade_turn : hint_range(0.0, 1.0) = 0.55;

group_uniforms coat;
// Hairs crossed by a metre of coat: the number the bake used.
uniform float hairs_per_metre = 300.0;
// Hairs between the tips and the roots, straight down.
uniform float hairs_deep = 5.0;
// Mean height of the painted coat: there the paint is left as it is.
uniform float height_mean = 0.6;
// Hairs that even the thinnest tip has.
uniform float hairs_least = 1.5;
// Sine of the width of the shine: 0.12 to 0.2 on animals.
uniform float shine_width = 0.17;
uniform float shine_shift = 0.07;
// How much the painted strands move the height and the shine.
uniform float strands = 0.5;
uniform float strand_shift = 0.25;

// Direction of the sun in the world: the game already sets it every hour (day_night_cycle.gd).
global uniform vec4 sun_glint;

// Hairs crossed towards a direction of view space: xyz, w.
varying vec4 v_path;
varying vec3 v_lie;
// Coat or skin, height in the coat.
varying vec2 v_coat;
varying vec3 v_paint;
varying float v_height;
varying float v_strand;
varying vec3 v_depth_tint;
varying float v_occlusion;

const float FULL = 24.0;

void vertex() {
	vec3 across = normalize(BINORMAL);
	vec3 slope = CUSTOM0.xyz * 2.0 - 1.0;
	vec2 lie = CUSTOM1.xy * 2.0 - 1.0;
	mat3 to_view = MODELVIEW_NORMAL_MATRIX;
	v_path = vec4(
		to_view * (TANGENT * slope.x + across * slope.y + NORMAL * slope.z), CUSTOM0.w
	) * FULL;
	v_lie = to_view * (TANGENT * lie.x + across * lie.y);
	v_coat = CUSTOM1.zw;
}

void fragment() {
	vec3 orm = texture(orm_tex, UV).rgb;
	vec3 colour = texture(skin_tex, UV).rgb * tint.rgb;
	const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
	// The paint has the strands: lighter than what lies around them means higher in the coat.
	float around = dot(texture(skin_tex, UV, 4.0).rgb * tint.rgb, LUMA);
	float strand = clamp((dot(colour, LUMA) - around) / (around + 0.01), -1.0, 1.0);
	v_occlusion = mix(1.0, orm.r, occlusion);
	v_strand = strand;
	v_height = clamp(v_coat.y * mix(0.45, 1.0, v_occlusion) + strand * strands, 0.0, 1.0);
	v_paint = coat_paint(colour);
	// The sky seen through the hairs above: each colour goes as deep as it can.
	vec3 loss = coat_loss(v_paint);
	vec3 sky = exp(-loss * hairs_deep * 0.9 * (1.0 - v_height));
	v_depth_tint = mix(vec3(v_occlusion), sky, v_coat.x);
	ALBEDO = colour * v_depth_tint;
	NORMAL_MAP = texture(relief_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	ROUGHNESS = orm.g * roughness;
	SPECULAR = mix(0.5, 0.0, v_coat.x);
	// The sun that comes through a lock is the sun on its FAR side: look for the shadow there.
	vec3 to_sun = normalize((VIEW_MATRIX * vec4(sun_glint.xyz, 0.0)).xyz);
	float hairs = max(v_path.w + dot(v_path.xyz, to_sun), 0.0);
	float away = smoothstep(0.1, -0.15, dot(NORMAL, to_sun)) * v_coat.x;
	LIGHT_VERTEX = VERTEX + to_sun * away * (min(hairs, 16.0) / hairs_per_metre * 1.6 + 0.03);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float up = max(facing, 0.0);
	float seen = max(dot(NORMAL, VIEW), 0.0);
	float sun = up * ATTENUATION;
	float fur = v_coat.x;
	vec3 loss = coat_loss(v_paint);

	// 1. Into the coat from this side: roots lie under more hairs, and more still when the light
	// comes low. The paint is the mean of the coat, so the tips gain what the roots lose
	// (never in a grazing light, where a tip already gives back all it gets).
	float under = hairs_deep * (1.0 - v_height) / max(facing, 0.3);
	vec3 deep = exp(-loss * (under - hairs_deep * (1.0 - height_mean)));
	vec3 lit = coat_facing(v_paint, up, seen) * min(deep, vec3(1.0 + 0.35 * up)) * ATTENUATION;
	vec3 tone = mix(vec3(sun), lit, fur);
	if (LIGHT_IS_DIRECTIONAL) {
		float turned = mix(shade_turn, 1.0, facing * 0.5 + 0.5);
		vec3 hollow = mix(vec3(mix(0.6, 1.0, v_occlusion)), mix(vec3(0.62), vec3(1.0), v_depth_tint), fur);
		vec3 floor_tone = shade_tint * turned * hollow;
		vec3 left = max(vec3(1.0) - tone * tone, vec3(0.0));
		tone = sqrt(tone * tone + floor_tone * floor_tone * left);
	}

	// 2. Through the lock from the far side.
	float hairs = max(v_path.w + dot(v_path.xyz, LIGHT), 0.0) + hairs_least;
	float enters = 0.5 * smoothstep(0.35, -0.25, facing) * ATTENUATION * fur;
	vec3 through = coat_through(v_paint, loss, hairs) * enters * coat_onward(-dot(VIEW, LIGHT), hairs);
	through += coat_tips(v_paint, loss, up, seen, -dot(VIEW, LIGHT)) * ATTENUATION * v_height * fur;
	tone += through / max(v_paint, vec3(0.02));

	DIFFUSE_LIGHT += LIGHT_COLOR * tone / max(v_depth_tint, vec3(0.05)) * (1.0 / PI);

	// 3. Shine: along the hairs on the coat, the plain one on skin and horn.
	if (sun > 0.0) {
		vec3 hair = normalize(v_lie + NORMAL * (0.12 + v_strand * strand_shift));
		vec3 shine = coat_shine(v_paint, hair, LIGHT, VIEW, shine_shift, shine_width);
		float open = up / (up + seen + 0.1);
		vec3 coat_part = shine * open * exp(-loss * under * 1.5) * ATTENUATION;
		vec3 middle = normalize(LIGHT + VIEW);
		float a = max(ROUGHNESS * ROUGHNESS, 0.002);
		float along = max(dot(NORMAL, middle), 0.0);
		float spread = along * along * (a * a - 1.0) + 1.0;
		float lobe = a * a / (PI * spread * spread);
		float hidden = 0.5 / max(mix(2.0 * facing * seen, facing + seen, a), 1e-3);
		float edge = 0.04 + 0.96 * pow(1.0 - max(dot(LIGHT, middle), 0.0), 5.0);
		vec3 skin_part = vec3(sun * lobe * hidden * edge);
		SPECULAR_LIGHT += LIGHT_COLOR * mix(skin_part, coat_part, fur) * SPECULAR_AMOUNT;
	}
}
