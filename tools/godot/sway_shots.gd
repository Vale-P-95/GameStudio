## Pictures of kit pieces that move with the wind: one row per piece, one column per moment, with
## the piece as modelled in the first column. A strip that comes apart shows at once.
##   xvfb-run godot --path . --rendering-method forward_plus --fixed-fps 3 \
##     res://tools/godot/sway_shots.tscn -- <out.jpg> <piece> [piece...] [yaw=30] [size=300]
extends Node3D

const MOMENTS: Array[int] = [2, 4, 6, 8, 10]

var _pieces: Array[String] = []
var _out := ""
var _yaw := 30.0
var _side := 300
var _sheet: Image
var _view := SubViewport.new()
var _index := -1
var _frame := 0
var _node: MeshInstance3D
var _still: Mesh
var _moving: Mesh
var _camera := Camera3D.new()
var _wind := WindField.new()


func _ready() -> void:
	# The first-run notice of the game pauses the tree.
	process_mode = Node.PROCESS_MODE_ALWAYS
	# Its black cover would hide the first pieces.
	get_node("/root/PipelineWarmup").set_process(false)
	for word in OS.get_cmdline_user_args():
		if word.begins_with("yaw="):
			_yaw = float(word.trim_prefix("yaw="))
		elif word.begins_with("size="):
			_side = int(word.trim_prefix("size="))
		elif _out == "":
			_out = word
		else:
			_pieces.append(word)
	# A view of its own: menus and notices of the game stay out of the picture.
	_view.size = Vector2i(_side, _side)
	_view.own_world_3d = true
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_view)
	_sheet = Image.create(_side * MOMENTS.size(), _side * _pieces.size(), false, Image.FORMAT_RGB8)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, 40, 0)
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.background_color = Color(0.62, 0.7, 0.76)
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color(0.8, 0.85, 0.95)
	sky.environment.ambient_light_energy = 0.6
	_wind.vegetation = false
	_wind.strength = 1.2
	_node = MeshInstance3D.new()
	for node: Node in [sun, sky, _wind, _node, _camera]:
		_view.add_child(node)
	_camera.fov = 30.0


func _process(_delta: float) -> void:
	if _index < 0 or _frame > MOMENTS[-1]:
		_index += 1
		_frame = 0
		if _index >= _pieces.size():
			_sheet.save_jpg(_out, 0.88)
			print("done in %d ms" % Time.get_ticks_msec())
			get_tree().quit()
			return
		print("%s at %d ms" % [_pieces[_index], Time.get_ticks_msec()])
		_frame_piece(_pieces[_index])
	# The picture is the one drawn in the frame before.
	var column := MOMENTS.find(_frame)
	if column >= 0:
		_take(column)
	_node.mesh = _still if _frame < MOMENTS[0] else _moving
	_frame += 1


func _take(column: int) -> void:
	var shot := _view.get_texture().get_image()
	shot.convert(Image.FORMAT_RGB8)
	_sheet.blit_rect(shot, Rect2i(0, 0, _side, _side), Vector2i(column * _side, _index * _side))


func _frame_piece(piece: String) -> void:
	_moving = KitLibrary.mesh(piece, 0)
	_still = _moving.duplicate() as Mesh
	for i in _still.get_surface_count():
		var paint := _still.surface_get_material(i) as ShaderMaterial
		if paint != null and paint.get_shader_parameter("sway_count") != null:
			paint = paint.duplicate() as ShaderMaterial
			paint.set_shader_parameter("sway_count", 0)
			paint.next_pass = null
			_still.surface_set_material(i, paint)
	var box := _still.get_aabb()
	var far := maxf(box.size.length(), 0.5) * 1.9
	var way := Basis.from_euler(Vector3(deg_to_rad(-8.0), deg_to_rad(_yaw), 0.0))
	_camera.position = box.get_center() + way * Vector3(0.0, 0.0, far)
	_camera.look_at(box.get_center())
