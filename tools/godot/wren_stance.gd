## Plays the real player through a list of commands and photographs or measures her: to check the
## stances with the sword and how she goes in and out of them.
##
## godot --fixed-fps 60 --path . -s tools/godot/wren_stance.gd -- <out folder> <name> <pixels> \
##     <view,view...> <from-to/every> <tick=command,tick=command...>
## command = key (draw or sheathe), light, heavy, walk, run, stop, alert, calm, low
## ticks = 60ths of a second
## view = degrees around her from the front (0 front, 90 her left, 180 back, 270 her right), or
## hand, palm, thumb (close on the right hand), other, other_front, other_back, other_in (the left
## one), feet
## Writes <name>_<tick>_<view>.png and <name>.json with bones, sword and clip at every tick.
## With 0 pixels it writes only the .json, and works with --headless.
extends SceneTree

const Poses := preload("res://tools/godot/wren_pose.gd")
const FOV := 20.0

var _view: SubViewport
## Untyped: a script run with -s is compiled before the autoloads its classes need.
var _player: Variant
var _wren: Variant
var _camera: Camera3D
var _poses := {}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var side := int(args[2])
	_view = SubViewport.new()
	_view.size = Vector2i(maxi(side, 16) * 3 / 4, maxi(side, 16))
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_view.own_world_3d = true
	root.add_child(_view)
	Poses._light(_view)
	_draw_squares()
	_camera = Camera3D.new()
	_camera.fov = FOV
	_camera.near = 0.05
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_view.add_child(_camera)
	await process_frame
	_player = (load("res://src/gameplay/player/player.tscn") as PackedScene).instantiate()
	_player.read_device_input = false
	_view.add_child(_player)
	# An autoload may have paused the game at the menu.
	_player.process_mode = Node.PROCESS_MODE_ALWAYS
	_wren = _player.real_wren
	var skeleton: Skeleton3D = _wren.skeleton
	skeleton.skeleton_updated.connect(
		func() -> void:
			for i in skeleton.get_bone_count():
				_poses[skeleton.get_bone_name(i)] = skeleton.get_bone_global_pose(i)
	)
	var commands := {}
	for part in args[5].split(","):
		commands[int(part.get_slice("=", 0))] = part.get_slice("=", 1)
	var every := int(args[4].get_slice("/", 1))
	var first := int(args[4].get_slice("-", 0))
	var last := int(args[4].get_slice("-", 1).get_slice("/", 0))
	var out: Array = []
	await _ticks(150)
	for tick in last + 1:
		if commands.has(tick):
			_order(commands[tick])
		await _ticks(1)
		out.append(_row())
		if side > 0 and tick >= first and (tick - first) % every == 0:
			await _photograph("%s/%s_%04d" % [args[0], args[1], tick], args[3].split(","))
	var file := FileAccess.open("%s/%s.json" % [args[0], args[1]], FileAccess.WRITE)
	file.store_string(JSON.stringify(out))
	file.close()
	quit()


## Squares of half a metre on the ground: a foot that slides shows at once.
func _draw_squares() -> void:
	var shader := Shader.new()
	shader.code = """shader_type spatial;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float odd = mod(floor(at.x * 2.0) + floor(at.z * 2.0), 2.0);
	ALBEDO = mix(vec3(0.20), vec3(0.25), odd);
	ROUGHNESS = 0.95;
}"""
	var paint := ShaderMaterial.new()
	paint.shader = shader
	for ground: MeshInstance3D in _view.find_children("*", "MeshInstance3D", true, false):
		ground.material_override = paint


func _order(command: String) -> void:
	match command:
		"key":
			_player.weapon_drawn = not _player.weapon_drawn
		"light":
			_player.input.attack_light_pressed = true
		"heavy":
			_player.input.attack_heavy_pressed = true
		"low":
			_player.input.crouch_pressed = true
		"walk", "run":
			_player.input.walking = command == "walk"
			_player.input.move = Vector2(0.0, -1.0)
		"stop":
			_player.input.move = Vector2.ZERO
		"alert", "calm":
			_wren.stance.alert = command == "alert"


func _ticks(count: int) -> void:
	for i in count:
		await physics_frame
		await process_frame
		_player.input.attack_light_pressed = false
		_player.input.attack_heavy_pressed = false
		_player.input.crouch_pressed = false


## Time stands still while the pictures are taken.
func _photograph(id: String, views: PackedStringArray) -> void:
	_player.process_mode = Node.PROCESS_MODE_DISABLED
	_camera.make_current()
	var model: Transform3D = _wren.model.global_transform
	for view in views:
		var at := Vector3.UP * 0.92
		var wide := 2.1
		var turn := 0.0
		match view:
			"hand":
				at = (_poses["DEF-hand.R"] as Transform3D).origin
				wide = 0.5
				turn = -60.0
			"other", "other_front", "other_back", "other_in":
				at = (_poses["DEF-hand.L"] as Transform3D).origin
				wide = 0.5 if view == "other" else 0.34
				turn = {"other": 50.0, "other_front": 0.0, "other_back": 110.0}.get(view, -45.0)
			"palm", "thumb":
				at = (_poses["DEF-hand.R"] as Transform3D).origin
				wide = 0.5
				turn = 80.0 if view == "palm" else 10.0
			"feet":
				at = Vector3(-0.05, 0.25, 0.0)
				wide = 0.9
				turn = -40.0
			_:
				turn = float(view)
		var away := wide * 0.5 / tan(deg_to_rad(FOV * 0.5))
		var eye := at + Basis(Vector3.UP, deg_to_rad(turn)) * Vector3(0.0, wide * 0.25, away)
		_camera.look_at_from_position(model * eye, model * at)
		_view.render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		_view.get_texture().get_image().save_png("%s_%s.png" % [id, view])
	_player.process_mode = Node.PROCESS_MODE_ALWAYS


## Bones in the space of the world, so that a sliding foot shows.
func _row() -> Dictionary:
	var out := {}
	var skeleton: Skeleton3D = _wren.skeleton
	for bone: String in _poses:
		if not "capelli" in bone:
			out[bone] = _numbers(skeleton.global_transform * (_poses[bone] as Transform3D))
	var in_hand: bool = (_wren._hand_sword as Node3D).visible
	var sword: Node3D = _wren._hand_sword if in_hand else _wren._sheathed_sword
	out["sword"] = _numbers(sword.global_transform)
	out["sheath"] = _numbers((_wren._sheath as Node3D).global_transform)
	out["in_hand"] = in_hand
	out["clip"] = String(_wren.clip)
	out["move"] = String(_wren._sword_move)
	out["drawn"] = _player.weapon_drawn
	return out


func _numbers(t: Transform3D) -> Array:
	var q := t.basis.get_rotation_quaternion()
	return [t.origin.x, t.origin.y, t.origin.z, q.x, q.y, q.z, q.w]
