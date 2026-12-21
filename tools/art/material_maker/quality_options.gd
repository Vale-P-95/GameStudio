## Compares ways to raise the ground quality of a level, all from the same camera:
##   base     the textures as they are (4096 px)
##   k8       8192 px textures (from a directory of the same names, see README)
##   detile   Terrain3D detiling (random rotation and shift per tile), macro variation, dual scaling
##   detail   a painted detail texture overlaid near the camera (shader override)
##   all      detile + detail
##   blend    softer blending between layers (the 1 m steps of the control map read as squares up close)
##   fog      all + blend + fog and haze lowered (preview of what the final light could show)
##
## Usage: godot --path . --rendering-driver opengl3 res://tools/art/material_maker/quality_options.tscn \
##   -- <out_dir> <variant> [k8_dir] [detail_png]
## Writes <out_dir>/<variant>_<view>.png. Evaluation tool: it changes nothing in the level files.
extends Node

const SCENE := "res://src/levels/stillmere/stillmere_world.tscn"
## view -> [camera x, z, height above ground, look-at x, z, fov]
const VIEWS := {
	"vicino": [-206.0, 112.0, 1.7, -209.0, 104.0, 60.0],
	"medio": [-200.0, 120.0, 4.0, -225.0, 85.0, 62.0],
}
const LIGHT := "dawn_fog"
const BLEND_SHARPNESS := 0.05
const DETAIL_METRES := 2.5
const DETAIL_STRENGTH := 0.55
const DETAIL_FADE := Vector2(4.0, 22.0)

var _out_dir := "user://quality"
var _variant := "base"
var _k8_dir := ""
var _detail_png := ""


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		_out_dir = args[0]
	if args.size() > 1:
		_variant = args[1]
	if args.size() > 2:
		_k8_dir = args[2]
	if args.size() > 3:
		_detail_png = args[3]
	DirAccess.make_dir_recursive_absolute(_out_dir)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var level: Node3D = (load(SCENE) as PackedScene).instantiate()
	level.set("with_player", false)
	level.set("show_poi_labels", false)
	add_child(level)
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch and would cover every shot.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	await get_tree().process_frame
	var env: Environment = (level.get_node("WorldEnvironment") as WorldEnvironment).environment
	level.get("lighting").apply(LIGHT, level.get("sun"), env)
	var terrain: Terrain3D = level.get("terrain")
	_apply(env, terrain)
	for view in VIEWS:
		var v: Array = VIEWS[view]
		var ground: float = level.call("height_at", v[0], v[1])
		var target_y: float = level.call("height_at", v[3], v[4])
		camera.fov = v[5]
		camera.global_position = Vector3(v[0], ground + v[2], v[1])
		camera.look_at(Vector3(v[3], target_y, v[4]), Vector3.UP)
		for i in 40:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		image.save_png("%s/%s_%s.png" % [_out_dir, _variant, view])
	get_tree().quit()


func _apply(env: Environment, terrain: Terrain3D) -> void:
	if _variant == "k8":
		_swap_textures(terrain)
	if _variant in ["detile", "all", "fog"]:
		_detile(terrain)
	if _variant in ["detail", "all", "fog"]:
		_detail(terrain)
	if _variant in ["blend", "fog"]:
		terrain.material.set_shader_param("blend_sharpness", BLEND_SHARPNESS)
	if _variant == "fog":
		env.fog_density *= 0.3
		env.volumetric_fog_enabled = false


func _swap_textures(terrain: Terrain3D) -> void:
	for i in terrain.assets.get_texture_count():
		var asset: Terrain3DTextureAsset = terrain.assets.get_texture_asset(i)
		asset.albedo_texture = load("%s/terrain_%s_albedo.png" % [_k8_dir, asset.name])
		asset.normal_texture = load("%s/terrain_%s_normal.png" % [_k8_dir, asset.name])


func _detile(terrain: Terrain3D) -> void:
	for i in terrain.assets.get_texture_count():
		var asset: Terrain3DTextureAsset = terrain.assets.get_texture_asset(i)
		asset.detiling_rotation = 0.25
		asset.detiling_shift = 0.25
	var mat := terrain.material
	mat.macro_variation_enabled = true
	mat.set_shader_param("macro_variation1", Color(0.93, 0.96, 0.9))
	mat.set_shader_param("macro_variation2", Color(1.0, 0.95, 0.88))
	mat.dual_scaling_enabled = true
	mat.set_shader_param("dual_scale_texture", 0)
	mat.set_shader_param("dual_scale_reduction", 0.25)
	mat.set_shader_param("dual_scale_near", 30.0)
	mat.set_shader_param("dual_scale_far", 90.0)


## Overlays a grey painted detail texture (1 = unchanged) near the camera, fading out with
## distance, by patching the albedo line of Terrain3D's own shader.
func _detail(terrain: Terrain3D) -> void:
	var mat := terrain.material
	var params := {}
	for p in ["auto_base_texture", "auto_overlay_texture", "auto_slope"]:
		params[p] = mat.get_shader_param(p)
	mat.shader_override_enabled = true
	var shader: Shader = mat.shader_override
	var code := shader.code
	code = code.replace("varying vec3 v_vertex;", """varying vec3 v_vertex;
uniform sampler2D detail_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float detail_metres = 2.5;
uniform float detail_strength = 0.5;
uniform vec2 detail_fade = vec2(4.0, 22.0);""")
	code = code.replace("ALBEDO = mat.albedo_height.rgb * color_map.rgb;", """ALBEDO = mat.albedo_height.rgb * color_map.rgb;
	float detail_near = 1.0 - smoothstep(detail_fade.x, detail_fade.y, length(VERTEX));
	vec3 detail = texture(detail_tex, v_vertex.xz / detail_metres).rgb * 2.0;
	ALBEDO *= mix(vec3(1.0), detail, detail_strength * detail_near);""")
	var patched := Shader.new()
	patched.code = code
	mat.shader_override = patched
	for p in params:
		mat.set_shader_param(p, params[p])
	var image := Image.load_from_file(_detail_png)
	image.generate_mipmaps()
	mat.set_shader_param("detail_tex", ImageTexture.create_from_image(image))
	mat.set_shader_param("detail_metres", DETAIL_METRES)
	mat.set_shader_param("detail_strength", DETAIL_STRENGTH)
	mat.set_shader_param("detail_fade", DETAIL_FADE)
