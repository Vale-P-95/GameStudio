## What is tried on the camera without going anywhere: a turn of the view, a foe that goes round, an
## aim. Shared by the lands and the dungeon.
extends RefCounted

const CameraMeter := preload("res://tools/godot/playtester/camera_meter.gd")
const CameraFoe := preload("res://tools/godot/playtester/camera_foe.gd")

const PARTS: Array[String] = ["turn", "fight", "aim"]
const TURN_TICKS := 200
const PITCHES: Array[float] = [-0.21, 0.2]
const FIGHT_TICKS := 420
const AIM_TICKS := 260

var _hero: Player
var _meter: CameraMeter
var _tree: SceneTree
var _place := ""


func _init(hero: Player, meter: CameraMeter) -> void:
	_hero = hero
	_meter = meter
	_tree = hero.get_tree()


## Plays one of PARTS where Wren stands.
func play(part: String, place: String) -> void:
	_place = place
	match part:
		"turn":
			await _turn()
		"fight":
			await _fight()
		"aim":
			await _aim()
	_hero.input.move = Vector2.ZERO


func _turn() -> void:
	_meter.begin("giro sul posto", _place)
	var rig := _hero.camera_rig
	var start := rig.yaw
	for pitch in PITCHES:
		for i in TURN_TICKS:
			rig.yaw = start + TAU * smoothstep(0.0, 1.0, float(i) / TURN_TICKS)
			rig.pitch = move_toward(rig.pitch, pitch, 0.03)
			await _tree.physics_frame


## A foe goes round her, near and far, while she sidesteps with the view locked on it.
func _fight() -> void:
	var foe := CameraFoe.new()
	_hero.get_parent().add_child(foe)
	foe.global_position = _hero.global_position + Vector3(0.0, 0.0, -4.0)
	foe.reset_physics_interpolation()
	var home := _hero.global_position
	_hero.lock_on.set_target(foe)
	_meter.begin("combattimento", _place)
	for i in FIGHT_TICKS:
		foe.global_position = CameraFoe.spot_at(home, i / 60.0)
		foe.global_position.y = _floor_at(foe.global_position, home.y)
		_hero.input.move = Vector2(0.8 if i % 120 < 60 else -0.8, 0.0)
		_meter.foe = foe.get_lock_on_point() if _hero.lock_on.is_locked() else Vector3.INF
		await _tree.physics_frame
	_hero.input.move = Vector2.ZERO
	_hero.lock_on.set_target(null)
	_meter.begin("", "")
	foe.queue_free()


func _aim() -> void:
	var rig := _hero.camera_rig
	var start := rig.yaw
	rig.pitch = -0.1
	_hero.input.sling_pressed = true
	_hero.input.sling_held = true
	await _wait(30)
	_meter.begin("mira", _place)
	_meter.aiming = true
	for i in AIM_TICKS:
		rig.yaw = start + TAU * smoothstep(0.0, 1.0, float(i) / AIM_TICKS)
		rig.pitch = -0.1 + 0.25 * sin(i / 60.0 * 2.0)
		await _tree.physics_frame
	_meter.begin("", "")
	_hero.input.block_held = true
	_hero.input.sling_held = false
	await _wait(3)
	_hero.input.block_held = false
	_hero._set_state(Player.State.MOVE)


func _floor_at(at: Vector3, near: float) -> float:
	var ray := PhysicsRayQueryParameters3D.create(
		Vector3(at.x, near + 2.0, at.z), Vector3(at.x, near - 4.0, at.z), 1
	)
	var hit := _hero.get_world_3d().direct_space_state.intersect_ray(ray)
	return near if hit.is_empty() else (hit["position"] as Vector3).y


func _wait(ticks: int) -> void:
	for i in ticks:
		await _tree.physics_frame
