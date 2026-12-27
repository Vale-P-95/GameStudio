## The encounter with the kelpie of the Whisper Reeds from the first hoofprint to the page in the
## Bestiary, played by the game itself in Stillmere and seen by a film camera.
##
## Usage (Forward+, the graphics of the game):
##   tools/godot/model_lab/godot_forward.sh --path . --fixed-fps 30 \
##     --write-movie <file.avi> res://tools/film/incontro_kelpie.tscn -- [from=<shot>] [to=<shot>]
## A film is as large as the project window, 1152x648: for 1080p put an override.cfg in the copy
## that films, with window/size/viewport_width=1920 and viewport_height=1080 under [display].
## The frames between shots are not drawn; it prints "FILM KEEP <first> <last>" for those to keep.
extends Node

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"
const SHOTS: Array[StringName] = [
	&"prints",
	&"tongue",
	&"grazing",
	&"coming",
	&"kneeling",
	&"mounted",
	&"pool",
	&"rearing",
	&"charge",
	&"bridle",
	&"page",
	&"under"
]

var _world: StillmereWorld
var _scenes: KelpieScenes
var _wren: Player
var _camera := Camera3D.new()
var _from := 0
var _to := SHOTS.size() - 1
var _first_frame := 0
## The view of the shot: where the camera stands and looks, asked again at every frame.
var _view: Callable
var _eye := Vector3.ZERO
var _aim := Vector3.ZERO
var _cut := true
var _side := Vector3.FORWARD
## What Wren does at every tick: Callable(input: PlayerInput).
var _acting: Callable


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("from="):
			_from = SHOTS.find(StringName(arg.trim_prefix("from=")))
		elif arg.begins_with("to="):
			_to = SHOTS.find(StringName(arg.trim_prefix("to=")))
	seed(7)
	# Words keep the share of the screen that they have in the game.
	get_window().content_scale_size = Vector2i(1152, 648)
	RenderingServer.render_loop_enabled = false
	_world = load(WORLD).instantiate()
	_world.show_poi_labels = false
	add_child(_world)
	await _seconds(0.5)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	for hud in get_tree().root.find_children("*", "Hud", true, false):
		hud.visible = false
	get_tree().paused = false
	_wren = _world.player as Player
	_wren.read_device_input = false
	for node in _world.get_children():
		if node is KelpieScenes:
			_scenes = node
	_camera.fov = 45.0
	_camera.far = 2000.0
	add_child(_camera)
	_camera.make_current()
	for index in range(_from, _to + 1):
		await call("_shot_" + SHOTS[index])
		_stop()
	print("FILM END")
	get_tree().quit()


func _process(delta: float) -> void:
	if not _view.is_valid():
		return
	var wanted: Array = _view.call()
	var ease_in := 1.0 if _cut else 1.0 - exp(-4.0 * delta)
	_eye = _eye.lerp(wanted[0], ease_in)
	_aim = _aim.lerp(wanted[1], ease_in)
	var floor_height := maxf(_world.height_at(_eye.x, _eye.z), 0.0) + 0.3
	_eye.y = maxf(_eye.y, floor_height)
	_cut = false
	_camera.look_at_from_position(_eye, _aim)


func _physics_process(_delta: float) -> void:
	if _wren == null:
		return
	_wren.input.move = Vector2.ZERO
	_wren.input.dodge_pressed = false
	if _acting.is_valid():
		_acting.call(_wren.input)


## Draws from here, after a moment that settles exposure, rings and grass.
func _roll(view: Callable) -> void:
	_view = view
	_cut = true
	RenderingServer.render_loop_enabled = true
	await _seconds(0.4)
	_cut = true
	_first_frame = Engine.get_process_frames()


func _stop() -> void:
	print("FILM KEEP %d %d" % [_first_frame, Engine.get_process_frames()])
	RenderingServer.render_loop_enabled = false
	_view = Callable()
	_acting = Callable()


