## Eight tanks side by side, the same water under eight lights (README.md here). All are seen from
## the same place, so that only the light changes.
## Keys: 1-8 one tank large, 0 all of them; V the next view; space stops the time; mouse drag
## turns the view, wheel nearer and farther.
##
## Pictures and films, after `water_tanks.tscn --`:
## <out_dir> <views> <seconds> <fps> <width> <height> [tanks|all] [changes]
## writes <out_dir>/<view>/<tank>/0000.jpg. View "fila" sees each tank from its place in one long
## row: put side by side along the walls between them, the pictures make one (montage.py).
## `changes` tries other values on the water, as JSON:
## {"murk": 0.75, "body_color": [0.1, 0.16, 0.14]}
extends Node

const SKIES := "res://tools/godot/water_tanks/cieli/vasche.json"
## Eye, point looked at, and angle of view (degrees).
const VIEWS: Dictionary[String, Array] = {
	"largo": [Vector3(9.5, 3.0, 1.8), Vector3(-12.0, -0.9, -0.6), 58.0],
	"radente": [Vector3(-2.5, 0.75, 1.0), Vector3(-20.0, -0.2, 0.2), 50.0],
	"alto": [Vector3(6.8, 5.2, 1.0), Vector3(3.6, -1.0, 0.7), 58.0],
	"riva": [Vector3(13.2, 1.9, 4.6), Vector3(8.2, -0.2, 0.6), 55.0],
	"pali": [Vector3(-9.6, 1.55, 0.2), Vector3(-15.8, -0.1, 0.4), 60.0],
}
## The row: distance between two tanks (m), where the eye starts and ends, and where it looks.
const PITCH := 16.0
const ROW_EYE := Vector3(21.0, 11.0, -1.0)
const ROW_AT := Vector3(-4.0, -3.0, -1.0)
const ROW_FOV := 52.0
## Tank in the middle of the picture, counted from 0, at the start and at the end.
const ROW_WAY := Vector2(1.6, 5.4)
## Tanks farther than this from the middle are out of the picture.
const ROW_SEEN := 2.7
## The water runs this long before the first picture (s).
const EARLY := 20.0
const SETTLE := 8

var tanks: Array[WaterTank] = []
var view := "largo"
var time := EARLY
var running := true

var _alone := -1
var _turned := Vector2.ZERO
var _nearer := 1.0
var _cells: Array[Control] = []
var _grid: GridContainer


func _ready() -> void:
	RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(0.94, 0.34, 1.0, 0.0))
	var args := OS.get_cmdline_user_args()
	var specs: Array = JSON.parse_string(FileAccess.get_file_as_string(SKIES))
	if args.size() >= 6:
		_film(args, specs)
		return
	_grid = GridContainer.new()
	_grid.columns = 4
	_grid.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_grid)
	for spec: Dictionary in specs:
		var frame := SubViewportContainer.new()
		frame.stretch = true
		frame.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		frame.size_flags_vertical = Control.SIZE_EXPAND_FILL
		frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var tank := WaterTank.create(spec, Vector2i(480, 270))
		frame.add_child(tank)
		var words := Label.new()
		words.text = " %d  %s" % [tanks.size() + 1, tank.title]
		frame.add_child(words)
		_grid.add_child(frame)
		_cells.append(frame)
		tanks.append(tank)
	_look()


func _process(delta: float) -> void:
	if _grid == null:
		return
	if running:
		time += delta
	_tell_time()


func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	var drag := event as InputEventMouseMotion
	var button := event as InputEventMouseButton
	if key != null and key.pressed and not key.echo:
		if key.physical_keycode >= KEY_0 and key.physical_keycode <= KEY_8:
			_alone = key.physical_keycode - KEY_1
			for i in _cells.size():
				_cells[i].visible = _alone < 0 or i == _alone
			_grid.columns = 4 if _alone < 0 else 1
		elif key.physical_keycode == KEY_V:
			view = VIEWS.keys()[(VIEWS.keys().find(view) + 1) % VIEWS.size()]
			_turned = Vector2.ZERO
			_nearer = 1.0
		elif key.physical_keycode == KEY_SPACE:
			running = not running
	elif drag != null and drag.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_turned -= drag.relative * 0.005
	elif button != null and button.pressed and button.button_index == MOUSE_BUTTON_WHEEL_UP:
		_nearer = maxf(_nearer * 0.92, 0.15)
	elif button != null and button.pressed and button.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		_nearer = minf(_nearer * 1.08, 3.0)
	_look()


