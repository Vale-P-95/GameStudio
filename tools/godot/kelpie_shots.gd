## The kelpie of the Whisper Reeds, seen in the level: stills of each moment of the encounter
## and the frame times at 1920x1080.
##
## Usage (windowed, Forward+):
##   godot --path . --resolution 1920x1080 --disable-vsync \
##     res://tools/godot/kelpie_shots.tscn -- <out folder>
extends Node

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"
const SIZE := Vector2i(1920, 1080)

var _world: StillmereWorld
var _scenes: KelpieScenes
var _player: Player
var _camera := Camera3D.new()
var _out := ""
var _times: PackedFloat32Array = []
var _timing := false
var _report := {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0] if args.size() > 0 else "user://kelpie"
	DirAccess.make_dir_recursive_absolute(_out)
	_world = load(WORLD).instantiate()
	_world.show_poi_labels = false
	add_child(_world)
	await _seconds(0.5)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = SIZE
	_player = _world.player as Player
	_player.read_device_input = false
	for node in _world.get_children():
		if node is KelpieScenes:
			_scenes = node
	add_child(_camera)
	_camera.fov = 55.0

	# By day: the wet hoofprints out of the pool.
	_clock(16.0)
	_wren(Vector2(252.0, -249.0))
	await _seconds(4.0)
	await _shot("01_day_prints", Vector3(249.0, 2.4, -245.0), Vector3(240.0, -0.3, -233.0))

	# By night.
	_clock(22.5)
	_wren(Vector2(266.0, -258.0))
	await _seconds(5.0)
	await _shot("02_grazing", Vector3(252.0, 1.6, -235.0), Vector3(245.0, 0.9, -240.0))
	_timing = true
	_wren(Vector2(255.0, -247.0))
	await _until(KelpieMind.State.INVITING, 14.0)
	await _seconds(3.2)
	await _around("03_invite")
	_report["near"] = _take_times()
	_scenes.climb_on()
	await _seconds(1.6)
	await _around("04_dragged")
	await _seconds(2.4)
	await _around("05_into_the_pool")
	await _seconds(4.0)
	_wren(Vector2(255.0, -247.0))
	await _until(KelpieMind.State.GRAZING, 30.0)
	_scenes.mind.provoke()
	await _seconds(1.0)
	await _around("06_rear")
	await _until(KelpieMind.State.CHARGING, 4.0)
	await _seconds(0.35)
	await _around("07_charge")
	await _until(KelpieMind.State.STUMBLING, 4.0)
	await _seconds(0.5)
	await _around("08_shake")
	_scenes.take_bridle()
	await _seconds(3.6)
	await _around("09_bridled")
	_report["action"] = _take_times()
	_scenes.write_page()
	await _seconds(9.0)
	if _scenes.kelpie != null:
		await _around("10_going_under")
	_report["health_left"] = _player.health.current
	_report["lines"] = GameSession.bestiary.lines_of(&"kelpie")
	var file := FileAccess.open(_out.path_join("kelpie_report.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(_report, "  "))
	file.close()
	get_tree().quit()


func _process(delta: float) -> void:
	if _timing:
		_times.append(delta * 1000.0)


func _take_times() -> Dictionary:
	var sorted := _times.duplicate()
	sorted.sort()
	_times.clear()
	if sorted.is_empty():
		return {}
	var total := 0.0
	for t in sorted:
		total += t
	return {
		"frames": sorted.size(),
		"mean_ms": total / sorted.size(),
		"p95_ms": sorted[int(sorted.size() * 0.95)],
		"p99_ms": sorted[int(sorted.size() * 0.99)],
	}


func _clock(hour: float) -> void:
	for node in _world.find_children("*", "DayNightCycle", true, false):
		node.set("day_minutes", 0.0)
		node.set("time_of_day", hour)
		node.call("apply")


func _wren(at: Vector2) -> void:
	_player.global_position = Vector3(at.x, _world.height_at(at.x, at.y) + 0.2, at.y)
	_player.velocity = Vector3.ZERO


func _seconds(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(state: KelpieMind.State, limit: float) -> void:
	var waited := 0.0
	while waited < limit and (_scenes.kelpie == null or _scenes.mind.state != state):
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second


## A still of the kelpie from its quarter, with whoever is beside it.
func _around(title: String) -> void:
	var kelpie := _scenes.kelpie
	if kelpie == null:
		return
	var side := Vector3(kelpie.forward().x, 0.0, kelpie.forward().y)
	var from := side.rotated(Vector3.UP, deg_to_rad(62.0)) * 6.0
	var at := kelpie.global_position
	at.y = maxf(at.y, 0.0)
	await _shot(title, at + from + Vector3.UP * 2.0, at + Vector3.UP * 1.0)


func _shot(title: String, from: Vector3, at: Vector3) -> void:
	var timing := _timing
	_timing = false
	var before := get_viewport().get_camera_3d()
	_camera.look_at_from_position(from, at)
	_camera.make_current()
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_out.path_join(title + ".png"))
	if before != null:
		before.make_current()
	_timing = timing
