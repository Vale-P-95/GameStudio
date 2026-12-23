// Clothes of Wren: their own textures, the dirt of the land on top, a shade that keeps its colours.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/wren_surface.gdshaderinc"
#include "res://assets/art/shaders/wren_light.gdshaderinc"

// The wear of a land (CoatWear): colour and where it lies.
uniform sampler2D wear_tex : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wear_mask : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	vec4 base = texture(base_tex, UV);
	vec4 dirt = texture(wear_tex, UV);
	ALBEDO = mix(base.rgb * tint.rgb, dirt.rgb, texture(wear_mask, UV).r * dirt.a);
	NORMAL_MAP = texture(relief_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	vec4 orm = texture(orm_tex, UV);
	ROUGHNESS = orm.g * roughness;
	METALLIC = orm.b * metallic;
	SPECULAR = shine;
	v_occlusion = texture(occlusion_tex, UV).r;
	AO = v_occlusion;
	v_hair = 0.0;
	v_strand_fade = 0.0;
}