func _shot_prints() -> void:
	_clock(16.0)
	_place(Vector2(262.0, -255.0), KelpieScenes.HOME)
	await _seconds(3.0)
	var clock := {"t": 0.0}
	await _roll(
		func() -> Array:
			clock["t"] += 1.0 / 30.0
			var t: float = clock["t"]
			var at := KelpieScenes.HOME.lerp(KelpieScenes.PRINTS[0], 0.05 + t * 0.07)
			var ahead := KelpieScenes.HOME.lerp(KelpieScenes.PRINTS[0], 0.55 + t * 0.09)
			return [_on_ground(at, 1.25), _on_ground(ahead, 0.0)]
	)
	await _seconds(4.0)


func _shot_tongue() -> void:
	await _night(Vector2(265.0, -257.5))
	_acting = _walk_to.bind(Vector2(254.0, -248.0))
	await _roll(
		func() -> Array:
			var back := (_flat(_wren.global_position) - KelpieScenes.HOME).normalized()
			var at := _flat(_wren.global_position) + back * 3.4 + back.orthogonal() * 1.3
			return [_on_ground(at, 1.9), _on_ground(KelpieScenes.HOME, 1.0)]
	)
	await _seconds(4.5)


func _shot_grazing() -> void:
	if _scenes.kelpie == null:
		await _night(Vector2(259.0, -252.5))
	_acting = _walk_to.bind(Vector2(254.0, -248.0))
	await _roll(_head_view)
	await _until(KelpieMind.State.LOOKING, 10.0)
	await _seconds(1.9)


func _shot_coming() -> void:
	if _scenes.kelpie == null:
		await _night(Vector2(254.0, -248.0))
	await _until(KelpieMind.State.APPROACHING, 12.0)
	await _seconds(1.0)
	await _roll(_beside.bind(-55.0, 6.0, 1.5, 0.9))
	await _seconds(3.2)


func _shot_kneeling() -> void:
	if _scenes.kelpie == null:
		await _night(Vector2(254.0, -248.0))
	await _until(KelpieMind.State.INVITING, 20.0)
	await _roll(_beside.bind(62.0, 5.2, 1.5, 0.8))
	await _seconds(2.7)


func _shot_mounted() -> void:
	if _scenes.mind.state != KelpieMind.State.INVITING:
		await _night(Vector2(254.0, -248.0))
		await _until(KelpieMind.State.INVITING, 20.0)
		await _seconds(2.7)
	_acting = func(input: PlayerInput) -> void:
		_walk_to(input, _flat(_scenes.kelpie.global_position))
	await _roll(_beside.bind(78.0, 6.2, 1.7, 1.2))
	var waited := 0.0
	while waited < 4.0 and _scenes.kelpie.distance_to(_wren.global_position) > 1.35:
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
	_acting = Callable()
	_scenes.climb_on()
	await _seconds(3.4)


func _shot_pool() -> void:
	await _roll(_beside.bind(112.0, 7.5, 2.2, 0.6))
	await _until(KelpieMind.State.RETURNING, 8.0)


func _shot_rearing() -> void:
	if _scenes.kelpie == null:
		await _night(Vector2(266.0, -258.0))
	await _until(KelpieMind.State.GRAZING, 12.0)
	_wren.health.heal(200.0)
	_place(Vector2(252.6, -246.0), KelpieScenes.HOME)
	await _seconds(1.0)
	_scenes.mind.provoke()
	await _until(KelpieMind.State.REARING, 6.0)
	await _roll(_beside.bind(34.0, 5.4, 0.7, 1.7))
	await _until(KelpieMind.State.CHARGING, 4.0)


## Wren steps aside at the last moment.
func _shot_charge() -> void:
	var away := _wren.global_position - _scenes.kelpie.global_position
	var side := Vector3(away.x, 0.0, away.z).normalized().cross(Vector3.UP)
	var seen := {"t": 0.0}
	_acting = func(input: PlayerInput) -> void:
		seen["t"] += 1.0 / Engine.physics_ticks_per_second
		if seen["t"] < 0.9:
			input.move = _on_screen(side)
			input.dodge_pressed = seen["t"] < 0.02
	var still := _wren.global_position
	await _roll(
		func() -> Array:
			var kelpie := _scenes.kelpie.global_position
			var eye := still + away.normalized() * 4.5 - side * 3.4 + Vector3.UP * 1.3
			return [eye, kelpie + Vector3.UP * 1.0]
	)
	await _until(KelpieMind.State.STUMBLING, 5.0)


