## Films the people of a village in their level, as the game moves them.
##
## godot --path . --rendering-driver opengl3 --resolution 1280x720 --fixed-fps 30 \
##   --write-movie OUT.avi res://tools/godot/village_film.tscn \
##   -- <land> <seconds> <shot> [hour] [skip]
## `shot` is the number of a view of village_views/<land>.json, or the id of somebody to follow;
## `skip` seconds go by before the film starts, out of sight.
extends Node

const NearStage := preload("res://tools/godot/near_stage.gd")
const VIEWS := "res://tools/godot/village_views/%s.json"
const FAR := 3.4
## How far one sees in the film (m).
const SEEN := 14.0

var _life: VillageLife
var _who: VillagerRoutine
var _camera := Camera3D.new()
var _side := 0.0
var _world: StillmereWorld


func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	var args := OS.get_cmdline_user_args()
	var land := args[0]
	var look: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(VIEWS % land))
	seed(7)
	_world = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
	_world.with_player = false
	add_child(_world)
	add_child(_camera)
	_camera.fov = 45.0
	_camera.far = 700.0
	_camera.make_current()
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	_life = _world.find_children("*", "VillageLife", true, false)[0]
	var clocks := _world.find_children("*", "DayNightCycle", true, false)
	if not clocks.is_empty():
		clocks[0].time_of_day = float(args[3]) if args.size() > 3 else 9.5
	if args[2].is_valid_int():
		var view: Dictionary = look["views"][int(args[2])]
		_camera.look_at_from_position(_over(view["eye"]), _over(view["target"]))
	else:
		for routine in _life.routines:
			if routine.person["id"] == args[2]:
				_who = routine
		_follow(1.0)
	var skip := float(args[4]) if args.size() > 4 else 0.0
	_life.update_near(_camera.global_position)
	for i in roundi(skip * 20.0):
		for routine in _life.routines:
			routine.advance(0.05, null)
			routine.villager.animator.advance(0.05)
	if _who != null:
		_follow(1.0)
	_world.apply_preset(look["preset"])
	_world.environment.glow_enabled = false
	var centres: Array[Vector3] = [_camera.global_position]
	NearStage.keep(_world, centres, SEEN)
	NearStage.plain_ground(_world, _camera.global_position, SEEN * 2.5)
	NearStage.plain_sky(_world.environment)
	print("FILM starts at ", Time.get_ticks_msec())
	RenderingServer.render_loop_enabled = true
	await get_tree().create_timer(float(args[1])).timeout
	print("FILM ends at ", Time.get_ticks_msec())
	get_tree().quit()


func _process(delta: float) -> void:
	if _who != null:
		_follow(1.0 - exp(-2.5 * delta))


## From the front and the side, where nothing hides them, turning after them slowly.
func _follow(share: float) -> void:
	var at := _who.villager.global_position
	var wanted := _camera.global_position
	var space := _world.get_world_3d().direct_space_state
	for side: float in [0.9, -0.9, 1.4, -1.4, 2.2, -2.2]:
		var turn := _who.villager.global_rotation.y + side
		var eye := at + Vector3(sin(turn) * FAR, 1.5, cos(turn) * FAR)
		var ray := PhysicsRayQueryParameters3D.create(eye, at + Vector3.UP * 0.9)
		ray.exclude = [(_who.villager.get_node("Body") as AnimatableBody3D).get_rid()]
		if space.intersect_ray(ray).is_empty():
			wanted = eye
			break
	_camera.global_position = _camera.global_position.lerp(wanted, share)
	_camera.look_at(at + Vector3.UP * 0.85)


func _over(point: Array) -> Vector3:
	var x := float(point[0])
	var z := float(point[2])
	var ground := float(point[3]) if point.size() > 3 else _world.height_at(x, z)
	return Vector3(x, ground + float(point[1]), z)
