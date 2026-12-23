// Skin, eyes and lids of the squonk: the baked textures, wet under the tears, turning to
// clear water as `melt` goes to 1 (SquonkBody drives it).
shader_type spatial;
// Both sides: the hollow of the ears is open, and its inside shows when it lifts its head.
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

#include "squonk_melt.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float roughness_scale = 1.0;
uniform float metallic_scale = 1.0;
// Brings the baked skin to the brown grey of the concept in the light of the game.
uniform vec3 tone : source_color = vec3(1.0);
uniform vec3 hollow : source_color = vec3(0.42, 0.25, 0.22);
uniform vec3 water : source_color = vec3(0.36, 0.45, 0.49);

varying vec3 body_point;
varying float run;

void vertex() {
	body_point = VERTEX;
	run = melt_run(VERTEX);
	VERTEX = melt_vertex(VERTEX, NORMAL, run, TIME);
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), run * 0.75));
}

void fragment() {
	vec3 orm = texture(orm_map, UV).rgb;
	float grain = melt_noise(body_point * 1.7);
	// The water wells up in patches, then the patches meet.
	float wet = smoothstep(0.12, 0.5, melt + (grain - 0.5) * 0.35);
	// The water has no inside: only its surface is left.
	if (grain * 0.8 + 0.1 < smoothstep(0.55, 0.92, melt) || (!FRONT_FACING && wet > 0.3)) {
		discard;
	}
	vec3 skin = texture(albedo_map, UV).rgb * tone;
	if (!FRONT_FACING) {
		skin = hollow * (0.8 + 0.4 * grain);
	}
	ALBEDO = mix(skin, mix(skin * 0.55, water, 0.45 + 0.4 * run), wet);
	AO = orm.r;
	ROUGHNESS = mix(orm.g * roughness_scale, 0.05, wet);
	METALLIC = orm.b * metallic_scale * (1.0 - wet);
	SPECULAR = mix(0.5, 0.65, wet);
	NORMAL_MAP = texture(normal_map, UV).rgb;
	NORMAL_MAP_DEPTH = 1.0 - 0.8 * wet;
}