func _shot_bridle() -> void:
	await _roll(_head_view.bind(4.8, 42.0))
	await _seconds(1.0)
	_scenes.take_bridle()
	await _seconds(3.6)


func _shot_page() -> void:
	_acting = func(input: PlayerInput) -> void:
		var gap := _flat(_scenes.kelpie.global_position) - _flat(_wren.global_position)
		if gap.length() > 1.9:
			_walk_to(input, _flat(_scenes.kelpie.global_position))
	await _seconds(1.5)
	await _roll(_beside.bind(-40.0, 4.4, 1.6, 1.1))
	await _seconds(2.5)


func _shot_under() -> void:
	_acting = Callable()
	_scenes.write_page()
	await _seconds(1.2)
	await _roll(_beside.bind(150.0, 6.5, 1.8, 0.8))
	var waited := 0.0
	while waited < 9.0 and _scenes.kelpie != null:
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
	await _seconds(1.5)


## A view of the kelpie from `angle` degrees off its nose, `far` metres away and `up` over it. The
## side is that of the cut: the camera goes along with it and does not turn when it turns.
func _beside(angle: float, far: float, up: float, aim_up: float) -> Array:
	if _scenes.kelpie == null:
		return [_eye, _aim]
	var kelpie := _scenes.kelpie
	if _cut:
		_side = Vector3(kelpie.forward().x, 0.0, kelpie.forward().y)
	var ahead := _side
	var at := kelpie.global_position
	at.y = maxf(at.y, -0.4)
	var from := at + ahead.rotated(Vector3.UP, deg_to_rad(angle)) * far + Vector3.UP * up
	return [from, at + ahead * 0.5 + Vector3.UP * aim_up]


## Near its head, which it follows as it comes up from the grass.
func _head_view(far := 4.0, angle := -28.0) -> Array:
	var skeleton := _scenes.kelpie.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var bone := skeleton.get_bone_global_pose(skeleton.find_bone("head"))
	var head := skeleton.to_global(bone.origin)
	# From the side of Wren: it turns to look at them, and so to the camera.
	var kelpie := _scenes.kelpie.global_position
	if _cut:
		_side = (_wren.global_position - kelpie).slide(Vector3.UP).normalized()
	var from := kelpie + _side.rotated(Vector3.UP, deg_to_rad(angle)) * far + Vector3.UP * 1.2
	return [from, head.lerp(kelpie + Vector3.UP, 0.3)]


func _walk_to(input: PlayerInput, target: Vector2) -> void:
	var gap := target - _flat(_wren.global_position)
	input.walking = true
	input.move = (
		_on_screen(Vector3(gap.x, 0.0, gap.y).limit_length(1.0))
		if gap.length() > 0.3
		else Vector2.ZERO
	)


## The camera-relative stick that walks along `way`.
func _on_screen(way: Vector3) -> Vector2:
	var local := way.rotated(Vector3.UP, -_wren.camera_yaw)
	return Vector2(local.x, local.z)


func _night(wren: Vector2) -> void:
	_clock(22.5)
	_place(wren, KelpieScenes.HOME)
	await _seconds(3.0)


func _clock(hour: float) -> void:
	for node in _world.find_children("*", "DayNightCycle", true, false):
		node.set("day_minutes", 0.0)
		node.set("time_of_day", hour)
		node.call("apply")


func _place(at: Vector2, toward: Vector2) -> void:
	_wren.global_position = _on_ground(at, 0.1)
	_wren.velocity = Vector3.ZERO
	var visual := _wren.get_node_or_null("Visual") as Node3D
	if visual != null:
		visual.rotation.y = atan2(at.x - toward.x, at.y - toward.y)


func _on_ground(at: Vector2, up: float) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.y) + up, at.y)


func _flat(at: Vector3) -> Vector2:
	return Vector2(at.x, at.z)


func _seconds(seconds: float) -> void:
	for i in roundi(seconds * Engine.physics_ticks_per_second):
		await get_tree().physics_frame


func _until(state: KelpieMind.State, limit: float) -> void:
	var waited := 0.0
	while waited < limit and (_scenes.kelpie == null or _scenes.mind.state != state):
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
	prints("FILM", KelpieMind.State.keys()[state], "after %.1f s" % waited)
