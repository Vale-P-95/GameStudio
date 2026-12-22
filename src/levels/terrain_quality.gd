## Terrain3D quality options chosen for the lands: anti-repetition (detiling, macro variation,
## dual scaling) and a grey detail texture near the camera. Values come from the comparison in
## `tools/art/material_maker/quality_options.gd`; no extra video memory beyond the detail image.
class_name TerrainQuality
extends RefCounted

const DETILE_ROTATION := 0.25
const DETILE_SHIFT := 0.25
const DETAIL_METRES := 2.5
const DETAIL_STRENGTH := 0.55
const DETAIL_FADE := Vector2(4.0, 22.0)
const DUAL_SCALE_REDUCTION := 0.25
const DUAL_SCALE_NEAR := 30.0
const DUAL_SCALE_FAR := 90.0

const STORYBOOK_HEAD := """#include "res://assets/art/shaders/ground_patches.gdshaderinc"
uniform vec3 meadow_color : source_color = vec3(0.8, 0.65, 0.35);
uniform vec2 meadow_band = vec2(40.0, 110.0);
uniform float meadow_strength = 0.0;
uniform vec3 ground_shadow : source_color = vec3(0.62, 0.57, 0.76);
uniform vec3 ground_mid : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 ground_light = vec3(1.30, 1.24, 1.12);
"""
## `straw` is the share of layer 0, the one that carries grass.
const STORYBOOK_PAINT := """
	vec4 straw_0 = vec4(equal(t_id[0], ivec4(0))) * weights_id_0;
	vec4 straw_1 = vec4(equal(t_id[1], ivec4(0))) * weights_id_1;
	float straw = bilerp ? dot(straw_0 + straw_1, vec4(1.0)) : straw_0[3] + straw_1[3];
	float eye = length(VERTEX);
	// A quarter of the meadow colour lies under the blades too: no bare ground shows through.
	float meadow_far = smoothstep(meadow_band.x, meadow_band.y, eye) * 0.75 + 0.25;
	meadow_far *= straw * meadow_strength;
	float tufts = 0.82 + 0.72 * patch_noise(v_vertex.xz * 1.1) * patch_noise(v_vertex.xz * 0.31);
	vec3 meadow = meadow_color * color_map.rgb * mix(tufts, 1.0, smoothstep(90.0, 260.0, eye));
	ALBEDO = mix(ALBEDO, meadow, meadow_far);
	ALBEDO *= mix(vec3(1.0), ground_patch(v_vertex.xz), 0.35 + 0.65 * straw);
	ALBEDO = ground_pigment(ALBEDO);
"""
const STORYBOOK_LIGHT := """
void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
	float t1 = smoothstep(0.08, 0.34, lit);
	float t2 = smoothstep(0.46, 0.82, lit);
	vec3 tone = mix(mix(ground_shadow, ground_mid, t1), ground_light, t2);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
"""


## Applies every option to `terrain`. `detail_png` is the grey detail texture of the flat layer;
## `flat_layer` is that layer's index (it becomes the dual-scale texture). Call after the
## terrain data exists, because the material builds its shader only then.
static func apply(terrain: Terrain3D, detail_png: String, flat_layer: int) -> void:
	_detile(terrain, flat_layer)
	if ResourceLoader.exists(detail_png):
		_detail(terrain, detail_png)


static func _detile(terrain: Terrain3D, flat_layer: int) -> void:
	for i in terrain.assets.get_texture_count():
		var asset: Terrain3DTextureAsset = terrain.assets.get_texture_asset(i)
		asset.detiling_rotation = DETILE_ROTATION
		asset.detiling_shift = DETILE_SHIFT
	var mat := terrain.material
	mat.macro_variation_enabled = true
	mat.set_shader_param("macro_variation1", Color(0.93, 0.96, 0.9))
	mat.set_shader_param("macro_variation2", Color(1.0, 0.95, 0.88))
	mat.dual_scaling_enabled = true
	mat.set_shader_param("dual_scale_texture", flat_layer)
	mat.set_shader_param("dual_scale_reduction", DUAL_SCALE_REDUCTION)
	mat.set_shader_param("dual_scale_near", DUAL_SCALE_NEAR)
	mat.set_shader_param("dual_scale_far", DUAL_SCALE_FAR)


