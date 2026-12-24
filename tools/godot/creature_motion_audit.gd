## Measures how a creature moves in the game and not only in its clips: feet that slide on
## the ground, bodies that start or stop in one frame, poses that jump between two moves.
##
## The creature runs its own brain on flat ground against Wren, who walks away, circles,
## stands and strikes at fixed times, so two runs can be compared.
##
## godot --headless --fixed-fps 60 --path . res://tools/godot/creature_motion_audit.tscn --
##   creatura=hodag [secondi=30] [piedi=no] [pendenza=12]
## To look at it: --write-movie OUT.avi (not headless) and `vista=lato`, a camera at the
## creature's side over a chequered floor of half-metre tiles.
## `piedi=no` leaves the feet to the clips, to see what CreatureFooting adds.
extends Node

const SCENE := "res://src/gameplay/creatures/%s/%s.tscn"
const PLAYER := "res://src/gameplay/player/player.tscn"
## A foot is on the ground below this height over its rest, as a share of the leg.
const CONTACT := 0.025
## Seconds between two blows of Wren. Prime to the length of the attacks.
const BLOW_EVERY := 1.7
## A pose jumps when a bone changes speed by more than this in a frame, in legs per frame.
const JUMP := 0.12
const SIDES: Array[String] = [".L", ".R"]
const LEGS: Array[String] = ["hind", "front", ""]

var _creature: Creature
var _player: Player
var _skeleton: Skeleton3D
var _animator: AnimationPlayer
var _feet: Array[int] = []
var _rest: Array[float] = []
var _leg := 1.0
## Nose to tail or feet to crown, for the camera.
var _span := 1.0
var _last_feet: Array[Vector3] = []
var _last_pose: Array[Vector3] = []
var _last_step: Array[Vector3] = []
var _last_velocity := Vector3.ZERO
var _time := -1.0
## State -> [frames, sliding frames, metres slid, jumps]
var _table: Dictionary[String, Array] = {}
var _worst_change := 0.0
var _hard_changes := 0
var _jumps: Array[String] = []
var _camera: Camera3D
var _tiles: MeshInstance3D


func _ready() -> void:
	var id := "hodag"
	var seconds := 30.0
	var footing := true
	var slope := 0.0
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair[0] == "creatura":
			id = pair[1]
		elif pair[0] == "secondi":
			seconds = float(pair[1])
		elif pair[0] == "piedi":
			footing = pair[1] != "no"
		elif pair[0] == "pendenza":
			slope = deg_to_rad(float(pair[1]))
		elif pair[0] == "vista":
			_set_stage()
	seed(7)
	GameSession.onboarding.load_state({"first_parry": true, "first_defeat": true})
	# The shudder runs on real time: in a run faster than real time it would never end.
	GameSession.accessibility.shake_strength = 0.0
	_floor(slope)
	_player = (load(PLAYER) as PackedScene).instantiate()
	add_child(_player)
	_player.read_device_input = false
	(_player.get_node("CombatFeedback") as CombatFeedback).enable_hitstop = false
	# Away from the origin before the creature is born there, or it would stand on her head.
	_player.global_position = Vector3(0, 0.05, 9)
	await _frames(3)
	_creature = (load(SCENE % [id, id]) as PackedScene).instantiate()
	add_child(_creature)
	_creature.global_position = Vector3(0, 0.05, 0)
	_creature.rng.seed = 7
	_creature.visual.rotation.y = PI - 0.6
	if _creature is Sasabonsam:
		await _bring_down(_creature as Sasabonsam)
	await _frames(20)
	_find_feet()
	for layer in _skeleton.find_children("*", "CreatureFooting", false, false):
		(layer as CreatureFooting).active = footing
	_skeleton.skeleton_updated.connect(_measure)
	await _frames(20)
	_time = 0.0
	var next_blow := 2.0
	var delta := 1.0 / Engine.physics_ticks_per_second
	while _time < seconds:
		_walk_wren()
		await get_tree().physics_frame
		_time += delta
		_look(delta)
		_player.health.current = _player.health.max_health
		_creature.resolve.resolve = _creature.resolve.max_resolve
		if _time > next_blow:
			next_blow += BLOW_EVERY
			_strike(roundi(next_blow / BLOW_EVERY) % 3 == 0)
	_report(id)
	get_tree().quit()


