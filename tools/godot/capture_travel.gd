## Films the trip between two refuges of Stillmere: the bench, the guides' page, the page of
## the journey and the arrival (D-062).
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --resolution 1920x1080 --fixed-fps 30 --write-movie out/travel.avi \
##     -s res://tools/godot/capture_travel.gd [-- <folder for stills> <warm up frames>]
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
const END_AT := 14.0
## Seconds of the stills, when a folder is given.
const STILLS: Array[float] = [1.0, 3.0, 5.5, 7.4, 8.6, 13.0]

var _world: Node
var _frame := 0
var _second := 0.0
var _warm_up := 60
var _folder := ""
var _done: Dictionary = {}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		_folder = args[0]
	if args.size() > 1:
		_warm_up = int(args[1])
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
	for at in STILLS:
		if _folder != "" and _once(StringName("still%.1f" % at), at):
			_still(at)
	return _second >= END_AT


func _prepare() -> void:
	current_scene = _world
	var session: Node = root.get_node("GameSession")
	session.travel.load_state({})
	session.stores.add_coins(20)
	for id in PackedStringArray([FROM, TO]) + ALSO:
		session.travel.note_refuge(WORLD, id, _world.layout.poi_position(id) + BESIDE)
	_world.player.global_position = _world.layout.poi_position(FROM) + BESIDE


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
