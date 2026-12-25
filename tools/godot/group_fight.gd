## A fight between Wren and several creatures, measured and filmed: how many attack together,
## what the others do meanwhile, whether the turns fall in a rhythm (I-137).
##
## godot --headless --fixed-fps 60 --path . res://tools/godot/group_fight.tscn -- seconds=60
## Options: cast=hodag,kappa,mapinguari  attackers=1 (99: nobody waits, as before)
##          seconds=60  seed=1  view=high|play  caption="text"
## Film: add --write-movie out.avi --fixed-fps 30 and drop --headless.
extends Node

const RANGE := "res://src/levels/test_range/test_range.tscn"
const SCENE := "res://src/gameplay/creatures/%s/%s.tscn"
const START := 7.5
## Wren answers a blow this long before it lands.
const ANSWER := 0.12
## Slower than this a creature stands, m/s.
const STILL := 0.3
const HIGH := Vector3(0, 7.2, 13.5)

var _cast := PackedStringArray(["hodag", "kappa", "mapinguari"])
var _attackers := 0
var _seconds := 60.0
var _seed := 1
var _high := true
var _player: Player
var _creatures: Array[Creature] = []
var _camera: Camera3D
var _starts: Array[float] = []
var _takers: Array[String] = []
var _time := 0.0
var _busy_ticks: Dictionary[int, int] = {}
var _waiting_ticks := 0
var _moving_ticks := 0
var _still_run: Dictionary[Creature, float] = {}
var _longest_still := 0.0
var _closest_pair := INF
var _hits := 0
var _calls := 0
var _hidden := 0
var _running := false


func _ready() -> void:
	var caption := ""
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=", true, 1)
		match pair[0]:
			"cast":
				_cast = pair[1].split(",")
			"attackers":
				_attackers = int(pair[1])
			"seconds":
				_seconds = float(pair[1])
			"seed":
				_seed = int(pair[1])
			"view":
				_high = pair[1] == "high"
			"caption":
				caption = pair[1]
	GameSession.onboarding.load_state({"first_parry": true, "first_defeat": true})
	var stage := (load(RANGE) as PackedScene).instantiate()
	add_child(stage)
	for path: String in [
		"Creatures",
		"Dummies",
		"TraversalCourse",
		"Landmarks",
		"HintDirector",
		"Geometry/Block",
		"Geometry/Ramp",
		"Geometry/Wall"
	]:
		stage.get_node(path).free()
	for layer: String in ["Hud", "BestiaryPanel"]:
		(stage.get_node(layer) as CanvasLayer).visible = false
	_player = stage.get_node("Player")
	_player.read_device_input = false
	(_player.get_node("CombatFeedback") as CombatFeedback).enable_hitstop = false
	_player.global_position = Vector3(0, 0.1, 0)
	_player.health.damaged.connect(func(_info: DamageInfo) -> void: _hits += 1)
	_place_the_cast()
	if _high:
		_camera = Camera3D.new()
		_camera.fov = 50.0
		add_child(_camera)
		_camera.position = HIGH
		_camera.look_at(Vector3(0, 0.6, 0))
	if caption != "":
		_write(caption)
	for i in 3:
		await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	if _high:
		_camera.make_current()
	_running = true


func _place_the_cast() -> void:
	for i in _cast.size():
		var creature: Creature = (load(SCENE % [_cast[i], _cast[i]]) as PackedScene).instantiate()
		var angle := TAU * i / _cast.size() + 0.4
		creature.position = Vector3(sin(angle), 0.02, cos(angle)) * START
		add_child(creature)
		creature.rng.seed = _seed * 100 + i
		creature.visual.rotation.y = MovementMath.yaw_of(-creature.position.normalized())
		if creature is Kappa:
			(creature as Kappa).start_wrestle(_player)
		creature.bt_player.blackboard.set_var(&"target", _player)
		creature.attack_started.connect(_on_attack.bind(creature))
		creature.roared.connect(func() -> void: _calls += 1)
		_creatures.append(creature)
		_still_run[creature] = 0.0
	if _attackers > 0:
		var rules: GroupRules = (load(GroupRules.PATH) as GroupRules).duplicate()
		if _attackers > _cast.size():
			rules.breath_min = 0.0
			rules.breath_max = 0.0
		_player.set_meta(AttackTurns.META, AttackTurns.new(_player, rules, _attackers))


func _on_attack(_attack: AttackData, creature: Creature) -> void:
	_starts.append(_time)
	_takers.append(String(creature.name))
	if not CombatView.sees(creature.get_lock_on_point(), creature):
		_hidden += 1