## He fights from the ground only after he has come down from his bough.
func _bring_down(him: Sasabonsam) -> void:
	him.global_position.y = Sasabonsam.PERCH_HEIGHT
	him.ground_time = 1000.0
	him.travel(Sasabonsam.DESCEND)
	while him.place != Sasabonsam.Place.GROUND:
		await get_tree().physics_frame


## Away, a circle, a stop: a third of every nine seconds each.
func _walk_wren() -> void:
	var part := fmod(_time, 9.0)
	var away := _player.global_position - _creature.global_position
	away.y = 0.0
	if away.length() < 0.1:
		away = Vector3.BACK
	var way := Vector3.ZERO
	if part < 3.0:
		way = away.normalized() * 5.0
	elif part < 6.0:
		way = away.normalized().cross(Vector3.UP) * 3.0
	if _player.global_position.length() > 60.0:
		way = -_player.global_position.normalized() * 5.0
	_player.global_position += way / Engine.physics_ticks_per_second


func _strike(heavy: bool) -> void:
	var info := DamageInfo.new()
	info.attacker = _player
	info.target = _creature
	info.amount = 6.0
	info.heavy = heavy
	info.hitstop = 0.05
	info.direction = _creature.global_position - _player.global_position
	info.direction.y = 0.0
	info.direction = info.direction.normalized()
	info.position = _creature.get_lock_on_point()
	_creature.resolve.apply_damage(info)


func _find_feet() -> void:
	_skeleton = _creature.visual.find_children("*", "Skeleton3D", true, false)[0]
	_animator = _creature.visual.find_children("*", "AnimationPlayer", true, false)[0]
	for leg in LEGS:
		for side in SIDES:
			var prefix := leg + "_" if leg != "" else ""
			var foot := _skeleton.find_bone(prefix + "foot" + side)
			var toe := _skeleton.find_bone(prefix + "toe" + side)
			if foot >= 0:
				_feet.append(toe if toe >= 0 else foot)
	for bone in _feet:
		_rest.append(_world(bone).y - _creature.global_position.y)
	# One of them may be in the air just now.
	_rest.fill(_rest.min())
	var hip := _skeleton.find_bone("hind_upper.L")
	if hip < 0:
		hip = _skeleton.find_bone("thigh.L")
	for bone in _skeleton.get_bone_count():
		var from := _world(bone) - _creature.global_position
		_span = maxf(_span, maxf(2.0 * Vector2(from.x, from.z).length(), from.y * 1.7))
	_leg = maxf(_world(hip).y - _creature.global_position.y, 0.1)


func _world(bone: int) -> Vector3:
	var frame := _skeleton.get_global_transform_interpolated()
	return frame * _skeleton.get_bone_global_pose(bone).origin


func _state() -> String:
	var clip := String(_animator.current_animation).get_file()
	if _creature.is_attacking():
		return "attacco"
	if clip in ["Idle", "TiredIdle"]:
		return "fermo"
	if clip.contains("Walk") or clip.contains("Run"):
		return "passo"
	return clip


