## Films the trip between two refuges of Stillmere: the bench, the guides' page, the page of
## the journey and the arrival, then a run on a road she knows at full road speed (D-062).
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --resolution 1920x1080 --fixed-fps 30 --write-movie out/travel.avi \
##     -s res://tools/godot/capture_travel.gd [-- <folder for stills> <warm up frames> <road>]
## With "road" as third word only the run is filmed. The speeds of the run are printed.
extends SceneTree

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"
const FROM := "S04f"
const TO := "S09c"
const ALSO: PackedStringArray = ["S06f", "S08a"]
## Where Wren stands, from the middle of a refuge (m).
const BESIDE := Vector3(1.8, 0.3, 1.2)
## Seconds of the film at which each thing happens.
const BENCH_AT := 2.0
const GUIDES_AT := 4.0
const CHOOSE_AT := 6.5
const ROAD_AT := 13.0
const END_AT := 21.0
## Shortest road good for the run (m), and how far ahead of her she looks for the way (m).
const ROAD_LENGTH := 90.0
const LOOK_AHEAD := 5.0
## Seconds of the stills, when a folder is given.
const STILLS: Array[float] = [1.0, 3.0, 5.5, 7.4, 8.6, 12.5, 16.0, 19.0]

var _world: Node
var _frame := 0
var _second := 0.0
var _warm_up := 60
var _folder := ""
var _done: Dictionary = {}
## Points of the road of the run, a metre apart, and the one she is heading to.
var _road := PackedVector2Array()
var _next := 0
var _speeds: PackedFloat32Array = []


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		_folder = args[0]
	if args.size() > 1:
		_warm_up = int(args[1])
	if args.has("road"):
		_second = ROAD_AT
		_done = {&"bench": true, &"guides": true, &"choose": true}
	_world = (load(WORLD) as PackedScene).instantiate()
	root.add_child.call_deferred(_world)


func _process(delta: float) -> bool:
	if _world == null or not _world.is_node_ready():
		return false
	_frame += 1
	if _frame == 2:
		_prepare()
	if _frame < _warm_up:
		return false
	_second += delta
	if _once(&"bench", BENCH_AT):
		_world.field.open_bench()
	if _once(&"guides", GUIDES_AT):
		_press_starting(tr("UI.TRAVEL.OPEN"))
	if _once(&"choose", CHOOSE_AT):
		_press_starting(tr("UI.TRAVEL.LAND.STILLMERE") + " · " + tr("UI.TRAVEL.REFUGE." + TO))
	if _once(&"road", ROAD_AT):
		_start_run()
	if not _road.is_empty():
		_steer()
	for at in STILLS:
		if _folder != "" and _once(StringName("still%.1f" % at), at):
			_still(at)
	if _second < END_AT:
		return false
	print("Road speeds every frame (m/s): ", _speeds)
	return true


func _prepare() -> void:
	current_scene = _world
	var session: Node = root.get_node("GameSession")
	session.travel.load_state({})
	session.stores.add_coins(20)
	for id in PackedStringArray([FROM, TO]) + ALSO:
		session.travel.note_refuge(WORLD, id, _world.layout.poi_position(id) + BESIDE)
	_world.player.global_position = _world.layout.poi_position(FROM) + BESIDE


## Puts her on the road nearest to the refuge she reached, all of it known, with a long run ahead.
func _start_run() -> void:
	var paths: Dictionary = _world.layout.paths()
	var near := Vector2(_world.layout.poi_position(TO).x, _world.layout.poi_position(TO).z)
	var best := INF
	for key: String in paths:
		var map := TravelRoads.build({key: paths[key]}, 4.0)
		var points := PackedVector2Array()
		for id in map.stretches:
			points.append_array(map.stretches[id])
		for i in points.size():
			if points[i].distance_to(near) < best and points.size() - i > ROAD_LENGTH:
				best = points[i].distance_to(near)
				_road = points.slice(i)
	var all := TravelRoads.build(paths, 4.0)
	for id in all.stretches:
		root.get_node("GameSession").travel.learn(WORLD, id)
	var player: Player = _world.player
	var start := Vector3(_road[0].x, 0.0, _road[0].y)
	start.y = _world.height_at(start.x, start.z) + 0.3
	player.global_position = start
	player.velocity = Vector3.ZERO
	player.reset_physics_interpolation()
	player.read_device_input = false
	player.input.move = Vector2(0.0, -1.0)
	player.input.sprint = true
	_steer()
	player.camera_rig.snap()


## Turns the view, and with it her run, to the road ahead.
func _steer() -> void:
	var player: Player = _world.player
	var at := Vector2(player.global_position.x, player.global_position.z)
	while _next < _road.size() - 1 and at.distance_to(_road[_next]) < LOOK_AHEAD:
		_next += 1
	var way := _road[_next] - at
	var yaw := MovementMath.yaw_of(Vector3(way.x, 0.0, way.y))
	var rig: Node = player.camera_rig
	rig.yaw = yaw if _speeds.is_empty() else lerp_angle(rig.yaw, yaw, 0.12)
	_speeds.append(snappedf(Vector2(player.velocity.x, player.velocity.z).length(), 0.1))


func _once(what: StringName, at: float) -> bool:
	if _done.has(what) or _second < at:
		return false
	_done[what] = true
	return true


func _press_starting(text: String) -> void:
	for node in root.find_children("*", "Button", true, false):
		var button := node as Button
		if tr(button.text).begins_with(text) and button.is_visible_in_tree():
			button.pressed.emit()
			return
	push_error("No button: " + text)


func _still(at: float) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg("%s/travel_%04.1f.jpg" % [_folder, at], 0.92)
