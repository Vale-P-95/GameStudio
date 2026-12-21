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
	patched.code = code
	mat.shader_override = patched
	for p in params:
		mat.set_shader_param(p, params[p])
	var image := Image.load_from_file(detail_png)
	image.generate_mipmaps()
	mat.set_shader_param("detail_tex", ImageTexture.create_from_image(image))
	mat.set_shader_param("detail_metres", DETAIL_METRES)
	mat.set_shader_param("detail_strength", DETAIL_STRENGTH)
	mat.set_shader_param("detail_fade", DETAIL_FADE)