## Patches the albedo line of Terrain3D's own shader so a detail texture (1 = unchanged)
## multiplies the colour near the camera and fades out with distance.
static func _detail(terrain: Terrain3D, detail_png: String) -> void:
	var mat := terrain.material
	var params := {}
	for p in ["auto_base_texture", "auto_overlay_texture", "auto_slope"]:
		params[p] = mat.get_shader_param(p)
	mat.shader_override_enabled = true
	var code: String = mat.shader_override.code
	code = (
		code
		. replace(
			"varying vec3 v_vertex;",
			"""varying vec3 v_vertex;
uniform sampler2D detail_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float detail_metres = 2.5;
uniform float detail_strength = 0.5;
uniform vec2 detail_fade = vec2(4.0, 22.0);"""
		)
	)
	code = (
		code
		. replace(
			"ALBEDO = mat.albedo_height.rgb * color_map.rgb;",
			"""ALBEDO = mat.albedo_height.rgb * color_map.rgb;
	float detail_near = 1.0 - smoothstep(detail_fade.x, detail_fade.y, length(VERTEX));
	vec3 detail = texture(detail_tex, v_vertex.xz / detail_metres).rgb * 2.0;
	ALBEDO *= mix(vec3(1.0), detail, detail_strength * detail_near);"""
		)
	)
	var patched := Shader.new()
	patched.code = _inside_the_maps(code)
	mat.shader_override = patched
	for p in params:
		mat.set_shader_param(p, params[p])
	var image := Image.load_from_file(detail_png)
	image.generate_mipmaps()
	mat.set_shader_param("detail_tex", ImageTexture.create_from_image(image))
	mat.set_shader_param("detail_metres", DETAIL_METRES)
	mat.set_shader_param("detail_strength", DETAIL_STRENGTH)
	mat.set_shader_param("detail_fade", DETAIL_FADE)


## The plugin reads its region tables with index -1 past the border of the land: most drivers
## forgive it, others crash. The clamped reads give the same picture.
static func _inside_the_maps(code: String) -> String:
	return (
		code
		. replace(
			"_region_map[pos.y * _region_map_size + pos.x]",
			"_region_map[clamp(pos.y * _region_map_size + pos.x, 0, 1023)]"
		)
		. replace("_region_locations[layer_index]", "_region_locations[max(layer_index, 0)]")
		. replace("_region_locations[index.z]", "_region_locations[max(index.z, 0)]")
	)


## The storybook ground of a land: broad patches of colour, the colour of the grass where the
## meadow is too far to have blades, and the same three-tone light of trees and grass. `spec`
## is the `ground` block of the dressing file, `patches` the one of GroundPatches. Call after
## `apply`.
static func paint_storybook(terrain: Terrain3D, spec: Dictionary, patches: Dictionary) -> void:
	var mat := terrain.material
	if mat.shader_override == null:
		return
	var code: String = mat.shader_override.code
	code = code.replace("varying vec3 v_vertex;", STORYBOOK_HEAD + "varying vec3 v_vertex;")
	code = code.replace(
		"	ROUGHNESS = roughness;", STORYBOOK_PAINT + "	ROUGHNESS = roughness;"
	)
	mat.shader_override.code = code + STORYBOOK_LIGHT
	mat.set_shader_param("blend_sharpness", float(spec.get("blend_sharpness", 0.6)))
	mat.set_shader_param("meadow_color", Color(spec["meadow_color"]))
	var band: Array = spec["meadow_from_to"]
	mat.set_shader_param("meadow_band", Vector2(float(band[0]), float(band[1])))
	mat.set_shader_param("meadow_strength", float(spec.get("meadow_strength", 0.7)))
	var values := GroundPatches.values(patches)
	for key: String in values:
		mat.set_shader_param(key, values[key])
