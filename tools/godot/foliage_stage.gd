## Photographs of plants for the look of their leaves: one run, many models, a few distances.
## Usage: godot --path . --resolution WxH res://tools/godot/foliage_stage.tscn -- <jobs.json>
## jobs: [{"out", "model", "atlas", "tint", "at": [x, y, z], "look": [x, y, z], "fov", "yaw",
## "scale", "preset", "land"}]; "kit" in place of model and atlas shows a piece of the building kit.
## "grove": [count, metres] sets a row of the same plant along x, each with its own figure.
extends Node3D

const PRESETS := "res://src/levels/%s/data/%s_light_presets.json"

var _sun := DirectionalLight3D.new()
var _env := Environment.new()


func _ready() -> void:
	print("start ", Time.get_ticks_msec())
	var path := OS.get_cmdline_user_args()[0]
	var jobs: Array = JSON.parse_string(FileAccess.get_file_as_string(path))
	_set_scene()
	var camera := Camera3D.new()
	add_child(camera)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).hide()
	get_tree().paused = false
	for job: Dictionary in jobs:
		_light(String(job.get("land", "hollow_plains")), String(job.get("preset", "plains_noon")))
		var plant := _plant(job)
		if plant == null:
			print("MISSING ", job)
			continue
		add_child(plant)
		var look := _point(job["look"])
		camera.fov = float(job.get("fov", 50.0))
		camera.look_at_from_position(_point(job["at"]), look)
		camera.current = true
		for i in 2:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(String(job["out"]))
		print("saved ", job["out"], " ", Time.get_ticks_msec())
		plant.free()
	get_tree().quit()


func _set_scene() -> void:
	# A plain colour behind the plants: the painted sky costs most of the time of a picture.
	_env.background_mode = Environment.BG_COLOR
	_env.background_color = Color("#A9C3D6")
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var holder := WorldEnvironment.new()
	holder.environment = _env
	add_child(holder)
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 60.0
	add_child(_sun)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	RenderingServer.directional_shadow_atlas_set_size(2048, true)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(300, 300)
	ground.mesh = plane
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color("#A89058")
	paint.roughness = 1.0
	ground.material_override = paint
	add_child(ground)


func _light(land: String, preset: String) -> void:
	var lighting := StillmereLighting.load_file(PRESETS % [land, land])
	if not lighting.presets.has(preset):
		preset = lighting.presets.keys()[0]
	lighting.apply(preset, _sun, _env)
	_env.fog_enabled = false
	_env.volumetric_fog_enabled = false


func _plant(job: Dictionary) -> MeshInstance3D:
	var plant := MeshInstance3D.new()
	if job.has("kit"):
		plant.mesh = KitLibrary.mesh(String(job["kit"]), int(job.get("level", 0)))
	else:
		plant.mesh = TreeLibrary.mesh(String(job["model"]), String(job["atlas"]))
	if plant.mesh == null:
		return null
	plant.rotation_degrees.y = float(job.get("yaw", 0.0))
	plant.scale = Vector3.ONE * float(job.get("scale", 1.0))
	plant.set_instance_shader_parameter("leaf_tint", Color(String(job.get("tint", "#FFFFFF"))))
	if job.has("grove"):
		var count := int(job["grove"][0])
		TreeLibrary.give_shape(plant, String(job["model"]))
		plant.position.x = float(job["grove"][1]) * count * -0.5
		var single := plant.duplicate() as MeshInstance3D
		for i in range(1, count):
			var next := single.duplicate() as MeshInstance3D
			TreeLibrary.give_shape(next, String(job["model"]))
			next.set_instance_shader_parameter(
				"leaf_tint", Color(String(job.get("tint", "#FFFFFF")))
			)
			next.position = Vector3(float(job["grove"][1]) * i / plant.scale.x, 0.0, 0.0)
			plant.add_child(next)
		single.free()
	return plant


static func _point(numbers: Array) -> Vector3:
	return Vector3(numbers[0], numbers[1], numbers[2])
