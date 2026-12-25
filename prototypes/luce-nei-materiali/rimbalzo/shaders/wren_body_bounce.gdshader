// PROTOTYPE - NOT FOR PRODUCTION
// Clothes of Wren: their own textures, the dirt of the land on top, a shade that keeps its colours.
shader_type spatial;
// #define BOUNCE_BY_VERTEX
render_mode cull_disabled;

#include "res://shaders/oggi/wren_surface.gdshaderinc"
#include "res://shaders/wren_light_bounce.gdshaderinc"

// The wear of a land (CoatWear): colour and where it lies.
uniform sampler2D wear_tex : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wear_mask : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
// 1 when the wear is painted on the unrolled body (UV2) and its cover is in the alpha.
uniform float wear_unrolled : hint_range(0.0, 1.0) = 0.0;

// Prototype only: turns the jacket into a white linen shirt, for the test.
uniform float whiten : hint_range(0.0, 1.0) = 0.0;

varying float v_ground;
varying vec3 v_world;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_ground = bounce_ground_at(v_world);
#ifdef BOUNCE_BY_VERTEX
	vec3 up = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	v_bounce = bounce_light(v_world, up, v_ground);
	v_bounce_share = bounce_share(up) * bounce_trade;
#endif
}

void fragment() {
	vec4 base = texture(base_tex, UV);
	vec4 dirt = texture(wear_tex, mix(UV, UV2, wear_unrolled));
	ALBEDO = mix(base.rgb * tint.rgb, dirt.rgb, mix(texture(wear_mask, UV).r, 1.0, wear_unrolled) * dirt.a);
	float cloth_value = dot(ALBEDO, vec3(0.3, 0.6, 0.1));
	ALBEDO = mix(ALBEDO, vec3(0.66, 0.63, 0.57) * (0.72 + 0.28 * smoothstep(0.02, 0.25, cloth_value)), whiten);
	NORMAL_MAP = texture(relief_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	vec4 orm = texture(orm_tex, UV);
	ROUGHNESS = orm.g * roughness;
	METALLIC = orm.b * metallic;
	SPECULAR = shine;
	v_occlusion = texture(occlusion_tex, UV).r;
	AO = v_occlusion;
#ifndef BOUNCE_BY_VERTEX
	vec3 normal = normalize(mat3(INV_VIEW_MATRIX) * NORMAL);
	v_bounce = bounce_light(v_world, normal, v_ground);
	v_bounce_share = bounce_share(normal) * bounce_trade;
#endif
	IRRADIANCE = bounce_ambient(v_bounce_share);
	// Each varying of the light is written, even if unused: one that no stage writes shifted
	// the ones of the vertex by one place on the software driver.
	v_strand = vec3(0.0);
	v_strand_shift = 0.0;
	v_albedo = ALBEDO;
	v_hair = 0.0;
	v_strand_fade = 0.0;
}
