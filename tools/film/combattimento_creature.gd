## Films a real fight in the Stillmere at normal speed: the creature runs its own
## behaviour tree, Wren is played through `PlayerInput` and the camera is the game's.
## godot --path . --write-movie OUT.avi --fixed-fps 60 --resolution 1920x1080
##   res://tools/film/combattimento_creature.tscn -- creatura=hodag [secondi=32]
## It writes no save. Headless and without --write-movie it only prints the log.
extends Node

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"
## Creature and Wren start here (x, z). To fit a whole fight in half a minute the film sets
## four things by hand: a used attack rests for `REST` seconds so that all of them are seen,
## the second phase starts at `phase`, the posture cracks at `cracked` and it yields at the end.
## `flank` is where Wren strikes a long body, in metres to its side and ahead of its centre.
const SCENES := {
	"hodag":
	{
		"at": Vector2(-428, -178),
		"wren": Vector2(-416, -170),
		"near": 2.7,
		"flank": Vector2.ZERO,
		"phase": 9.0,
		"cracked": 19.0,
	},
	"tarantasio":
	{
		"at": Vector2(150, 40),
		"wren": Vector2(165, 36),
		"near": 1.2,
		"flank": Vector2(2.6, 5.5),
		"phase": 7.0,
		"cracked": 19.0,
	},
}
const WARMUP := 240
## Seconds Wren runs away from the worn-out creature.
const RETREAT := 6.0
## Seconds left when it gives in.
const YIELD_LEFT := 4.0
## The game picks the strongest attack in reach every time.
const REST := 8.0
## This long before the posture cracks Wren breaks away, so that there is ground to chase over.
const STEP_BACK := 3.0
const DODGE_LEAD := 0.16
const GUARD_LEAD := 0.35

var _world: Node3D
var _wren: Player
var _foe: Creature
var _scene: Dictionary
var _time := 0.0
var _swing := 0.0
var _side := 1.0
var _answered := false
var _phase_set := false
var _last_clip := ""


func _ready() -> void:
	var id := "hodag"
	var seconds := 32.0
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair[0] == "creatura":
			id = pair[1]
		elif pair[0] == "secondi":
			seconds = float(pair[1])
	seed(7)
	await get_tree().process_frame
	_scene = SCENES[id]
	_world = (load(WORLD) as PackedScene).instantiate()
	get_tree().root.add_child(_world)
	get_tree().current_scene = _world
	await _frames(3)
	_wren = _world.player
	_wren.read_device_input = false
	for other: Node in get_tree().get_nodes_in_group("creature_spawn"):
		if String(other.get_meta("creature_id")) == id:
			_foe = other as Creature
		else:
			other.process_mode = Node.PROCESS_MODE_DISABLED
	_foe.bt_player.set_active(false)
	_foe.attack_started.connect(_on_attack)
	_foe.resolve.damaged.connect(_on_foe_hit)
	_place(_foe, _scene["at"], _scene["wren"])
	_place(_wren, _scene["wren"], _scene["at"])
	_foe.home = _foe.global_position
	await _frames(WARMUP)
	for menu in get_tree().root.find_children("*", "CanvasLayer", true, false):
		menu.hide()
	get_tree().paused = false
	_place(_wren, _scene["wren"], _scene["at"])
	_wren.lock_on.set_target(_foe)
	_foe.bt_player.set_active(true)
	print("FILM INIZIO fotogramma %d" % Engine.get_process_frames())
	var delta := 1.0 / Engine.physics_ticks_per_second
	while _time < seconds:
		await get_tree().physics_frame
		get_tree().paused = false
		_time += delta
		_push_story(seconds)
		_play(delta)
		_log()
	print("FILM FINE fotogramma %d" % Engine.get_process_frames())
	get_tree().quit()


func _frames(count: int) -> void:
	for i in count:
		await get_tree().physics_frame
		get_tree().paused = false


func _place(node: Node3D, at: Vector2, toward: Vector2) -> void:
	var ground: float = maxf(_world.height_at(at.x, at.y), _world.layout.water_level() - 0.6)
	node.global_position = Vector3(at.x, ground + 0.1, at.y)
	# A creature turns its model and never its root.
	var turned: Node3D = _foe.visual if node == _foe else node
	turned.rotation.y = atan2(at.x - toward.x, at.y - toward.y)
	node.set("velocity", Vector3.ZERO)


func _on_attack(attack: AttackData) -> void:
	_answered = false
	_foe.cooldowns[attack.id] = attack.total_time() + REST
	print("FILM %.2f attacco %s" % [_time, attack.id])


func _push_story(seconds: float) -> void:
	var resolve := _foe.resolve
	if not _phase_set and _time > float(_scene["phase"]) and not _foe.is_attacking():
		_phase_set = true
		var threshold := _foe.data.phase_thresholds[0]
		resolve.apply_tale_action(
			maxf(resolve.resolve - resolve.max_resolve * threshold, 0.0) + 1.0
		)
	if _time > seconds - YIELD_LEFT and not _foe.is_attacking():
		resolve.apply_tale_action(resolve.resolve)
	elif resolve.ratio() < 0.4:
		# It must last until the end of the film.
		resolve.resolve = resolve.max_resolve * 0.4


