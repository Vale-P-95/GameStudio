## Motion lab for Wren: drives the real player with scripted input over flat
## ground, a ramp and steps, and measures what reads as stiff or rubbery
## (foot slide in stance, pose jumps between ticks). With --write-movie it is
## also the before/after film.
##
##   godot --headless --fixed-fps 60 --path . res://tools/anim/wren_motion_lab.tscn -- --out=m.json
extends Node3D

const PLAYER := preload("res://src/gameplay/player/player.tscn")
## [name, seconds, move (x right, y forward is -1), flags]
const SCRIPT_STEPS := [
	["fermo", 1.5, Vector2.ZERO, ""],
	["passo", 2.0, Vector2(0, -1), "walk"],
	["corsetta", 2.0, Vector2(0, -1), ""],
	["scatto", 2.0, Vector2(0, -1), "sprint"],
	["inversione", 1.2, Vector2(0, 1), "sprint"],
	["arresto", 1.5, Vector2.ZERO, ""],
	["salto_fermo", 1.6, Vector2.ZERO, "jump"],
	["corsetta2", 0.8, Vector2(0, -1), ""],
	["salto_corsa", 1.6, Vector2(0, -1), "jump"],
	["scatto2", 0.8, Vector2(0, 1), "sprint"],
	["salto_scatto", 1.6, Vector2(0, 1), "sprint jump"],
	["curva", 2.4, Vector2.ZERO, "circle"],
	["capriola", 1.4, Vector2(0, -1), "dodge"],
	["fermo2", 1.0, Vector2.ZERO, ""],
	["rampa_e_gradini", 7.0, Vector2(1, 0), "walk terrain"],
	["fermo_in_pendenza", 1.5, Vector2.ZERO, ""],
]
const BONES: Array[String] = [
	"DEF-spine",
	"DEF-spine.003",
	"DEF-head",
	"DEF-upper_arm.L",
	"DEF-forearm.L",
	"DEF-hand.L",
	"DEF-upper_arm.R",
	"DEF-forearm.R",
	"DEF-hand.R",
	"DEF-thigh.L",
	"DEF-shin.L",
	"DEF-foot.L",
	"DEF-thigh.R",
	"DEF-shin.R",
	"DEF-foot.R",
]


## Reads the final pose: the last modifier of the skeleton.
class Probe:
	extends SkeletonModifier3D
	var feet: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
	var hips := Vector3.ZERO
	var pose := {}

	func _process_modification_with_delta(_delta: float) -> void:
		var sk := get_skeleton()
		for i in 2:
			var bone := sk.find_bone("DEF-foot." + ["L", "R"][i])
			feet[i] = sk.global_transform * sk.get_bone_global_pose(bone).origin
		for name: String in BONES:
			var bone := sk.find_bone(name)
			if bone >= 0:
				pose[name] = sk.get_bone_pose_rotation(bone)


var _player: Player
var _probe: Probe
var _camera: Camera3D
var _label: Label
var _step := -1
var _left := 0.0
var _elapsed := 0.0
var _tick := 0
var _out := ""
var _only := ""
var _records: Array = []
var _last := {}


func _ready() -> void:
	process_physics_priority = -10
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):
			_out = arg.trim_prefix("--out=")
	_build_world()
	_player = PLAYER.instantiate() as Player
	add_child(_player)
	_player.read_device_input = false
	_camera = Camera3D.new()
	_camera.fov = 40.0
	add_child(_camera)
	var layer := CanvasLayer.new()
	add_child(layer)
	_label = Label.new()
	_label.position = Vector2(16, 12)
	_label.add_theme_font_size_override("font_size", 26)
	layer.add_child(_label)
	var skeleton := _player.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS
	_probe = Probe.new()
	skeleton.add_child.call_deferred(_probe)


func _build_world() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, 35, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.55, 0.62, 0.7)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.7, 0.72, 0.75)
	env.environment.ambient_light_energy = 0.7
	add_child(env)
	_box(Vector3(0, -0.5, 0), Vector3(200, 1, 200), Color(0.36, 0.45, 0.3))
	for i in range(-40, 41):
		_stripe(Vector3(i * 1.0, 0.002, 0), Vector3(0.03, 0.004, 80))
		_stripe(Vector3(0, 0.002, i * 1.0), Vector3(80, 0.004, 0.03))
	# The terrain lane starts at x = 30: a ramp up, a flat top and steps down.
	var ramp := _box(Vector3(33.0, 0.35, 30), Vector3(4.2, 0.2, 3), Color(0.5, 0.42, 0.3))
	ramp.rotation.z = deg_to_rad(13.0)
	_box(Vector3(36.0, 0.41, 30), Vector3(2.0, 0.82, 3), Color(0.5, 0.42, 0.3))
	for i in 4:
		var h := 0.82 - 0.18 * (i + 1)
		_box(Vector3(37.2 + 0.4 * i, h * 0.5, 30), Vector3(0.4, h, 3), Color(0.55, 0.5, 0.4))


