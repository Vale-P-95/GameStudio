## Photographs the hand of Wren on the sword while the real player stands, walks and strikes,
## so that the grip is the one seen in the game: the lowered point, the blends, the sheath.
## wren_pose.gd shows single clips instead, without what the game does to the sword.
##
## godot --fixed-fps 60 --path . -s tools/godot/sword_grip.gd -- <out folder> <pixels> \
##     <scene:ticks,ticks...:view,view...> [more]
## scene = still, walk, run, light, heavy, draw, sheathe, low   ticks = 60ths of a second from its start
## view = back, palm, thumb, guard (close, fixed to the hand), side, front (the whole of her);
## other_back and so on look at the other hand, lower on the hilt
## Next to every picture goes a .json with bones and sword, read by tools/blender/wren/gioco/presa.py.
## With 0 pixels it writes only the .json.
extends SceneTree

const Poses := preload("res://tools/godot/wren_pose.gd")
const FOV := 20.0
## Directions of the camera from the hand, in the axes of the hand bone at rest turned to the sword:
## x = edge of the blade toward the knuckles, y = along the blade, z = flat.
const CLOSE := {
	"back": Vector3(0.35, 0.25, 1.0),
	"palm": Vector3(-0.35, 0.25, -1.0),
	"thumb": Vector3(-1.0, 0.45, 0.35),
	"guard": Vector3(1.0, 0.45, -0.1),
}
## Distance of the close camera (m), and all it sees of her: her side and the pouch would hide
## the fingers.
const AWAY := 0.85
const ARM: Array[String] = [
	"wren_mano_dx", "wren_corpo_braccio_dx", "wren_mano_sx", "wren_corpo_braccio_sx"
]
## How much lower on the hilt the other hand is (m), and the word that asks for it.
const LOWER := 0.135
const OTHER := "other_"
const WHOLE := {"side": 118.0, "front": 20.0}

var _view: SubViewport
## Untyped: a script run with -s is compiled before the autoloads its classes need.
var _player: Variant
var _wren: Variant
var _camera: Camera3D
## Bones as drawn, modifiers included.
var _poses := {}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var side := int(args[1])
	_view = SubViewport.new()
	_view.size = Vector2i(maxi(side, 16), maxi(side, 16))
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_view.own_world_3d = true
	root.add_child(_view)
	Poses._light(_view)
	_camera = Camera3D.new()
	_camera.fov = FOV
	_camera.near = 0.05
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_view.add_child(_camera)
	await process_frame
	for arg in args.slice(2):
		await _play(arg.split(":"), args[0], side)
	quit()


func _play(part: PackedStringArray, folder: String, side: int) -> void:
	_player = (load("res://src/gameplay/player/player.tscn") as PackedScene).instantiate()
	_player.read_device_input = false
	_view.add_child(_player)
	# An autoload may have paused the game at the menu.
	_player.process_mode = Node.PROCESS_MODE_ALWAYS
	_wren = _player.real_wren
	_player.input.walking = true
	# Outside of this moment the skeleton shows the pose of the clip, without the modifiers.
	var skeleton: Skeleton3D = _wren.skeleton
	skeleton.skeleton_updated.connect(
		func() -> void:
			for i in skeleton.get_bone_count():
				_poses[skeleton.get_bone_name(i)] = skeleton.get_bone_global_pose(i)
	)
	await _ticks(30)
	if part[0] != "draw":
		_player.weapon_drawn = true
		await _ticks(150)
	match part[0]:
		"walk":
			_player.input.move = Vector2(0.0, -1.0)
			await _ticks(90)
		"run":
			_player.input.walking = false
			_player.input.move = Vector2(0.0, -1.0)
			await _ticks(90)
		"light":
			_player.input.attack_light_pressed = true
		"heavy":
			_player.input.attack_heavy_pressed = true
		"draw":
			_player.weapon_drawn = true
		"sheathe":
			_player.weapon_drawn = false
		"low":
			_player.input.crouch_pressed = true
	var now := 0
	for tick in part[1].split_floats(","):
		await _ticks(int(tick) - now)
		now = int(tick)
		var id := "%s/%s_%03d" % [folder, part[0], now]
		_write(id + ".json")
		if side > 0:
			await _photograph(id, part[2].split(","))
	_player.queue_free()
	await process_frame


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
	var sword: Node3D = _wren._hand_sword
	var model: Transform3D = _wren.model.global_transform
	for view in views:
		var close := view.trim_prefix(OTHER)
		_show_only_arm(close in CLOSE)
		if close in CLOSE:
			# Fixed to the hand, not to the sword: before and after share the framing.
			var hand: Transform3D = (
				_wren.skeleton.global_transform * (_poses["DEF-hand.R"] as Transform3D)
			)
			var axes: Basis = (hand * _wren._grip.sword).basis.orthonormalized()
			var height := 0.01 - (LOWER if view.begins_with(OTHER) else 0.0)
			var at: Vector3 = hand * _wren._grip.sword * Vector3(0.0, height, 0.0)
			_camera.look_at_from_position(
				at + axes * (CLOSE[close] as Vector3).normalized() * AWAY, at, axes.y
			)
		else:
			var turn := Basis(Vector3.UP, deg_to_rad(WHOLE[view]))
			var eye := model * (turn * Vector3(0.0, 0.0, 5.9) + Vector3.UP * 0.95)
			_camera.look_at_from_position(eye, model * (Vector3.UP * 0.92))
		_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		for i in 2:
			await process_frame
		await RenderingServer.frame_post_draw
		_view.get_texture().get_image().save_png("%s_%s.png" % [id, view])
		_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_player.process_mode = Node.PROCESS_MODE_ALWAYS


func _show_only_arm(only: bool) -> void:
	var meshes: Array[Node] = _wren.model.find_children("*", "MeshInstance3D", true, false)
	for mesh: MeshInstance3D in meshes:
		var apart: bool = String(mesh.name) in ARM
		for thing: Node in [_wren._hand_sword, _wren._sheath]:
			apart = apart or thing.is_ancestor_of(mesh)
		mesh.layers = 1 if apart or not only else 2
	_camera.cull_mask = 1


func _write(path: String) -> void:
	var out := {}
	var skeleton: Skeleton3D = _wren.skeleton
	for bone: String in _poses:
		out[bone] = _row(_poses[bone])
	var inverse := skeleton.global_transform.affine_inverse()
	out["sword"] = _row(inverse * (_wren._hand_sword as Node3D).global_transform)
	out["sheathed"] = _row(inverse * (_wren._sheathed_sword as Node3D).global_transform)
	out["clip"] = String(_wren.clip)
	out["lowered"] = _wren._lowered
	out["in_hand"] = (_wren._hand_sword as Node3D).visible
	FileAccess.open(path, FileAccess.WRITE).store_string(JSON.stringify(out))


func _row(t: Transform3D) -> Array:
	var b := t.basis
	return [
		[b.x.x, b.y.x, b.z.x, t.origin.x],
		[b.x.y, b.y.y, b.z.y, t.origin.y],
		[b.x.z, b.y.z, b.z.z, t.origin.z],
		[0.0, 0.0, 0.0, 1.0],
	]
