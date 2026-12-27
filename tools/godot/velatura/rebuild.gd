## Draws the same frames whole and at fewer points, to see what each way of rebuilding them loses.
##
## Usage: godot --path . --rendering-method forward_plus --fixed-fps 60 --resolution 1280x720 \
##   res://tools/godot/velatura/rebuild.tscn -- <land> <out_dir> <walks.json> <way,way>
## All the ways draw the very same instant, each in its own viewport, so wind and clouds agree.
## Ways: `native`, `fsr1_67`, `fsr2_67`, `fsr2_50`, `split_50` (SplitShading at
## that share), `before_50` (the same before it learned its numbers) and always `whole`, with
## four times the points and four edges each. A walk is {"name", "from": [x, height, z],
## "turn", "pitch", "fov", "hour", "step": [right, up, back] in metres a frame, "spin": radians a
## frame, "things": [{"model", "clip", "at": [right, back], "step": [right, back]}]}: the places of
## the things are counted from the eye at the start. The pictures start after WARM frames.
## The way `record` saves instead, for LESSON frames in a row, what `split` starts from and the
## whole picture it should give (`rebuild_tap.gd`), for `tools/velatura/weave.py`.
extends "res://tools/godot/velatura/capture.gd"

const Tap := preload("res://tools/godot/velatura/rebuild_tap.gd")

const OUT := Vector2i(960, 540)
const WARM := 20
const SHOTS := 3
## Frames between two pictures.
const APART := 3
## Frames given to the light to follow the hour.
const LIGHT_FRAMES := 24
const LESSON := 18
## The numbers `SplitShading` had before `tools/velatura/weave.py` learned better ones.
const BEFORE := {
	"reach": 0.3, "leeway": 0.8, "patience": 6.0, "doubt": 24.0, "centre": 4.0, "crisp": 0.5
}

var _rooms: Dictionary[String, SubViewport] = {}
var _bodies: Array[Array] = []
var _points: Tap
var _whole: Tap


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var main := Camera3D.new()
	main.far = 4000.0
	add_child(main)
	main.current = true
	get_tree().node_added.connect(
		func(one: Node) -> void:
			if one is PaintWarmup:
				one.queue_free.call_deferred()
	)
	await _build_land(args[0])
	add_child(_things)
	RenderingServer.viewport_set_disable_3d(get_viewport().get_viewport_rid(), true)
	DirAccess.make_dir_recursive_absolute(args[1])
	for way in ("whole," + args[3]).split(","):
		_open(way)
	for walk: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(args[2])):
		await _walk(main, walk, args[1])
	print("rebuild: done")
	OS.kill(OS.get_process_id())


func _open(way: String) -> void:
	var room := SubViewport.new()
	room.world_3d = get_viewport().find_world_3d()
	room.size = OUT * 2 if way == "whole" else OUT
	room.msaa_3d = Viewport.MSAA_4X
	room.positional_shadow_atlas_size = 2048
	if way == "whole":
		# The same shapes as on the small picture, or it would be another drawing.
		room.mesh_lod_threshold = 2.0
	if way.begins_with("fsr"):
		var second := way.begins_with("fsr2")
		room.scaling_3d_mode = (
			Viewport.SCALING_3D_MODE_FSR2 if second else Viewport.SCALING_3D_MODE_FSR
		)
		room.scaling_3d_scale = way.get_slice("_", 1).to_float() / 100.0
		if second:
			room.msaa_3d = Viewport.MSAA_DISABLED
	room.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(room)
	var eye := Camera3D.new()
	eye.far = 4000.0
	room.add_child(eye)
	eye.current = true
	if way == "whole":
		_whole = Tap.new()
		eye.compositor = Compositor.new()
		eye.compositor.compositor_effects = [_whole]
	if way.begins_with("split") or way.begins_with("before") or way == "record":
		var split := SplitShading.new()
		if way.contains("_"):
			split.share = way.get_slice("_", 1).to_float() / 100.0
		if way.begins_with("before"):
			for its_name: String in BEFORE:
				split.set(its_name, BEFORE[its_name])
		room.add_child(split)
		if way == "record":
			_points = Tap.new(true)
			split._small_compositor.compositor_effects += [_points]
	_rooms[way] = room


