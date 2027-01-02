## Wren goes round the harbour and its three new places by herself, at her real speed: the way to
## time the walk, to film it and to measure the frame on the PC.
##
##   godot --path . res://src/levels/narrows_porto/zone/zone_tour.tscn -- [film=DIR] [part=all]
##     [light=narrows_noon] [views=FILE] [bench=FILE] [grey=1] [after=0]
## part: all, or some of quarry, cellar, reef with a comma between; wreck goes round the ship
## alone. review shows every climb and jump of zone/revisione.py, one after the other; ways=2,5
## only those, by number from 0.
## film: writes a JPEG per frame (add --fixed-fps 30). bench:
## writes the times of the frames and the video memory. views: draws only the still views of the
## JSON file into film, {"name": {"eye": [x, y, z], "at": [x, y, z], "fov": 55, "light": "..."}}, or
## "wren": [x, y, z], "towards": [x, z], "pitch": degrees for the camera of the game.
## grey: the bare volumes, with hard shadows, ten times lighter to draw: for films
## on a computer without a video card, never for a measure.
extends Node

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
## The ways of each part: x and z, as in the layout.
const PARTS: Dictionary[String, Array] = {
	"quarry":
	[
		Vector2(27.75, 4),
		Vector2(27.75, -6.5),
		Vector2(25.5, -7.6),
		Vector2(25.5, -24.35),
		Vector2(28.25, -24.5),
		Vector2(28.25, -54),
		Vector2(61.6, -54.2),
		Vector2(62, -51),
		Vector2(64, -50.8),
		Vector2(79.5, -50.6),
		Vector2(80, -47),
		Vector2(79.5, -28.8),
		Vector2(74, -34.5),
		Vector2(64, -34.8),
		Vector2(57, -30.4),
		Vector2(41.6, -9.24),
		Vector2(39.2, -9.4),
		Vector2(35.4, -9.4),
		Vector2(33.5, -7.6),
		Vector2(30, -7.4)
	],
	"cellar":
	[
		Vector2(30, -7.4),
		Vector2(12, -7.8),
		Vector2(4.5, -7.8),
		Vector2(2.85, -9),
		Vector2(2.9, -30),
		Vector2(2.9, -48),
		Vector2(3.2, -51),
		Vector2(4.6, -53.1),
		Vector2(10.6, -53.6),
		Vector2(11, -59),
		Vector2(9, -61),
		Vector2(6.5, -61),
		Vector2(6.5, -56),
		Vector2(3.5, -52.3)
	],
	"reef":
	[
		Vector2(3.5, -52.3),
		Vector2(-14, -52),
		Vector2(-26, -49.2),
		Vector2(-34, -48.6),
		Vector2(-49.4, -48.5),
		Vector2(-49.4, -45.6),
		Vector2(-34.6, -45.6),
		Vector2(-34.6, -42.7),
		Vector2(-49.4, -42.7),
		Vector2(-49, -38),
		Vector2(-47.5, -32),
		Vector2(-44.7, -29.4),
		Vector2(-44.4, -26.1),
		Vector2(-42.9, -19.8),
		Vector2(-42.8, -13.3),
		Vector2(-41.6, -11.3),
		Vector2(-39.4, -8.6),
		Vector2(-35.6, -9.4),
		Vector2(-32.2, -6.5),
		Vector2(-30.2, -1),
		Vector2(-29, 4.6),
		Vector2(-22.4, 6),
		Vector2(-9, 6),
		Vector2(-3, 6),
		Vector2(3, 5),
		Vector2(24, 4.6)
	]
}
## The round of the wreck comes with its layout: door, hold, deck, bow, cabin, hatch.
const WRECK := "wreck"
const REVIEW := "review"
## Where the ledge over the sea is broken: she jumps on her way to this corner.
const PAST_THE_GAP := Vector2(2.9, -48)
## Ticks between two presses of the jump button against a wall, and seconds shown after a way.
const PRESS_EVERY := 9
const REST := 0.7
const REACHED := 0.45
const REACHED_LEAP := 0.2
const PAUSE := 0.25
## How far ahead of her on the way the camera looks (m), and how fast it turns (1/s).
const LOOK_AHEAD := 3.5
const CAMERA_TURN := 3.2
const PITCH := -0.12
const PITCH_DOWN := -0.3
## Seconds of drawing before the first frame that counts, and longest wait for a step forward.
const SETTLE := 0.8
const PATIENCE := 20.0
## A part that begins farther than this (m) from where she is begins with a cut.
const NEXT_DOOR := 4.0

var _level: NarrowsZone
var _wren: Player
var _options: Dictionary[String, String] = {}
var _frame := 0
var _times: PackedFloat32Array = []
var _gpu_times: PackedFloat32Array = []
var _clock := 0.0
var _goal := Vector2.INF
var _after := Vector2.INF
var _stop: Dictionary = {}
var _ticks := 0


