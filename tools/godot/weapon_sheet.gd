## Sheet of whole weapons as the game draws them: alone from any side, and on the real Wren (hand,
## guard, back, blows). To compare a new weapon with its plate and see how it is carried.
##
## Usage: tools/godot/model_lab/godot_forward.sh --path . res://tools/godot/weapon_sheet.tscn -- \
##   <out.jpg> <columns> <WxH> <view> [view...]
## A view is one of (angles in degrees, metres; weapon = file in resources/weapons/regional/):
##   still,<weapon>[+off],<yaw>,<pitch>,<height of the middle>,<frame height>
##   wren,<weapon>,<idle|guard|back|attack|heavy>,<seconds>,<yaw>,<middle>,<frame height>
## A weapon grows upwards. Alone it has its face at yaw 70-90 and its edge at yaw 0; Wren looks at
## the camera at yaw 150 and turns the back to it at -20.
extends Node

const PLAYER := preload("res://src/gameplay/player/player.tscn")
const WEAPONS := "res://src/resources/weapons/regional/%s.tres"
const FOV := 24.0
const BACKGROUND := Color("#e9dcc3")
const TICKS := 60.0
## Physics frames for the pose to settle before a move.
const SETTLE := 45

var _size := Vector2i(600, 600)
var _viewport := SubViewport.new()
var _camera := Camera3D.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var columns := int(args[1])
	var size := args[2].split("x")
	_size = Vector2i(int(size[0]), int(size[1]))
	_build_stage()
	var cells: Array[Image] = []
	for view in args.slice(3):
		var words := view.split(",")
		if words[0] == "still":
			await _still(words)
		else:
			await _on_wren(words)
		cells.append(_viewport.get_texture().get_image())
		for node in _viewport.get_children():
			if node.has_meta(&"shown"):
				node.free()
	var rows := ceili(cells.size() / float(columns))
	var sheet := Image.create(_size.x * columns, _size.y * rows, false, Image.FORMAT_RGB8)
	for i in cells.size():
		cells[i].convert(Image.FORMAT_RGB8)
		var at := Vector2i(i % columns, i / columns) * _size
		sheet.blit_rect(cells[i], Rect2i(Vector2i.ZERO, _size), at)
	sheet.save_jpg(args[0], 0.92)
	print("wrote ", args[0])
	get_tree().quit()


func _still(words: PackedStringArray) -> void:
	var second := words[1].ends_with("+off")
	var weapon: Weapon = load(WEAPONS % words[1].trim_suffix("+off"))
	var model := WeaponVisual.build(weapon, true, second)
	model.set_meta(&"shown", true)
	_viewport.add_child(model)
	# In the hand a weapon points along -Z: stand it up, face to the camera.
	model.basis = Basis(Vector3.RIGHT, PI / 2.0)
	_look(float(words[2]), float(words[3]), float(words[4]), float(words[5]))
	await _draw()


func _on_wren(words: PackedStringArray) -> void:
	var weapon: Weapon = load(WEAPONS % words[1])
	var wren := PLAYER.instantiate() as Player
	wren.set_meta(&"shown", true)
	wren.read_device_input = false
	wren.stats = wren.stats.duplicate()
	wren.stats.melee_weapons = [weapon] as Array[Weapon]
	_viewport.add_child(wren)
	wren.weapon_drawn = words[2] != "back"
	wren.input.block_held = words[2] == "guard"
	await _wait(SETTLE)
	wren.input.attack_light_pressed = words[2] == "attack"
	wren.input.attack_heavy_pressed = words[2] == "heavy"
	await _wait(roundi(float(words[3]) * TICKS))
	_look(float(words[4]), 6.0, float(words[5]), float(words[6]))
	get_tree().paused = true
	await _draw()
	get_tree().paused = false


func _wait(ticks: int) -> void:
	_viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	for i in ticks:
		await get_tree().physics_frame


func _look(yaw: float, pitch: float, middle: float, height: float) -> void:
	var target := Vector3(0.0, middle, 0.0)
	var way := Basis.from_euler(Vector3(deg_to_rad(-pitch), deg_to_rad(yaw), 0.0)) * Vector3.BACK
	var away := height * 0.5 / tan(deg_to_rad(FOV * 0.5))
	_camera.look_at_from_position(target + way * away, target)
	_camera.make_current()


func _draw() -> void:
	_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in 4:
		await RenderingServer.frame_post_draw


func _build_stage() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_viewport.size = _size
	_viewport.own_world_3d = true
	_viewport.msaa_3d = Viewport.MSAA_4X
	_viewport.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(_viewport)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = BACKGROUND
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.93, 0.92, 1.0)
	env.environment.ambient_light_energy = 0.5
	env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_viewport.add_child(env)
	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-38, 32, 0)
	key.light_color = Color(1.0, 0.96, 0.88)
	key.light_energy = 0.95
	key.shadow_enabled = true
	key.directional_shadow_max_distance = 8.0
	_viewport.add_child(key)
	_camera.fov = FOV
	_camera.near = 0.02
	_viewport.add_child(_camera)
	var ground := StaticBody3D.new()
	ground.collision_layer = StillmereWorld.LAYER_WORLD
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	ground.add_child(shape)
	_viewport.add_child(ground)
