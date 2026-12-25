## A sheet of what waits in a level: weapons, chests, containers, collectibles and the stall.
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --fixed-fps 30 -s res://tools/godot/capture_finds.gd -- \
##     <scene> <out.jpg> [name,...] [turn] [open] [hour]
## Without names every weapon is taken. <turn> moves the camera around it (degrees). A name can
## carry its own view, "name:turn:distance:height" (degrees, metres),
## and can be there more than once. "open" shows containers open.
## With "-" for <out.jpg> it only prints, also without a display (--headless).
## Prints for each place its height over the ground and the water, and what stands in it.
extends SceneTree

const CELL := Vector2i(640, 400)
const COLUMNS := 3
const SETTLE := 24
const PAUSE := 8
## How far a software card draws, and casts shadows (m).
const NEAR_VIEW := 140.0
const NEAR_SHADOWS := 30.0

var _world: Node3D
var _camera := Camera3D.new()
var _places: Array[Node3D] = []
var _cells: Array[Image] = []
## What each picture shows, beside the place of the same number: [name, turn, distance, height].
var _views: Array[PackedStringArray] = []
var _args: PackedStringArray
var _frame := 0


func _initialize() -> void:
	_args = OS.get_cmdline_user_args()
	root.size = CELL * 3 / 2
	_world = (load(_args[0]) as PackedScene).instantiate()
	# Only the frames that are kept get drawn: slow software renderers need it.
	RenderingServer.render_loop_enabled = false
	root.add_child.call_deferred(_world)
	if _software() and root.has_node("PipelineWarmup"):
		root.get_node("PipelineWarmup").queue_free()


func _process(_delta: float) -> bool:
	_frame += 1
	if _frame < SETTLE:
		return false
	if _frame == SETTLE:
		_start()
		if _args[1] == "-":
			return true
	var step := (_frame - SETTLE) % PAUSE
	var at := (_frame - SETTLE) / PAUSE
	if step == 0:
		if at >= _places.size():
			_save()
			return true
		_look_at(_places[at], _views[at])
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
	var asked: Array[PackedStringArray] = []
	for entry in _args[2].split(",", false) if _args.size() > 2 else PackedStringArray():
		asked.append(entry.split(":"))
	var all: Array = (
		finds.get("spots") + ([finds.get("stall")] if finds.get("stall") != null else [])
	)
	if not asked.is_empty() and _world.has_node("Collectibles"):
		all += _world.get_node("Collectibles").get("spots")
	for place: Node3D in all:
		if asked.is_empty():
			_add(place, [])
		for view in asked:
			if view[0] == String(place.name):
				_add(place, view)
	if _args.size() > 5:
		for cycle in root.find_children("*", "DayNightCycle", true, false):
			cycle.set("time_of_day", float(_args[5]))
	(_world.get("player") as Node3D).process_mode = Node.PROCESS_MODE_DISABLED
	_camera.fov = 45.0
	_camera.far = 400.0
	root.add_child(_camera)
	if _software():
		_go_light()


## True on a card imitated by the processor (llvmpipe): right shapes, very slow.
static func _software() -> bool:
	return RenderingServer.get_video_adapter_name().contains("llvmpipe")


## Leaves out what a software card cannot hold in memory; light, shadows and colours stay.
func _go_light() -> void:
	_camera.far = NEAR_VIEW
	root.msaa_3d = Viewport.MSAA_DISABLED
	(_world.get("sun") as DirectionalLight3D).directional_shadow_max_distance = NEAR_SHADOWS
	var environment := _world.get("environment") as Environment
	environment.volumetric_fog_enabled = false
	environment.ssao_enabled = false
	environment.ssil_enabled = false
	environment.ssr_enabled = false
	environment.sdfgi_enabled = false
	for probe: Node3D in _world.find_children("*", "ReflectionProbe", true, false):
		probe.visible = false
	# It crashes on this filter of the ground (see playtester/photographer.gd).
	var ground: Shader = _world.get("terrain").material.shader_override
	if ground != null:
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")


func _add(place: Node3D, view: PackedStringArray) -> void:
	_places.append(place)
	_views.append(view)
	_report(place)


func _look_at(place: Node3D, view: PackedStringArray) -> void:
	var stall := place.name == &"WeaponStall"
	var turn := deg_to_rad(float(_args[3]) if _args.size() > 3 else 20.0)
	var far := 6.0 if stall else 3.6
	var high := 0.9
	if view.size() == 4:
		turn = deg_to_rad(float(view[1]))
		far = float(view[2])
		high = float(view[3])
	if _args.size() > 4 and _args[4] == "open":
		for box in place.get_children():
			if box.has_method("open_time"):
				box.call("open", false)
				var clip := box.find_children("*", "AnimationPlayer", true, false)
				if not clip.is_empty():
					clip[0].call("advance", 20.0)
	var out := place.global_basis * Vector3(sin(turn), 0.0, cos(turn))
	var middle := place.global_position + Vector3.UP * (0.9 if stall else 0.55)
	_camera.look_at_from_position(middle + out * far + Vector3.UP * high, middle)
	_camera.make_current()
	# Wren beside it, for scale and so that the land draws its near detail here.
	var wren := _world.get("player") as Node3D
	wren.global_position = place.global_position - out * 0.6 + _camera.global_basis.x * -1.5


func _report(place: Node3D) -> void:
	var at := place.global_position
	var ground: float = _world.call("height_at", at.x, at.z)
	var box := BoxShape3D.new()
	box.size = Vector3(0.5, 0.3, 0.5)
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = box
	query.transform.origin = at + Vector3.UP * 0.25
	var inside: Array[String] = []
	for hit in _world.get_world_3d().direct_space_state.intersect_shape(query):
		var body: Node = hit.collider
		if not place.is_ancestor_of(body):
			inside.append(String(_world.get_path_to(body)))
	print("PLACE %s y=%.2f ground=%.2f at=%s in=%s" % [place.name, at.y, ground, at, inside])


func _save() -> void:
	var rows := ceili(float(_cells.size()) / COLUMNS)
	var sheet := Image.create(CELL.x * COLUMNS, CELL.y * rows, false, Image.FORMAT_RGB8)
	for i in _cells.size():
		_cells[i].convert(Image.FORMAT_RGB8)
		var at := Vector2i(i % COLUMNS, i / COLUMNS) * CELL
		sheet.blit_rect(_cells[i], Rect2i(Vector2i.ZERO, CELL), at)
	sheet.save_jpg(_args[1], 0.88)