func _ready() -> void:
	for word in OS.get_cmdline_user_args():
		_options[word.get_slice("=", 0)] = word.get_slice("=", 1)
	_level = _make_level()
	if _options.has("grey"):
		_strip()
	add_child(_level)
	if _options.has("grey"):
		_lighten()
	_wren = _level.player
	_wren.read_device_input = false
	await _clear_the_screen()
	_level.show_light(_options.get("light", "narrows_noon"))
	if _options.has("bench"):
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		Engine.max_fps = 0
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	if _options.has("film"):
		DirAccess.make_dir_recursive_absolute(_options["film"])
	if _options.has("views"):
		await _draw_views()
	else:
		var part: String = _options.get("part", "all")
		if part == REVIEW:
			await _show_review()
			get_tree().quit()
			return
		for title: String in PARTS if part == "all" else part.split(","):
			if not await _go_round(title):
				break
	if _options.has("bench"):
		_write_bench()
	get_tree().quit()


## The place to go round, for a tour of another scene of the harbour.
func _make_level() -> NarrowsZone:
	return LEVEL.instantiate()


## The corners of a part, x and z.
func _way_of(title: String) -> Array:
	return PARTS.get(title, [])


## Takes away what is finished, before the harbour is raised: its grey volumes come back.
func _strip() -> void:
	# Bare volumes have nothing to compile ahead, and without a video card it takes minutes.
	get_node("/root/PipelineWarmup").set_process(false)
	for child in _level.get_children():
		if child is FinishedCorner or child is LitRoom:
			_level.remove_child(child)
			child.free()


func _lighten() -> void:
	get_viewport().msaa_3d = Viewport.MSAA_2X
	var hard := RenderingServer.SHADOW_QUALITY_HARD
	RenderingServer.directional_soft_shadow_filter_set_quality(hard)
	NearShade.give_back(_level.get_node(^"WorldEnvironment") as WorldEnvironment)
	_level.environment.ssao_enabled = false
	_level.environment.volumetric_fog_enabled = false
	_level.environment.glow_enabled = false
	RenderingServer.directional_shadow_atlas_set_size(2048, true)
	for warm_up: PipelineWarmup in _level.find_children("*", "PipelineWarmup", true, false):
		warm_up.queue_free()


## No words, no menu of the first launch: only the place.
func _clear_the_screen() -> void:
	await get_tree().process_frame
	for screen: PresetScreen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.queue_free()
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	get_tree().paused = false


func _process(delta: float) -> void:
	if _options.has("bench") and _clock > SETTLE:
		_times.append(delta * 1000.0)
		_gpu_times.append(
			RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
		)


## Steers at the pace of the body: a jump belongs to one tick, however slow the film is.
func _physics_process(_delta: float) -> void:
	if not _stop.is_empty():
		_climb_to(_stop)
	elif _goal.is_finite():
		_steer(_goal, _after)


func _go_round(title: String) -> bool:
	var way := _way_of(title)
	if title == WRECK:
		for corner: Array in _level.data["giro_del_relitto"]:
			way.append(Vector2(corner[0], corner[2]))
	if _clock == 0.0 or _flat().distance_to(way[0]) > NEXT_DOOR:
		var start := _clock
		_goal = Vector2.INF
		_wren.input.move = Vector2.ZERO
		var spot := _on_ground(way[0])
		_wren.global_position = spot
		_wren.velocity = Vector3.ZERO
		_wren.camera_rig.yaw = _yaw_to(way[1])
		_wren.visual.rotation.y = _wren.camera_rig.yaw
		_wren.camera_rig.pitch = PITCH
		_wren.camera_rig.snap()
		while _clock - start < SETTLE:
			await get_tree().process_frame
			_clock += get_process_delta_time()
	var from := _clock
	var last := _clock
	var leaps: Array[Vector2] = []
	if title == WRECK:
		for corner: Array in _level.data["strada_alta"]:
			leaps.append(Vector2(corner[0], corner[2]))
	for next in range(1, way.size()):
		var goal: Vector2 = way[next]
		# Before a jump she stands in the middle, to have room for the run-up.
		var leap := leaps.any(func(at: Vector2) -> bool: return at.distance_to(goal) < 0.8)
		while _flat().distance_to(goal) > (REACHED_LEAP if leap else REACHED):
			if _clock - last > PATIENCE:
				print("%s: ferma in %s" % [title, _wren.global_position])
				return false
			_goal = goal
			_after = way[mini(next + 1, way.size() - 1)]
			await get_tree().process_frame
			_clock += get_process_delta_time()
			_keep_frame()
		last = _clock
		if leap:
			_goal = Vector2.INF
			_wren.input.move = Vector2.ZERO
			while _clock - last < PAUSE:
				await get_tree().process_frame
				_clock += get_process_delta_time()
				_keep_frame()
	print("%s: %.1f s" % [title, _clock - from])
	return true