func _box(at: Vector3, size: Vector3, color: Color) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = at
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	(shape.shape as BoxShape3D).size = size
	body.add_child(shape)
	var mesh := _mesh(size, color)
	body.add_child(mesh)
	add_child(body)
	return body


func _mesh(size: Vector3, color: Color) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	mesh.mesh = BoxMesh.new()
	(mesh.mesh as BoxMesh).size = size
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	mesh.material_override = material
	return mesh


func _stripe(at: Vector3, size: Vector3) -> void:
	var mesh := _mesh(size, Color(0.3, 0.38, 0.26))
	mesh.position = at
	add_child(mesh)


func _physics_process(delta: float) -> void:
	_record(delta)
	_left -= delta
	_elapsed += delta
	var input := _player.input
	if _left <= 0.0:
		_step += 1
		if _step >= SCRIPT_STEPS.size():
			_finish()
			return
		_left = SCRIPT_STEPS[_step][1]
		_elapsed = 0.0
		var flags: String = SCRIPT_STEPS[_step][3]
		if "terrain" in flags:
			_player.global_position = Vector3(29.0, 0.05, 30)
			_player.velocity = Vector3.ZERO
			_player.reset_physics_interpolation()
		if "jump" in flags:
			input.jump_pressed = false
	var step: Array = SCRIPT_STEPS[_step]
	var flags: String = step[3]
	input.move = step[2]
	input.walking = "walk" in flags
	input.sprint = "sprint" in flags
	if "circle" in flags:
		input.move = Vector2.from_angle(_elapsed * 2.6)
	# Press the button a moment into the step, once.
	if "jump" in flags and _elapsed >= 0.3 and _elapsed - delta < 0.3:
		input.jump_pressed = true
	if "dodge" in flags and _elapsed >= 0.3 and _elapsed - delta < 0.3:
		input.dodge_pressed = true


func _process(_delta: float) -> void:
	if _player == null or _step >= SCRIPT_STEPS.size() or _step < 0:
		return
	var at := _player.get_global_transform_interpolated().origin
	var target := at + Vector3(0, 0.95, 0)
	# Always from the same side, three quarters, close enough to read the hands.
	var terrain := "terrain" in String(SCRIPT_STEPS[_step][3]) or _step > 14
	var offset := Vector3(1.2, 0.6, 5.0) if terrain else Vector3(4.6, 0.6, 1.8)
	_camera.global_position = target + offset
	_camera.look_at(target)
	_camera.make_current()
	_label.text = String(SCRIPT_STEPS[_step][0]).replace("_", " ")


func _record(delta: float) -> void:
	_tick += 1
	if _step < 0 or _probe.pose.is_empty():
		return
	var feet := _probe.feet
	var record := {
		"t": _tick * delta,
		"step": SCRIPT_STEPS[_step][0],
		"state": int(_player.state),
		"floor": _player.is_on_floor(),
		"vel": [_player.velocity.x, _player.velocity.y, _player.velocity.z],
		"body_y": _player.global_position.y,
		"feet": [[feet[0].x, feet[0].y, feet[0].z], [feet[1].x, feet[1].y, feet[1].z]],
	}
	if not _last.is_empty():
		var worst := 0.0
		var worst_bone := ""
		for name: String in _probe.pose:
			var angle := rad_to_deg((_last[name] as Quaternion).angle_to(_probe.pose[name]))
			if angle > worst:
				worst = angle
				worst_bone = name
		record["jump_deg"] = worst
		record["jump_bone"] = worst_bone
	_last = _probe.pose.duplicate()
	_records.append(record)


func _finish() -> void:
	if _out != "":
		var file := FileAccess.open(_out, FileAccess.WRITE)
		file.store_string(JSON.stringify(_records))
		file.close()
	get_tree().quit()
