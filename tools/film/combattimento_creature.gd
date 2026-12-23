## Films a real fight in the Stillmere at normal speed: the creature runs its own
## behaviour tree, Wren is played through `PlayerInput`. The view is from the side, so that
## both bodies are seen; `vista=gioco` keeps the camera of the game.
## godot --path . --write-movie OUT.avi --fixed-fps 60 --resolution 1920x1080
##   res://tools/film/combattimento_creature.tscn --
##   creatura=hodag [secondi=36] [vista=gioco] [erba=si]
## It writes no save. Headless and without --write-movie it only prints the log.
extends Node

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"
## Creature and Wren start here (x, z). To fit a whole fight in half a minute the film sets
## three things by hand: the second phase starts at `phase`, the posture cracks at `cracked` and
## it yields at the end. The fever cloud stays out: it would hide the animations.
## The grass around Wren is hidden, or the feet would not be seen: `erba=si` keeps it.
## `view` is the distance of the side camera, in metres.
## `flank` is where Wren strikes a long body, in metres to its side and ahead of its centre.
const SCENES := {
	"hodag":
	{
		"at": Vector2(-425, -164),
		"wren": Vector2(-414, -158),
		"view": 4.5,
		"near": 2.7,
		"flank": Vector2.ZERO,
		"phase": 9.0,
		"cracked": 19.0,
	},
	"tarantasio":
	{
		"at": Vector2(150, 40),
		"wren": Vector2(165, 36),
		"view": 15.0,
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
## This long before the posture cracks Wren breaks away, so that there is ground to chase over.
const STEP_BACK := 3.0
const FOG := &"t_fever_breath"
## Angles tried around the fight for a view that nothing solid covers.
const VIEWS := 16
## How far the middle of the frame leans from Wren towards the creature.
const FOE_SHARE := 0.65
const VIEW_EASE := 2.5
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
var _camera: Camera3D
var _view_angle := 0.0
var _view_wanted := 0.0
var _focus := Vector3.ZERO


func _ready() -> void:
	var id := "hodag"
	var seconds := 36.0
	var from_the_side := true
	var grass := false
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair[0] == "creatura":
			id = pair[1]
		elif pair[0] == "secondi":
			seconds = float(pair[1])
		elif pair[0] == "vista":
			from_the_side = pair[1] != "gioco"
		elif pair[0] == "erba":
			grass = pair[1] == "si"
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
	_foe.cooldowns[FOG] = INF
	await _frames(WARMUP)
	for menu in get_tree().root.find_children("*", "CanvasLayer", true, false):
		menu.hide()
	get_tree().paused = false
	_place(_wren, _scene["wren"], _scene["at"])
	_wren.lock_on.set_target(_foe)
	_foe.bt_player.set_active(true)
	for node in _world.find_children("*", "Node3D", true, false):
		if node is LockMarker or (node is GrassRing and not grass):
			node.process_mode = Node.PROCESS_MODE_DISABLED
			node.hide()
	if from_the_side:
		_start_camera()
	print("FILM INIZIO fotogramma %d" % Engine.get_process_frames())
	var delta := 1.0 / Engine.physics_ticks_per_second
	while _time < seconds:
		await get_tree().physics_frame
		get_tree().paused = false
		_time += delta
		_push_story(seconds)
		_play(delta)
		if _camera != null:
			_film(delta)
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
	print("FILM %.2f attacco %s" % [_time, attack.id])


func _push_story(seconds: float) -> void:
	var resolve := _foe.resolve
	if not _phase_set and _time > float(_scene["phase"]) and not _foe.is_attacking():
		_phase_set = true
		var several := not _foe.data.phase_thresholds.is_empty()
		var threshold := _foe.data.phase_two_threshold
		if several:
			threshold = _foe.data.phase_thresholds[0]
		resolve.apply_tale_action(
			maxf(resolve.resolve - resolve.max_resolve * threshold, 0.0) + 1.0
		)
	if _time > seconds - YIELD_LEFT and not _foe.is_attacking():
		resolve.apply_tale_action(resolve.resolve)
	elif resolve.ratio() < 0.4:
		# It must last until the end of the film.
		resolve.resolve = resolve.max_resolve * 0.4


func _start_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 48.0
	_camera.far = 900.0
	add_child(_camera)
	var line := _wren.global_position - _foe.global_position
	_view_angle = atan2(line.x, line.z) + PI * 0.5
	_view_wanted = _view_angle
	_focus = _middle()
	_film(0.0)
	_camera.make_current()


func _middle() -> Vector3:
	return _wren.global_position.lerp(_foe.global_position, FOE_SHARE) + Vector3.UP * 1.1


## Keeps the fight across the frame: swings around it slowly, away from trunks and rocks.
func _film(delta: float) -> void:
	_focus = _focus.lerp(_middle(), 1.0 - exp(-VIEW_EASE * delta))
	var line := _wren.global_position - _foe.global_position
	line.y = 0.0
	var far := float(_scene["view"]) + line.length() * 0.6
	if Engine.get_physics_frames() % 15 == 0:
		var body := _foe.facing()
		var across := atan2(body.x, body.z)
		var wren_side := atan2(line.x, line.z)
		var best := -INF
		for i in VIEWS:
			var angle := TAU * i / VIEWS
			var score := absf(sin(angle - across)) * 2.0
			# On Wren's side of a long body, or it would hide her.
			score += cos(angle - wren_side) * 1.5
			score -= absf(angle_difference(angle, _view_angle)) * 0.4
			score -= 0.0 if _sees(angle, far) else 4.0
			if score > best:
				best = score
				_view_wanted = angle
	var turn := angle_difference(_view_angle, _view_wanted)
	_view_angle += turn * (1.0 - exp(-VIEW_EASE * 0.5 * delta))
	_camera.global_position = _view_from(_view_angle, far)
	_camera.look_at(_focus)


func _view_from(angle: float, far: float) -> Vector3:
	var at := _focus + Vector3(sin(angle), 0.0, cos(angle)) * far
	var ground: float = maxf(_world.height_at(at.x, at.z), _world.layout.water_level())
	at.y = maxf(_focus.y + far * 0.16, ground + 1.0)
	return at


func _sees(angle: float, far: float) -> bool:
	var space := _wren.get_world_3d().direct_space_state
	var from := _view_from(angle, far)
	for body: Node3D in [_wren, _foe]:
		var to := body.global_position + Vector3.UP * 1.2
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1)).is_empty():
			return false
	return true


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
