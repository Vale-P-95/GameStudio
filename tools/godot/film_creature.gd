## Films one creature on a neutral stage through a fixed sequence of its states, to judge its
## animation
## before and after a change (design/art/guida-animazioni.md). The behaviour tree is off: the script
## drives the real Creature, so blends, attack timelines and hit reactions are those of the game.
##
## Usage (Forward+, see tools/godot/model_lab/godot_forward.sh):
##   godot_forward.sh --path . --write-movie out/film.avi --fixed-fps 30 \
##     -s res://tools/godot/film_creature.gd -- <creature.tscn> [timeline] [view] [distance]
## <timeline> is "second:action/..." (or "-" for the default). Actions: walk, run, stop, turn
## (walking), wheel (running),
## attack=<id>, hit, heavy, break, yield, roar, end.
## <view> is side, quarter (default), front, face (close on the head) or feet (low).
## camera.
## The name of each action is written on the frame. The first WARMUP frames are black: cut them.
extends SceneTree

const WARMUP := 30
const YAWS := {"side": 90.0, "quarter": 45.0, "front": 8.0, "face": 30.0, "feet": 75.0}

# Untyped on purpose: with -s this script compiles before the autoloads, so no game class names.
var _creature: CharacterBody3D
var _dummy: Node3D
var _camera: Camera3D
var _label: Label
var _events: Array[Array] = []
var _view := "quarter"
var _scale := 1.0
var _frame := 0
var _clock := 0.0
var _move := 0.0
var _turning := false
var _size := Vector3.ONE
var _focus := Vector3.ZERO
var _args: PackedStringArray


func _initialize() -> void:
	_args = OS.get_cmdline_user_args()
	_view = _args[2] if _args.size() > 2 else "quarter"
	_scale = float(_args[3]) if _args.size() > 3 else 1.0
	_stage()


func _stage() -> void:
	var ground := StaticBody3D.new()
	ground.collision_layer = 1
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(400, 1, 400)
	shape.shape = box
	shape.position.y = -0.5
	ground.add_child(shape)
	var floor_mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(400, 400)
	floor_mesh.mesh = plane
	var earth := ShaderMaterial.new()
	var shader := Shader.new()
	# A metre grid: sliding feet and weight are only seen against fixed marks.
	shader.code = """shader_type spatial;
varying vec3 world;
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 g = abs(fract(world.xz) - 0.5);
	float line = step(0.485, max(g.x, g.y));
	ALBEDO = mix(vec3(0.23, 0.27, 0.18), vec3(0.13, 0.15, 0.11), line);
	ROUGHNESS = 0.95;
}"""
	earth.shader = shader
	floor_mesh.material_override = earth
	ground.add_child(floor_mesh)
	root.add_child(ground)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.5
	sun.light_color = Color(1.0, 0.93, 0.82)
	sun.rotation = Vector3(deg_to_rad(-42.0), deg_to_rad(38.0), 0.0)
	sun.shadow_enabled = true
	root.add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.45
	fill.light_color = Color(0.72, 0.8, 1.0)
	fill.rotation = Vector3(deg_to_rad(-18.0), deg_to_rad(-120.0), 0.0)
	root.add_child(fill)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.55, 0.62, 0.66)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.66, 0.68, 0.72)
	env.ambient_light_energy = 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	root.add_child(world_env)
	_camera = Camera3D.new()
	_camera.fov = 40.0
	root.add_child(_camera)
	var layer := CanvasLayer.new()
	_label = Label.new()
	_label.position = Vector2(16, 10)
	_label.add_theme_font_size_override("font_size", 26)
	layer.add_child(_label)
	root.add_child(layer)


func _spawn() -> void:
	_creature = (load(_args[0]) as PackedScene).instantiate() as CharacterBody3D
	root.add_child(_creature)
	_dummy = Node3D.new()
	root.add_child(_dummy)
	_creature.bt_player.set_active(false)
	_creature.data = _creature.data.duplicate()
	_creature.resolve.stun_time = 2.0
	_size = _measure()
	var timeline := _args[1] if _args.size() > 1 and _args[1] != "-" else _default_timeline()
	for entry in timeline.split("/", false):
		var pair := entry.split(":")
		_events.append([float(pair[0]), pair[1]])


