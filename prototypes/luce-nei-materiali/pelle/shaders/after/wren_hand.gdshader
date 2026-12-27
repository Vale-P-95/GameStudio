// PROTOTYPE - NOT FOR PRODUCTION
// Hands of Wren: the paint of the body (wren_body) under the light of the skin.
shader_type spatial;
render_mode cull_disabled;

#include "res://shaders/before/wren_surface.gdshaderinc"
#include "res://shaders/after/wren_light.gdshaderinc"

// The wear of a land (CoatWear): colour and where it lies.
uniform sampler2D wear_tex : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wear_mask : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
// 1 when the wear is painted on the unrolled body (UV2) and its cover is in the alpha.
uniform float wear_unrolled : hint_range(0.0, 1.0) = 0.0;

void vertex() {
	v_far = flesh_far(CUSTOM0.xy, MODELVIEW_MATRIX, NORMAL, TANGENT, BINORMAL);
	v_flesh = CUSTOM0.zw;
}

void fragment() {
	vec4 base = texture(base_tex, UV);
	vec4 dirt = texture(wear_tex, mix(UV, UV2, wear_unrolled));
	ALBEDO = mix(base.rgb * tint.rgb, dirt.rgb, mix(texture(wear_mask, UV).r, 1.0, wear_unrolled) * dirt.a);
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
	LIGHT_VERTEX = flesh_shadow_point(VERTEX, NORMAL, VIEW_MATRIX);
}