func _walk(main: Camera3D, walk: Dictionary, out: String) -> void:
	await _set_light(str(walk["hour"]))
	var start := Transform3D(Basis.from_euler(Vector3(walk["pitch"], walk["turn"], 0.0)))
	var from: Array = walk["from"]
	start.origin = Vector3(from[0], _floor(from[0], from[2]) + from[1], from[2])
	_dress(walk.get("things", []), start)
	_place(main, start, walk, 0)
	for i in LIGHT_FRAMES:
		await get_tree().process_frame
	for ring in _world.ground.grass:
		ring.finish()
	if _points != null:
		await _record(main, start, walk, "%s/%s" % [out, walk["name"]])
		return
	var from_time := Time.get_ticks_msec()
	for frame in WARM + SHOTS * APART:
		var shot := frame - WARM
		var wanted := shot >= 0 and shot % APART == 0
		for way in _rooms:
			# What keeps no memory of the past is drawn only when it is looked at.
			var always := way.contains("_50") or way.contains("_67")
			_rooms[way].render_target_update_mode = (
				SubViewport.UPDATE_ALWAYS if always or wanted else SubViewport.UPDATE_DISABLED
			)
		_place(main, start, walk, frame)
		await RenderingServer.frame_post_draw
		if wanted:
			for way in _rooms:
				var picture := _rooms[way].get_texture().get_image()
				picture.save_png("%s/%s_%d_%s.png" % [out, walk["name"], shot / APART, way])
		await get_tree().process_frame
	print("%s in %d s" % [walk["name"], (Time.get_ticks_msec() - from_time) / 1000])


func _record(main: Camera3D, start: Transform3D, walk: Dictionary, name_start: String) -> void:
	for way in _rooms:
		_rooms[way].render_target_update_mode = SubViewport.UPDATE_ALWAYS
	# The first frame has no frame before it to tell the motion from.
	for frame in LESSON + 1:
		_place(main, start, walk, frame)
		await RenderingServer.frame_post_draw
		if frame > 0:
			for tap: Tap in [_points, _whole]:
				RenderingServer.call_on_render_thread(tap.read)
			RenderingServer.force_sync()
			var file := FileAccess.open("%s_%02d.raw" % [name_start, frame], FileAccess.WRITE)
			for value in [_points.size, _whole.size, _points.lens, _points.place]:
				file.store_var(value)
			file.store_buffer(_points.laid)
			file.store_buffer(_whole.laid)
		await get_tree().process_frame
	for way in _rooms:
		_rooms[way].render_target_update_mode = SubViewport.UPDATE_DISABLED
	print("%s recorded" % walk["name"])


func _dress(wishes: Array, start: Transform3D) -> void:
	for body in _bodies:
		body[0].queue_free()
	_bodies.clear()
	for wish: Dictionary in wishes:
		var body := _things.read(wish["model"]) as Node3D
		_things.add_child(body)
		var player := body.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
		player.get_animation(wish["clip"]).loop_mode = Animation.LOOP_LINEAR
		player.play(wish["clip"])
		var flat := Basis(Vector3.UP, start.basis.get_euler().y)
		var way := flat * Vector3(wish["step"][0], 0.0, wish["step"][1])
		if way.length() > 0.0:
			body.rotation.y = atan2(way.x, way.z)
		var at := start.origin + flat * Vector3(wish["at"][0], 0.0, wish["at"][1])
		_bodies.append([body, at, way])


func _place(main: Camera3D, start: Transform3D, walk: Dictionary, frame: int) -> void:
	var step: Array = walk["step"]
	var flat := Basis(Vector3.UP, start.basis.get_euler().y)
	var now := start
	now.basis = Basis(Vector3.UP, float(walk["spin"]) * frame) * now.basis
	now.origin += flat * Vector3(step[0], step[1], step[2]) * frame
	main.global_transform = now
	main.fov = walk["fov"]
	for way in _rooms:
		var eye := _rooms[way].get_camera_3d()
		eye.fov = walk["fov"]
		eye.global_transform = now
	for body in _bodies:
		var at: Vector3 = body[1] + body[2] * frame
		body[0].global_position = Vector3(at.x, _floor(at.x, at.z), at.z)