## The ways of the review with her real moves, each from its first stop.
func _show_review() -> void:
	var ways: Dictionary = _level.data["prove"]
	var chosen: PackedStringArray = _options.get("ways", "").split(",", false)
	for i in ways.size():
		if not chosen.is_empty() and not chosen.has(str(i)):
			continue
		var stops: Array = ways.values()[i]
		_stop = {}
		_wren.input.move = Vector2.ZERO
		_wren.global_position = NarrowsPorto.point_of(stops[0]["punto"]) + Vector3.UP * 0.05
		_wren.velocity = Vector3.ZERO
		_wren.traversal.forget_fall()
		var second := NarrowsPorto.point_of(stops[1]["punto"])
		_wren.camera_rig.yaw = _yaw_to(Vector2(second.x, second.z))
		_wren.visual.rotation.y = _wren.camera_rig.yaw
		_wren.camera_rig.pitch = PITCH
		_wren.camera_rig.snap()
		await _wait(SETTLE, false)
		var first := _frame
		for next in range(1, stops.size()):
			_stop = stops[next]
			var from := _clock
			while not _has_reached(_stop):
				if _clock - from > PATIENCE:
					print("%s: ferma in %s" % [ways.keys()[i], _wren.global_position])
					break
				await get_tree().process_frame
				_clock += get_process_delta_time()
				_keep_frame()
		_stop = {}
		_wren.input.move = Vector2.ZERO
		_wren.input.jump_pressed = false
		await _wait(REST, true)
		print("%d %s: fotogrammi %d-%d" % [i, ways.keys()[i], first, _frame - 1])


func _wait(seconds: float, filmed: bool) -> void:
	var from := _clock
	while _clock - from < seconds:
		await get_tree().process_frame
		_clock += get_process_delta_time()
		if filmed:
			_keep_frame()


func _has_reached(stop: Dictionary) -> bool:
	var goal := NarrowsPorto.point_of(stop["punto"])
	return (
		_wren.is_on_floor()
		and _wren.state == Player.State.MOVE
		and _flat().distance_to(Vector2(goal.x, goal.z)) < REACHED
	)


## Walks to a stop: vaults and climbs start by themselves, ledges and gaps with the jump button.
func _climb_to(stop: Dictionary) -> void:
	var goal := NarrowsPorto.point_of(stop["punto"])
	var way := Vector2(goal.x, goal.z) - _flat()
	var rig := _wren.camera_rig
	_ticks += 1
	_wren.input.jump_pressed = false
	if _wren.state == Player.State.CLIMB:
		_wren.input.move = Vector2(0.0, -1.0)
		return
	var turn := 1.0 - exp(-CAMERA_TURN * get_physics_process_delta_time())
	rig.yaw = lerp_angle(rig.yaw, _yaw_to(Vector2(goal.x, goal.z)), turn)
	var tall := goal.y - _wren.global_position.y
	rig.pitch = lerpf(rig.pitch, PITCH_DOWN if tall < -1.0 else PITCH, turn)
	var aside := _yaw_to(Vector2(goal.x, goal.z)) - rig.yaw
	_wren.input.move = Vector2(-sin(aside), -cos(aside))
	if _wren.state == Player.State.MOVE:
		var held := _wren.is_on_wall() and tall > 0.4 and _ticks % PRESS_EVERY == 0
		_wren.input.jump_pressed = held or (stop["salta"] and _at_an_edge(way))


## Runs to `goal`, unless a platform is carrying her or is on its way.
func _steer(goal: Vector2, after: Vector2) -> void:
	var here := _flat()
	var rides := false
	for carrier in _level.carriers:
		if carrier.carries(_wren.global_position):
			var middle := carrier.near if not carrier.freed else carrier.far
			var centred := here.distance_to(Vector2(middle.x, middle.z)) < 0.6
			rides = carrier.is_moving() or (centred and not carrier.freed)
	var left := here.distance_to(goal)
	var look := goal
	if left < LOOK_AHEAD:
		look = goal.lerp(after, minf((LOOK_AHEAD - left) / maxf(goal.distance_to(after), 0.1), 1.0))
	var rig := _wren.camera_rig
	var turn := 1.0 - exp(-CAMERA_TURN * get_physics_process_delta_time())
	if here.distance_to(look) > 0.8 and _wren.state != Player.State.CLIMB:
		rig.yaw = lerp_angle(rig.yaw, _yaw_to(look), turn)
	var falls := (
		_wren.is_on_floor() and _wren.get_floor_normal().y < 0.97 and _wren.velocity.y < -0.5
	)
	rig.pitch = lerpf(rig.pitch, PITCH_DOWN if falls else PITCH, turn)
	var aside := _yaw_to(goal) - rig.yaw
	var climbs: bool = _options.get("part", "") == WRECK
	var pace := minf(1.0, left) if climbs else 1.0
	_wren.input.sprint = not rides and not climbs
	_wren.input.jump_pressed = (climbs or goal == PAST_THE_GAP) and _at_an_edge(goal - here)
	_wren.input.move = Vector2.ZERO if rides else Vector2(-sin(aside), -cos(aside)) * pace


