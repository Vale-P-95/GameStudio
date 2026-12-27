## One view of Hollow Plains, still, with the ground memory and the light of the sky one at a time
## and at every edge smoothing: tells which of them changes what on a real card.
## Usage: godot --path . --resolution 1920x1080 res://tools/godot/sky_diagnosis.tscn -- <view,...>
extends Node

const OUT := "user://sky_diagnosis"
const SMOOTHING := {1: "1x", 2: "2x", 4: "4x"}

var _view := ""


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	var args := OS.get_cmdline_user_args()
	var shots: Dictionary = load("res://tools/godot/hollow_plains_shots.gd").get(&"VIEWS")
	var world: Node3D = (
		load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	)
	world.set("with_player", false)
	world.set("show_poi_labels", false)
	world.set("fine_finish", false)
	add_child(world)
	if RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		var ground: Shader = world.get("terrain").material.shader_override
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var sky: WorldEnvironment = world.get_node("WorldEnvironment")
	print("CARD ", RenderingServer.get_video_adapter_name())
	for view_name in args[0].split(","):
		_view = view_name
		var view: Array = shots[view_name]
		if not String(view[3]).is_valid_float():
			world.call("apply_preset", view[3])
		camera.fov = view[2]
		camera.global_position = _above(world, view[0])
		camera.look_at(_above(world, view[1]))
		for i in 4:
			await get_tree().process_frame
		for ring in world.get("ground").grass:
			ring.finish()
		# Wind and clouds stop, so that two pictures differ only by the technique.
		Engine.time_scale = 0.0
		for points: int in SMOOTHING:
			get_window().msaa_3d = {1: 0, 2: 1, 4: 2}[points] as Viewport.MSAA
			var name := String(SMOOTHING[points])
			await _shot(name + "_a_oggi")
			SkyShade.apply(sky, SkyShade.new())
			await _shot(name + "_b_cielo")
			# As strong as it gets, without the tint: if the occlusion arrives it cannot be missed.
			var strong := SkyShade.new()
			strong.sky_share = 0.0
			strong.power = 4.0
			strong.on_lights = 1.0
			SkyShade.apply(sky, strong)
			await _shot(name + "_c_solo_ombra_forte")
			SkyShade.apply(sky, null)
		get_window().msaa_3d = Viewport.MSAA_2X
		var memory := GroundMemory.new()
		memory.tiles_per_frame = 256
		add_child(memory)
		if memory.keep(world.get("terrain")):
			for i in 60:
				await get_tree().process_frame
				if i > 3 and memory.missing() == 0:
					break
			await _shot("2x_d_memoria_del_suolo")
		memory.forget()
		memory.queue_free()
		Engine.time_scale = 1.0
	print("DIAGNOSIS|END ", ProjectSettings.globalize_path(OUT))
	get_tree().quit()


func _above(world: Node, at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


func _shot(variant: String) -> void:
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.save_png("%s/%s_%s.png" % [OUT, _view, variant])
	image.resize(1, 1, Image.INTERPOLATE_LANCZOS)
	print("DIAGNOSIS|%s|%s|%s" % [_view, variant, image.get_pixel(0, 0)])
