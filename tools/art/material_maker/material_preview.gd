## Renders each ground material on a flat 40 m patch with the land's light preset, seen from
## the third-person camera height. Independent of Terrain3D, so the look of the material is
## checked even while the terrain layers are being fixed (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/art/material_maker/material_preview.tscn -- <out_dir>
extends Node3D

const TERRAIN_DIR := "res://assets/art/environments/terrain"
## layer -> light preset file and name (src/levels/*/data/*_light_presets.json)
const LAYERS := {
	"marsh": ["res://src/levels/stillmere/data/stillmere_light_presets.json", "morning_hodag"],
	"hill": ["res://src/levels/stillmere/data/stillmere_light_presets.json", "morning_hodag"],
	"mud": ["res://src/levels/stillmere/data/stillmere_light_presets.json", "morning_hodag"],
	"humus": ["res://src/levels/cedar_deep/data/cedar_deep_light_presets.json", "cedar_morning"],
	"needles": ["res://src/levels/cedar_deep/data/cedar_deep_light_presets.json", "cedar_morning"],
	"cedar": ["res://src/levels/cedar_deep/data/cedar_deep_light_presets.json", "cedar_morning"],
}
const TILE_M := 20.0


func _ready() -> void:
	var out_dir := "user://material_preview"
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		out_dir = args[0]
	DirAccess.make_dir_recursive_absolute(out_dir)
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	add_child(sun)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 6.0
	env.fog_enabled = true
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)
	var plane := MeshInstance3D.new()
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(80, 80)
	plane.mesh = mesh
	add_child(plane)
	var camera := Camera3D.new()
	camera.fov = 62.0
	add_child(camera)
	camera.current = true
	camera.position = Vector3(0, 3.0, 10)
	camera.look_at(Vector3(0, 0, -6), Vector3.UP)
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch and would cover every shot.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	for layer: String in LAYERS:
		var preset: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LAYERS[layer][0]))["presets"][LAYERS[layer][1]]
		sun.light_color = Color(preset["light_color"])
		sun.light_energy = preset["energy"]
		sun.rotation_degrees = Vector3(preset["rot_x"], preset["rot_y"], 0)
		env.background_color = Color(preset["fog_color"])
		env.ambient_light_color = Color(preset["ambient_color"])
		env.ambient_light_energy = preset["ambient_energy"]
		env.fog_light_color = Color(preset["fog_color"])
		env.fog_density = preset["fog_density"]
		var material := StandardMaterial3D.new()
		material.albedo_texture = _texture("%s/terrain_%s_albedo.png" % [TERRAIN_DIR, layer], false)
		material.normal_enabled = true
		material.normal_texture = _texture("%s/terrain_%s_normal.png" % [TERRAIN_DIR, layer], true)
		material.roughness = 0.98
		material.uv1_scale = Vector3(80.0 / TILE_M, 80.0 / TILE_M, 1)
		material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		plane.material_override = material
		for i in 8:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, layer])
		print("saved ", layer)
	get_tree().quit()


## Loads a packed terrain PNG and drops its alpha (height or roughness), which a standard
## material would read as transparency.
func _texture(path: String, normal: bool) -> ImageTexture:
	var image := Image.load_from_file(ProjectSettings.globalize_path(path))
	image.convert(Image.FORMAT_RGB8)
	image.generate_mipmaps(normal)
	return ImageTexture.create_from_image(image)