## Idle, walk, run, every attack, a light and a heavy blow, the broken posture and the yield.
func _default_timeline() -> String:
	var out := PackedStringArray(["0:stop", "4:walk", "8:run", "11:stop", "13:roar"])
	var t := 16.0
	for attack in _creature.data.attacks:
		out.append("%.2f:attack=%s" % [t, attack.id])
		t += attack.total_time() + 1.2
	for step in [["hit", 1.4], ["heavy", 1.6], ["break", 3.2], ["yield", 3.5], ["end", 0.0]]:
		out.append("%.2f:%s" % [t, step[0]])
		t += float(step[1])
	return "/".join(out)


func _measure() -> Vector3:
	var bounds := AABB()
	var first := true
	var model := _creature.get_node("Visual/Model") as Node3D
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		var box := model.global_transform.affine_inverse() * mesh.global_transform * mesh.get_aabb()
		bounds = box if first else bounds.merge(box)
		first = false
	return bounds.size * model.scale.abs()


func _physics_process(delta: float) -> bool:
	_frame += 1
	if _creature == null:
		_spawn()
		return false
	if _frame < WARMUP:
		_aim_camera()
		return false
	_clock += delta
	while not _events.is_empty() and _clock >= float(_events[0][0]):
		var action := String(_events.pop_front()[1])
		if action == "end":
			return true
		_apply(action)
	var forward: Vector3 = _creature.facing()
	var ahead := _creature.global_position + forward * 30.0
	if _turning:
		ahead = _creature.global_position + forward.rotated(Vector3.UP, 0.6) * 30.0
	if _move > 0.0 and not _creature.is_attacking() and not _creature.resolve.is_incapacitated():
		_creature.move_toward_point(ahead, _move, delta)
	elif not _creature.is_attacking():
		_creature.stop()
	if not _creature.is_attacking():
		var foe := _creature.global_position + forward * _size.z
		_dummy.global_position = foe
	_creature.bt_player.blackboard.set_var(&"target", _dummy)
	_aim_camera()
	return false


func _aim_camera() -> void:
	var reach := maxf(_size.y * 2.2, maxf(_size.x, _size.z) * 1.25) * _scale
	var target := _creature.global_position + Vector3.UP * _size.y * 0.45
	var yaw := deg_to_rad(float(YAWS[_view]))
	if _view == "face":
		var head := _head()
		target = head
		reach = maxf(_size.y * 1.1, 1.2) * _scale
	elif _view == "feet":
		target = _creature.global_position + Vector3.UP * _size.y * 0.14
		reach *= 0.45
	_focus = target if _frame < WARMUP else _focus.lerp(target, 0.12)
	var forward: Vector3 = _creature.facing()
	var dir := forward.rotated(Vector3.UP, yaw)
	var up := 0.05 if _view in ["face", "feet"] else 0.22
	_camera.global_position = _focus + (dir + Vector3.UP * up).normalized() * reach
	_camera.look_at(_focus)
	_camera.make_current()


## World place of the head bone, or the top front of the body without one.
func _head() -> Vector3:
	for node in _creature.find_children("*", "Skeleton3D", true, false):
		var skeleton := node as Skeleton3D
		var bone := skeleton.find_bone("head")
		if bone >= 0:
			return skeleton.global_transform * skeleton.get_bone_global_pose(bone).origin
	var forward: Vector3 = _creature.facing()
	return _creature.global_position + Vector3.UP * _size.y * 0.8 + forward * _size.z * 0.4


func _apply(action: String) -> void:
	_label.text = action
	_turning = action in ["turn", "wheel"]
	match action.get_slice("=", 0):
		"walk", "turn":
			_move = _creature.data.walk_speed
		"run", "wheel":
			_move = _creature.data.run_speed
		"stop":
			_move = 0.0
		"attack":
			_move = 0.0
			for attack in _creature.data.attacks:
				if attack.id == StringName(action.get_slice("=", 1)):
					_creature.start_attack(attack)
		"hit", "heavy":
			var info: RefCounted = load("res://src/gameplay/combat/damage_info.gd").new()
			info.amount = 6.0
			info.heavy = action == "heavy"
			info.direction = -_creature.facing()
			_creature.resolve.apply_damage(info)
		"break":
			_creature.resolve.damage_posture(10000.0)
		"yield":
			_creature.resolve.apply_tale_action(10000.0)
			_creature.resolve.yielded.emit()
		"roar":
			_move = 0.0
			_creature.roar_started.emit(
				_creature.roar_duration if _creature.roar_duration > 0.0 else 1.6
			)