func _on_foe_hit(info: DamageInfo) -> void:
	print("FILM %.2f colpo di Wren %.1f" % [_time, info.amount])


## Closes in, answers each tell with a parry or a dodge, strikes in the recovery,
## then runs so that the worn-out chase is seen.
func _play(delta: float) -> void:
	var input := _wren.input
	input.move = Vector2.ZERO
	input.block_held = false
	input.sprint = false
	_swing -= delta
	if _foe.resolve.has_yielded() or _wren.health.current <= 0.0:
		return
	if not _wren.lock_on.is_locked() and _foe.is_targetable():
		_wren.lock_on.set_target(_foe)
	_wren.health.current = maxf(_wren.health.current, _wren.health.max_health * 0.5)
	var start: float = _scene["cracked"]
	if _time > start - STEP_BACK and _time <= start:
		_run_off(input)
		return
	if _time > start and _time < start + RETREAT:
		_retreat(input)
		return
	var flank: Vector2 = _scene["flank"]
	var right := _foe.facing().cross(Vector3.UP)
	var beside := signf(right.dot(_wren.global_position - _foe.global_position))
	var goal := _foe.global_position + right * beside * flank.x + _foe.facing() * flank.y
	var ahead := _foe.facing().dot(_wren.global_position - _foe.global_position)
	var aside := absf(right.dot(_wren.global_position - _foe.global_position))
	if flank != Vector2.ZERO and ahead > flank.y + 1.0 and aside < flank.x:
		# Around the head first: the neck is solid.
		goal = _wren.global_position + right * beside * 3.0
	var gap := goal - _wren.global_position
	gap.y = 0.0
	if _foe.is_attacking() and _foe.strike_in >= 0.0:
		_answer(input)
	elif gap.length() > float(_scene["near"]):
		input.move = _on_screen(gap.normalized())
	elif flank == Vector2.ZERO and gap.length() < float(_scene["near"]) * 0.5:
		input.move = _on_screen(gap.normalized().cross(Vector3.UP) * _side - gap.normalized())
	elif _swing <= 0.0:
		input.attack_light_pressed = true
		_swing = 0.55
	else:
		input.move = _on_screen(gap.normalized().cross(Vector3.UP) * _side) * 0.5


func _answer(input: PlayerInput) -> void:
	if _foe.current_attack.parryable:
		input.block_pressed = not _answered and _foe.strike_in < GUARD_LEAD
		input.block_held = _foe.strike_in < GUARD_LEAD
		_answered = _answered or input.block_pressed
	elif not _answered and _foe.strike_in < DODGE_LEAD:
		_side = -_side
		input.move = Vector2(_side, 0.0)
		input.dodge_pressed = true
		_answered = true


func _retreat(input: PlayerInput) -> void:
	# Only its shortest attack stays ready, or it would strike from afar and never give chase.
	var shortest: AttackData = _foe.data.attacks[0]
	for attack in _foe.data.attacks:
		if attack.min_phase <= _foe.phase and attack.reach < shortest.reach:
			shortest = attack
	for attack in _foe.data.attacks:
		var rest := 0.0 if attack == shortest else RETREAT
		_foe.cooldowns[attack.id] = rest
	_foe.resolve.poise = _foe.resolve.max_poise * 0.3
	_foe.resolve.damage_posture(0.01)
	_run_off(input)


func _run_off(input: PlayerInput) -> void:
	var away := _wren.global_position - _foe.global_position
	var center: Vector2 = _scene["at"]
	var spoke := _wren.global_position - Vector3(center.x, 0.0, center.y)
	away.y = 0.0
	spoke.y = 0.0
	# A wide circle around the arena, so that she is never against its edge.
	var way := away.normalized()
	if spoke.length() > 11.0:
		way = (way + spoke.normalized().cross(Vector3.UP) * _side - spoke.normalized()).normalized()
	input.move = _on_screen(way)
	input.sprint = _foe.data.run_speed > 6.0


## The camera-relative stick that walks along `way`.
func _on_screen(way: Vector3) -> Vector2:
	var local := way.rotated(Vector3.UP, -_wren.camera_yaw)
	return Vector2(local.x, local.z)


func _log() -> void:
	var animator := _foe.get_node("CreatureAnimator") as CreatureAnimator
	var clip := String(animator._player.current_animation)
	if clip != _last_clip:
		_last_clip = clip
		var pace := Vector2(_foe.velocity.x, _foe.velocity.z).length()
		var gap := _foe.global_position.distance_to(_wren.global_position)
		print("FILM %.2f clip %s passo %.2f distanza %.1f" % [_time, clip, pace, gap])
