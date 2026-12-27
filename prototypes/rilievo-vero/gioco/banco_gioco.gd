## Keeps Hollow Plains open and runs the scripts dropped in a folder, one at a time, so that nobody
## pays the start of the game twice. A script is `extends RefCounted` with
## `func run(host: Node) -> void` (awaitable); host.world, host.camera, host.view(name),
## host.shoot(path). It must put back whatever it changed.
## Queue: /home/user/shots/coda/<name>.gd -> <name>.done (log lines in <name>.log)
extends Node

const QUEUE := "/home/user/shots/coda/"

var world: Node3D
var camera: Camera3D
var views: Dictionary = load("res://tools/godot/hollow_plains_shots.gd").get(&"VIEWS")
var _log: FileAccess


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(QUEUE)
	camera = Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	world.set("with_player", false)
	world.set("show_poi_labels", false)
	var started := Time.get_ticks_msec()
	add_child(world)
	var ground: Shader = world.terrain.material.shader_override
	ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	print("BANCO built in %d ms" % (Time.get_ticks_msec() - started))
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	print("BANCO ready")
	_serve()


func _serve() -> void:
	while true:
		for file in DirAccess.get_files_at(QUEUE):
			if file.ends_with(".gd") and not FileAccess.file_exists(QUEUE + file.get_basename() + ".done"):
				await _run(file)
		# Drawing nothing while idle leaves the cores to the others.
		RenderingServer.render_loop_enabled = false
		await get_tree().create_timer(0.5, true, false, true).timeout


func _run(file: String) -> void:
	RenderingServer.render_loop_enabled = true
	_log = FileAccess.open(QUEUE + file.get_basename() + ".log", FileAccess.WRITE)
	say("start")
	var script := GDScript.new()
	script.source_code = FileAccess.get_file_as_string(QUEUE + file)
	if script.reload() == OK:
		await script.new().run(self)
	else:
		say("SCRIPT DOES NOT COMPILE (see /tmp/banco.log)")
	say("end")
	FileAccess.open(QUEUE + file.get_basename() + ".done", FileAccess.WRITE).store_string("ok")


func say(text: String) -> void:
	_log.store_line("%d %s" % [Time.get_ticks_msec(), text])
	_log.flush()


## Camera and light of a view: a name of hollow_plains_shots, or an array like those.
func view(what: Variant) -> void:
	var spec: Array = views[what] if what is String else what
	camera.fov = spec[2]
	await light(spec[3])
	camera.global_position = above(spec[0])
	camera.look_at(above(spec[1]))
	await frames(3)
	for ring in world.ground.grass:
		ring.finish()
	await frames(2)


func above(at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


func light(preset: String) -> void:
	var cycle := world.get_node("DayNightCycle")
	if not preset.is_valid_float():
		world.apply_preset(preset)
		return
	world.apply_preset("plains_noon")
	cycle.day_minutes = 0.0
	await frames(2)
	cycle.time_of_day = preset.to_float()
	cycle.apply()
	cycle.holding = true
	(world.find_child("CloudShadows", true, false) as Node3D).hide()


func frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


func shoot(path: String) -> void:
	await frames(1)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	say("saved " + path)