## True where the ground ends in front of her: there she jumps, unless a ladder takes her down.
func _at_an_edge(way: Vector2) -> bool:
	if not _wren.is_on_floor() or _wren.state != Player.State.MOVE:
		return false
	var step := way.normalized() * 0.35
	var ahead := _wren.global_position + Vector3(step.x, 0.0, step.y)
	for ladder: KitLadder in get_tree().get_nodes_in_group(KitLadder.GROUP):
		if ladder.top.distance_to(ahead) < 1.5:
			return false
	var under := PhysicsRayQueryParameters3D.create(
		ahead + Vector3.UP * 0.3, ahead + Vector3.DOWN * 0.8, 1
	)
	return _wren.get_world_3d().direct_space_state.intersect_ray(under).is_empty()


func _yaw_to(point: Vector2) -> float:
	var way := point - _flat()
	return MovementMath.yaw_of(Vector3(way.x, 0.0, way.y))


func _flat() -> Vector2:
	return Vector2(_wren.global_position.x, _wren.global_position.z)


func _on_ground(at: Vector2) -> Vector3:
	var nearest := Vector3(at.x, 0.1, at.y)
	for title: String in _level.data["percorsi"]:
		for corner: Array in _level.data["percorsi"][title]["punti"]:
			var point := NarrowsPorto.point_of(corner)
			if Vector2(point.x, point.z).distance_to(at) < 3.8:
				nearest.y = maxf(nearest.y, point.y + 0.1)
	return nearest


func _keep_frame() -> void:
	if not _options.has("film"):
		return
	# after: seconds that go by without a picture, to film the end of a round quickly.
	RenderingServer.render_loop_enabled = _clock >= float(_options.get("after", "0"))
	if not RenderingServer.render_loop_enabled:
		return
	var picture := get_viewport().get_texture().get_image()
	picture.save_jpg("%s/%05d.jpg" % [_options["film"], _frame], 0.9)
	_frame += 1


func _draw_views() -> void:
	var views: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_options["views"]))
	var eye := Camera3D.new()
	eye.far = 4000.0
	add_child(eye)
	for title: String in views:
		var view: Dictionary = views[title]
		_level.show_light(view.get("light", "narrows_noon"))
		if view.has("wren"):
			var at := NarrowsPorto.point_of(view["wren"])
			_wren.global_position = at
			_wren.velocity = Vector3.ZERO
			_wren.camera_rig.yaw = _yaw_to(Vector2(view["towards"][0], view["towards"][1]))
			_wren.camera_rig.snap()
			_wren.camera_rig.pitch = deg_to_rad(view.get("pitch", -7.0))
		_wren.visible = view.has("wren") or not view.has("eye")
		if view.has("eye"):
			eye.fov = view.get("fov", 55.0)
			eye.look_at_from_position(
				NarrowsPorto.point_of(view["eye"]), NarrowsPorto.point_of(view["at"])
			)
			eye.make_current()
		else:
			eye.clear_current()
		for i in 16:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var picture := get_viewport().get_texture().get_image()
		picture.save_jpg("%s/%s.jpg" % [_options["film"], title], 0.92)
		print(title)


func _write_bench() -> void:
	var memory := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)
	var result := {
		"size": [get_viewport().size.x, get_viewport().size.y],
		"frames": _times.size(),
		"frame_ms": _sum_up(_times),
		"gpu_ms": _sum_up(_gpu_times),
		"video_mb": memory / 1048576.0
	}
	var file := FileAccess.open(_options["bench"], FileAccess.WRITE)
	file.store_string(JSON.stringify(result, "\t"))
	print(result)


static func _sum_up(times: PackedFloat32Array) -> Dictionary:
	if times.is_empty():
		return {}
	var sorted := times.duplicate()
	sorted.sort()
	var sum := 0.0
	for time in sorted:
		sum += time
	return {
		"mean": sum / sorted.size(),
		"p99": sorted[int(sorted.size() * 0.99)],
		"worst": sorted[-1],
	}