func _measure() -> void:
	if _time < 0.0:
		return
	var state := _state()
	var row: Array = _table.get_or_add(state, [0, 0, 0.0, 0])
	row[0] += 1
	var fps := float(Engine.physics_ticks_per_second)
	var body := _creature.velocity
	body.y = 0.0
	var change := (body - _last_velocity).length() * fps
	_worst_change = maxf(_worst_change, change)
	_hard_changes += int(change > 60.0)
	_last_velocity = body
	var sliding := false
	var feet: Array[Vector3] = []
	for i in _feet.size():
		var at := _world(_feet[i])
		feet.append(at)
		if _last_feet.is_empty():
			continue
		var low := at.y - _creature.global_position.y < _rest[i] + CONTACT * _leg
		var before := _last_feet[i].y - _creature.global_position.y < _rest[i] + CONTACT * _leg
		var step := at - _last_feet[i]
		step.y = 0.0
		if low and before and step.length() * fps > 0.25:
			sliding = true
			row[2] += step.length()
	_last_feet = feet
	row[1] += int(sliding)
	_find_jumps(row, state)


func _find_jumps(row: Array, state: String) -> void:
	var pose: Array[Vector3] = []
	var steps: Array[Vector3] = []
	var worst := 0.0
	var bone_name := ""
	for bone in _skeleton.get_bone_count():
		pose.append(_skeleton.get_bone_global_pose(bone).origin)
		if _last_pose.is_empty():
			continue
		steps.append(pose[bone] - _last_pose[bone])
		if _last_step.is_empty():
			continue
		var change := (steps[bone] - _last_step[bone]).length() / _leg
		if change > worst:
			worst = change
			bone_name = _skeleton.get_bone_name(bone)
	_last_pose = pose
	_last_step = steps
	if worst > JUMP:
		row[3] += 1
		var clip := String(_animator.current_animation)
		_jumps.append("%.2f %s %s %s %.2f" % [_time, state, clip, bone_name, worst])


func _report(id: String) -> void:
	print("== %s  gamba %.2f m, %d piedi" % [id, _leg, _feet.size()])
	print("cambio di velocita' massimo %.0f m/s2, bruschi %d" % [_worst_change, _hard_changes])
	for state in _table:
		var row: Array = _table[state]
		var seconds: float = row[0] / 60.0
		print(
			(
				"%-9s %5.1f s  scivola %3.0f%% del tempo, %5.2f m/s, salti %d"
				% [state, seconds, 100.0 * row[1] / row[0], row[2] / seconds, row[3]]
			)
		)
	for line in _jumps.slice(0, 40):
		print("  salto ", line)


func _frames(count: int) -> void:
	for i in count:
		await get_tree().physics_frame


func _floor(slope: float) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = 1
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	body.add_child(shape)
	add_child(body)
	body.rotation.x = slope
	if _tiles != null:
		_tiles.rotation.x = slope


func _set_stage() -> void:
	var tiles := ShaderMaterial.new()
	tiles.shader = Shader.new()
	tiles.shader.code = """shader_type spatial;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 tile = floor(at.xz * 2.0);
	ALBEDO = vec3(mod(tile.x + tile.y, 2.0) < 0.5 ? 0.32 : 0.42);
	ROUGHNESS = 1.0;
}"""
	var plane := MeshInstance3D.new()
	plane.mesh = PlaneMesh.new()
	(plane.mesh as PlaneMesh).size = Vector2(300, 300)
	plane.material_override = tiles
	add_child(plane)
	_tiles = plane
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 40, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color(0.62, 0.68, 0.74)
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.8, 0.85, 0.9)
	world.environment.ambient_light_energy = 0.7
	add_child(world)
	_camera = Camera3D.new()
	_camera.fov = 40.0
	add_child(_camera)


## At the creature's right, turning after it slowly.
func _look(delta: float) -> void:
	if _camera == null:
		return
	_camera.make_current()
	var size := maxf(_span * 0.75, _leg * 2.6)
	var middle := _creature.global_position + Vector3.UP * size * 0.3
	var side := _creature.facing().cross(Vector3.UP).normalized()
	var wanted := middle + side * size * 1.3 + Vector3.UP * size * 0.25
	var ease_in := 1.0 if _time < 0.1 else 1.0 - exp(-3.0 * delta)
	var around := (_camera.global_position - middle).slerp(wanted - middle, ease_in)
	_camera.global_position = middle + around.normalized() * size * 1.35
	_camera.look_at(middle)