func _physics_process(delta: float) -> void:
	if not _running:
		return
	_time += delta
	_measure(delta)
	_play(delta)
	if _high:
		var middle := _player.global_position
		for creature in _creatures:
			middle += (creature.global_position - _player.global_position) * 0.12
		var goal := middle + HIGH
		_camera.position = _camera.position.lerp(goal, minf(delta * 1.5, 1.0))
	if _time >= _seconds:
		_running = false
		_report()
		get_tree().quit()


## Wren: closes on the nearest creature that is recovering, steps aside from every blow.
func _play(_delta: float) -> void:
	_player.health.reset()
	_player.stamina.configure(_player.stats)
	var input := _player.input
	input.move = Vector2.ZERO
	input.dodge_pressed = false
	input.attack_light_pressed = false
	var danger: Creature = null
	var nearest: Creature = null
	for creature in _creatures:
		creature.resolve.apply_offense(1.0)
		if creature.strike_in >= 0.0 and creature.strike_in < ANSWER:
			danger = creature
		if (
			nearest == null
			or (
				_player.global_position.distance_to(creature.global_position)
				< _player.global_position.distance_to(nearest.global_position)
			)
		):
			nearest = creature
	if _player.lock_on.target != nearest and not _high:
		_player.lock_on.set_target(nearest)
	if danger != null and _player.global_position.distance_to(danger.global_position) < 6.0:
		input.move = _stick((danger.global_position - _player.global_position).cross(Vector3.UP))
		input.dodge_pressed = true
	elif nearest != null and not nearest.is_attacking():
		var to := nearest.global_position - _player.global_position
		to.y = 0.0
		if to.length() < 2.6:
			input.move = _stick(to) * 0.3
			input.attack_light_pressed = fmod(_time, 1.6) < 0.05
		elif fmod(_time, 6.0) < 2.0:
			input.move = _stick(to) * 0.5
			input.walking = true


## World direction to stick, for the camera in use.
func _stick(way: Vector3) -> Vector2:
	way.y = 0.0
	var turned := way.normalized().rotated(Vector3.UP, -_player.camera_rig.yaw)
	return Vector2(turned.x, turned.z)


func _measure(delta: float) -> void:
	var busy := 0
	for creature in _creatures:
		busy += int(AttackTurns.threatens(creature))
	_busy_ticks[busy] = _busy_ticks.get(busy, 0) + 1
	for i in _creatures.size():
		var creature := _creatures[i]
		if not creature.is_attacking() and not creature.resolve.is_incapacitated():
			_waiting_ticks += 1
			var moving := Vector2(creature.velocity.x, creature.velocity.z).length() > STILL
			_moving_ticks += int(moving)
			_still_run[creature] = 0.0 if moving else _still_run[creature] + delta
			_longest_still = maxf(_longest_still, _still_run[creature])
		else:
			_still_run[creature] = 0.0
		for j in range(i + 1, _creatures.size()):
			_closest_pair = minf(_closest_pair, creature.distance_to(_creatures[j]))


func _report() -> void:
	var gaps: Array[float] = []
	for i in range(1, _starts.size()):
		gaps.append(_starts[i] - _starts[i - 1])
	var mean := 0.0
	for gap in gaps:
		mean += gap / gaps.size()
	var spread := 0.0
	for gap in gaps:
		spread += absf(gap - mean) / gaps.size()
	var share := {}
	for taker in _takers:
		share[taker] = share.get(taker, 0) + 1
	var order := ""
	for taker in _takers:
		order += str(share.keys().find(taker) + 1)
	print("GROUP order ", order)
	print("GROUP attacks %d in %.0f s, by %s" % [_starts.size(), _time, share])
	print("GROUP ticks with N attacking together: ", _busy_ticks)
	print("GROUP gap between attacks %.2f s, spread %.2f" % [mean, spread])
	print(
		(
			"GROUP waiting creatures move %d%% of the time, longest stand %.1f s, calls %d"
			% [100 * _moving_ticks / maxi(_waiting_ticks, 1), _longest_still, _calls]
		)
	)
	print("GROUP closest pair %.1f m, hits on Wren %d, hidden %d" % [_closest_pair, _hits, _hidden])


func _write(text: String) -> void:
	var layer := CanvasLayer.new()
	layer.layer = 50
	add_child(layer)
	var label := Label.new()
	label.text = text
	label.position = Vector2(28, 20)
	label.add_theme_font_size_override(&"font_size", 30)
	label.add_theme_color_override(&"font_outline_color", Color.BLACK)
	label.add_theme_constant_override(&"outline_size", 8)
	layer.add_child(label)