func _look() -> void:
	if _grid == null:
		return
	var at: Vector3 = VIEWS[view][1]
	var away: Vector3 = (VIEWS[view][0] - at) * _nearer
	away = away.rotated(Vector3.UP, _turned.x)
	away = away.rotated(away.cross(Vector3.UP).normalized(), clampf(-_turned.y, -1.2, 1.2))
	for tank in tanks:
		_aim(tank.eye, at + away, at, VIEWS[view][2])


func _aim(eye: Camera3D, from: Vector3, at: Vector3, fov: float) -> void:
	eye.fov = fov
	eye.look_at_from_position(from, at)


func _tell_time() -> void:
	RenderingServer.global_shader_parameter_set(&"water_time", time)
	for tank in tanks:
		tank.ride(time)


func _film(args: PackedStringArray, specs: Array) -> void:
	var fps := float(args[3])
	var frames := maxi(roundi(float(args[2]) * fps), 1)
	var picture := Vector2i(int(args[4]), int(args[5]))
	var wanted := PackedStringArray()
	if args.size() > 6 and args[6] != "all":
		wanted = args[6].split(",")
	var changes: Dictionary = JSON.parse_string(args[7]) if args.size() > 7 else {}
	for spec: Dictionary in specs:
		if not wanted.is_empty() and not String(spec["nome"]) in wanted:
			continue
		var tank := WaterTank.create(spec, picture)
		tank.render_target_update_mode = SubViewport.UPDATE_DISABLED
		tank.set_meta(&"place", specs.find(spec))
		for title: String in changes:
			var value: Variant = changes[title]
			if value is Array:
				value = Color(value[0], value[1], value[2])
			tank.paint.set_shader_parameter(title, value)
		add_child(tank)
		tanks.append(tank)
	RenderingServer.render_loop_enabled = false
	# The sky takes some pictures to reach the light of the shapes.
	for i in SETTLE:
		await _shoot(0.0, 0.0)
	for shown in args[1].split(","):
		view = shown
		var folder := args[0].path_join(view)
		for tank in tanks:
			DirAccess.make_dir_recursive_absolute(folder.path_join(tank.title))
		for n in frames:
			await _shoot(n / fps, float(n) / maxi(frames - 1, 1))
			for tank in tanks:
				tank.get_texture().get_image().save_jpg(
					folder.path_join(tank.title).path_join("%04d.jpg" % n), 0.93
				)
	print("tanks: %d pictures each" % frames)
	get_tree().quit()


## Draws every tank once, `after` seconds from the start and at `share` (0-1) of the way.
func _shoot(after: float, share: float) -> void:
	time = EARLY + after
	_tell_time()
	var along := lerpf(ROW_WAY.x, ROW_WAY.y, smoothstep(0.0, 1.0, share))
	for tank in tanks:
		tank.next_quay.visible = view == "fila"
		if view == "fila":
			if absf(int(tank.get_meta(&"place")) - along) > ROW_SEEN:
				continue
			var aside := Vector3(0.0, 0.0, (int(tank.get_meta(&"place")) - along) * PITCH)
			_aim(tank.eye, ROW_EYE + aside, ROW_AT + aside, ROW_FOV)
		else:
			_aim(tank.eye, VIEWS[view][0], VIEWS[view][1], VIEWS[view][2])
		tank.render_target_update_mode = SubViewport.UPDATE_ONCE
	await get_tree().process_frame
	RenderingServer.force_draw(false)
