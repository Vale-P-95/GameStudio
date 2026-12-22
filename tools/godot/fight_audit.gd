## Measures every creature attack against Wren on flat ground: does it land
## from the distance the AI starts it at, when, and whether a dodge or a parry
## pressed just before the blow answers it. Prints one line per case.
##
## godot --headless --fixed-fps 60 res://tools/godot/fight_audit.tscn
extends Node

const CREATURES := ["hodag", "kappa", "tarantasio", "humbaba"]
const SCENE := "res://src/gameplay/creatures/%s/%s.tscn"
const PLAYER := "res://src/gameplay/player/player.tscn"
## Seconds before the blow at which the dodge or the guard is pressed.
const LEAD := 0.1

var _player: Player
var _creature: Creature


func _ready() -> void:
	_floor()
	_player = (load(PLAYER) as PackedScene).instantiate()
	add_child(_player)
	_player.read_device_input = false
	(_player.get_node("CombatFeedback") as CombatFeedback).enable_hitstop = false
	var only := OS.get_cmdline_user_args()
	for id: String in only if not only.is_empty() else PackedStringArray(CREATURES):
		for attack: AttackData in (load("res://src/resources/creatures/%s.tres" % id)).attacks:
			for share: float in [0.9, 0.55]:
				await _case(id, attack, share)
	get_tree().quit()


func _case(id: String, attack: AttackData, share: float) -> void:
	# Never inside a long body: the Tarantasio's head is 8 m from its centre.
	var distance := maxf(attack.reach * share, 8.6 if id == "tarantasio" else 0.0)
	var plain: Array = await _run(id, attack, distance, &"")
	var line := "%-11s %-18s d=%5.1f " % [id, attack.id, distance]
	if plain[0] < 0.0:
		print(line, "NO HIT")
		return
	var at: float = plain[0]
	var dodged: Array = await _run(id, attack, distance, &"dodge", at - LEAD)
	var answer := "dodge %s" % ("ok" if dodged[0] < 0.0 else "HIT@%.2f" % dodged[0])
	if attack.parryable:
		var parried: Array = await _run(id, attack, distance, &"parry", at - LEAD)
		answer += "  parry %s" % ("ok" if parried[1] else "no")
	print(line, "hit@%.2f windup %.2f  %s" % [at, attack.windup, answer])


## [seconds of the first damage or -1, parried]
func _run(id: String, attack: AttackData, distance: float, act: StringName, when := 0.0) -> Array:
	Engine.time_scale = 1.0
	# Out of the way while the creature lands, and no fog left from the last case.
	_player.global_position = Vector3(60, 0.05, 60)
	_player.velocity = Vector3.ZERO
	FeverCloud.clear_all(get_tree())
	await _frames(3)
	_creature = (load(SCENE % [id, id]) as PackedScene).instantiate()
	add_child(_creature)
	_creature.global_position = Vector3(0, 0.05, 0)
	_creature.bt_player.active = false
	# The kappa would start its own wrestle (and its brain) when Wren is near.
	_creature.set("wrestling", true)
	_player.lock_on.set_target(null)
	_player.global_position = Vector3(0, 0.05, distance)
	_player.health.reset()
	_creature.visual.rotation.y = PI
	_player.camera_rig.yaw = 0.0
	await _frames(30)
	_player.global_position = _creature.global_position + Vector3(0, 0.05, distance)
	_player.stamina.configure(_player.stats)
	_player.lock_on.set_target(_creature)
	_creature.bt_player.blackboard.set_var(&"target", _player)
	await _frames(20)
	var parried := [false]
	var before := _player.health.current
	_creature.start_attack(attack)
	var result := -1.0
	for frame in 420:
		var t := frame / 60.0
		if act == &"dodge" and frame == roundi(when * 60.0):
			_player.input.move = Vector2(1, 0)
			_player.input.dodge_pressed = true
		if act == &"parry" and frame == roundi(when * 60.0):
			_player.input.block_held = true
		await get_tree().physics_frame
		_player.input.dodge_pressed = false
		if _player.is_perfect_window_open() or _player._counter_left > 0.0:
			parried[0] = true
		if _player.health.current < before:
			if OS.has_environment("AUDIT_DEBUG"):
				print("  hit: state ", _player.state, " invulnerable ", _player.is_invulnerable())
			result = t
			break
		if not _creature.is_attacking() and frame > 30:
			break
	if OS.has_environment("AUDIT_DEBUG"):
		var box := _creature.hitbox_shape
		var origin := _creature.global_position
		var size := (box.shape as BoxShape3D).size
		print(
			"  wren ", _player.global_position - origin, " box ", size, box.global_position - origin
		)
	_player.input.move = Vector2.ZERO
	_player.input.block_held = false
	await _frames(40)
	_creature.queue_free()
	await _frames(5)
	return [result, parried[0]]


func _frames(count: int) -> void:
	for i in count:
		await get_tree().physics_frame


func _floor() -> void:
	var body := StaticBody3D.new()
	body.collision_layer = 1
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	shape.position.y = -0.5
	body.add_child(shape)
	add_child(body)
