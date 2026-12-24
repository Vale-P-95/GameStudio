## A sheet of the land weapons where they wait in a level: finds, chests and the stall.
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --fixed-fps 30 -s res://tools/godot/capture_finds.gd -- \
##     <scene> <out.jpg> [name,...] [turn]
## Without names every place is taken. <turn> moves the camera around it (degrees).
extends SceneTree

const CELL := Vector2i(640, 400)
const COLUMNS := 3
const SETTLE := 24
const PAUSE := 8

var _world: Node3D
var _camera := Camera3D.new()
var _places: Array[Node3D] = []
var _cells: Array[Image] = []
var _args: PackedStringArray
var _frame := 0


func _initialize() -> void:
	_args = OS.get_cmdline_user_args()
	root.size = CELL * 3 / 2
	_world = (load(_args[0]) as PackedScene).instantiate()
	# Only the frames that are kept get drawn: slow software renderers need it.
	RenderingServer.render_loop_enabled = false
	root.add_child.call_deferred(_world)


func _process(_delta: float) -> bool:
	_frame += 1
	if _frame < SETTLE:
		return false
	if _frame == SETTLE:
		_start()
	var step := (_frame - SETTLE) % PAUSE
	var at := (_frame - SETTLE) / PAUSE
	if step == 0:
		if at >= _places.size():
			_save()
			return true
		_look_at(_places[at])
	elif step == PAUSE - 3:
		RenderingServer.render_loop_enabled = true
	elif step == PAUSE - 1:
		var picture := root.get_texture().get_image()
		picture.resize(CELL.x, CELL.y, Image.INTERPOLATE_LANCZOS)
		_cells.append(picture)
		RenderingServer.render_loop_enabled = false
	return false


func _start() -> void:
	paused = false
	for layer: CanvasLayer in root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	# No game types here: this script is read before the autoloads they need.
	var finds := _world.get_node("WeaponFinds")
	var wanted := _args[2].split(",", false) if _args.size() > 2 else PackedStringArray()
	for place: Node3D in finds.get("spots") + [finds.get("stall")]:
		if wanted.is_empty() or wanted.has(String(place.name)):
			_places.append(place)
	(_world.get("player") as Node3D).process_mode = Node.PROCESS_MODE_DISABLED
	_camera.fov = 45.0
	_camera.far = 400.0
	root.add_child(_camera)


func _look_at(place: Node3D) -> void:
	var stall := place.name == &"WeaponStall"
	var turn := deg_to_rad(float(_args[3]) if _args.size() > 3 else 20.0)
	var out := place.global_basis * Vector3(sin(turn), 0.0, cos(turn))
	var middle := place.global_position + Vector3.UP * (0.9 if stall else 0.55)
	_camera.look_at_from_position(middle + out * (6.0 if stall else 3.6) + Vector3.UP * 0.9, middle)
	_camera.make_current()
	# Wren beside it, for scale and so that the land draws its near detail here.
	var wren := _world.get("player") as Node3D
	wren.global_position = place.global_position - out * 0.6 + _camera.global_basis.x * -1.5


func _save() -> void:
	var rows := ceili(float(_cells.size()) / COLUMNS)
	var sheet := Image.create(CELL.x * COLUMNS, CELL.y * rows, false, Image.FORMAT_RGB8)
	for i in _cells.size():
		_cells[i].convert(Image.FORMAT_RGB8)
		var at := Vector2i(i % COLUMNS, i / COLUMNS) * CELL
		sheet.blit_rect(_cells[i], Rect2i(Vector2i.ZERO, CELL), at)
	sheet.save_jpg(_args[1], 0.88)
