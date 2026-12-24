## Every creature alone with Wren on flat empty ground: it stands and walks with its feet down,
## notices her, comes, strikes her with each attack, takes her blows, gives up, and goes home.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const Figure := preload("res://tools/godot/playtester/creature_figure.gd")
const Anatomy := preload("res://tools/godot/playtester/creature_anatomy.gd")

const PLAYER := "res://src/gameplay/player/player.tscn"
## Attacks of the sasabonsam that start from the bough.
const FROM_ABOVE: Array[StringName] = [&"s_grab", &"s_dive"]
## Its belly and feet are under the water where it lives.
const SWIMMERS: Array[String] = ["tarantasio"]
const LAYER_WORLD := 1
const TICKS := 60
## Wren waits this far away when she must not be seen (m).
const FAR := 400.0
const BODY_RADIUS := 0.4
## The lowest point of the body may be this far from the ground, as a share of its height and at
## least in metres. In a gait the lowest part of the moments counts: a run has flights.
const FOOT_SHARE := 0.05
const FOOT_LEAST := 0.08
const GAIT_TOUCHES := 0.33
## A creature nobody disturbs: metres and radians it may move by itself.
const STILL_METRES := 0.5
const STILL_TURN := 0.6
## The fight: seconds, blows it must at least try, turns on itself in front of a still Wren.
const FIGHT_SECONDS := 40.0
const FEWEST_ATTACKS := 3
## Of the blows at a still Wren, fewer than this share landing is a fight she wins by waiting.
const FEWEST_HITS := 0.25
const ENOUGH_ATTACKS := 6
## In a fight the blows may push her this far before she is put back (m): put back at every push,
## she would end up inside whoever fell on her.
const PUSHED := 12.0
const MOST_TURNS := 8.0
const HOME_SECONDS := 60.0
const HOME_RADIUS := 3.0
## Seconds for one attack with its dangers on the ground, for Wren's blows, and for a whole
## surrender (the breathers of the longest fight are two minutes).
const ATTACK_SECONDS := 9.0
const SWING_SECONDS := 20.0
const CALM_SECONDS := 420.0
const KNEEL_SECONDS := 25.0
## A blow takes this share of the Resolve before skin and defence, every so many ticks.
const CALM_BLOW := 0.2
const CALM_EVERY := 24

var _tree: SceneTree
var _book: FindingBook
var _parts: Anatomy
var _stage: Node3D
var _data: Dictionary[String, CreatureData] = {}
var _wren: Player
## Blows of the creature on trial that reached Wren since the last reset.
var _landed := 0


func _init(tree: SceneTree, book: FindingBook) -> void:
	_tree = tree
	_book = book
	_parts = Anatomy.new(book)


## Tries every creature: `scenes` and `data` by creature id, or `only` some ids. Returns the
## measures.
func run(
	scenes: Dictionary[String, String],
	data: Dictionary[String, CreatureData],
	only: PackedStringArray
) -> Dictionary:
	if _tree.get_first_node_in_group(&"player") != null:
		printerr("creature bench: close the land first")
		return {"skipped": true}
	_data = data
	var kept := [
		GameSession.bestiary.save_state(),
		GameSession.onboarding.save_state(),
		GameSession.accessibility.shake_strength
	]
	await _set_stage()
	for id in scenes:
		if only.is_empty() or only.has(id):
			await _try_creature(id, scenes[id])
	for id in data:
		if not scenes.has(id) and (only.is_empty() or only.has(id)):
			_parts.note(
				"creatura senza scena",
				FindingBook.Severity.SERIOUS,
				id,
				"ha i dati ma non si può mettere in una terra: manca la sua scena."
			)
	Events.hit_landed.disconnect(_on_hit_landed)
	_stage.free()
	GameSession.bestiary.load_state(kept[0])
	GameSession.onboarding.load_state(kept[1])
	GameSession.accessibility.shake_strength = kept[2]
	Engine.time_scale = GameSession.accessibility.game_speed
	return {"creatures": _parts.facts}


func _set_stage() -> void:
	_stage = Node3D.new()
	_stage.name = "CreatureBench"
	_tree.root.add_child(_stage)
	var ground := StaticBody3D.new()
	ground.collision_layer = LAYER_WORLD
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	ground.add_child(shape)
	_stage.add_child(ground)
	_wren = (load(PLAYER) as PackedScene).instantiate()
	_stage.add_child(_wren)
	_wren.read_device_input = false
	var feedback := _wren.get_node_or_null("CombatFeedback")
	if feedback != null:
		feedback.set("enable_hitstop", false)
	# The first fight of the game has slower tells and a flight of its own.
	GameSession.onboarding.load_state({"first_parry": true, "first_defeat": true})
	GameSession.accessibility.shake_strength = 0.0
	Events.hit_landed.connect(_on_hit_landed)
	await _ticks(5)


func _try_creature(id: String, scene: String) -> void:
	print("creature bench: ", id)
	_parts.facts[id] = {}
	if scene != "" and not _loads(id, scene):
		return
	var probe := await _bring(id, scene)
	if probe == null:
		return
	_parts.check_look(id, probe)
	if probe is Creature:
		var creature := probe as Creature
		_parts.check_data(id, creature.data)
		_parts.check_sounds(id, creature)
		_parts.check_clips(id, creature)
		await _check_stance(id, creature)
		_dismiss(creature)
		await _check_fight(id, scene)
		await _check_attacks(id, scene)
		await _check_calming(id, scene)
		return
	_parts.check_own_clips(id, probe)
	match id:
		"wild_man":
			await _try_wild_man(probe as WildMan)
		"leshy":
			await _try_leshy(probe as Leshy)
		"squonk":
			await _try_squonk(probe as Squonk)
	probe.free()


func _loads(id: String, scene: String) -> bool:
	for needed in ResourceLoader.get_dependencies(scene):
		# "uid::type::path", or just the path.
		var path := needed.get_slice("::", needed.get_slice_count("::") - 1)
		if path.begins_with("res://") and not ResourceLoader.exists(path):
			_parts.note(
				"creatura non si carica",
				FindingBook.Severity.CRITICAL,
				id,
				"manca il file %s." % path
			)
			return false
	if load(scene) is PackedScene and (load(scene) as PackedScene).can_instantiate():
		return true
	_parts.note(
		"creatura non si carica",
		FindingBook.Severity.CRITICAL,
		id,
		"la scena %s non si apre." % scene
	)
	return false


## A new creature at the origin that looks at +Z, with Wren far away.
func _bring(id: String, scene: String) -> Node3D:
	_wren.input = PlayerInput.new()
	_wren.lock_on.set_target(null)
	_put_wren(Vector3(0.0, 0.05, FAR))
	FeverCloud.clear_all(_tree)
	await _ticks(3)
	var body: Node3D = Squonk.new() if scene == "" else (load(scene) as PackedScene).instantiate()
	if body is Sasabonsam:
		body.position.y = Sasabonsam.PERCH_HEIGHT
		(body as Sasabonsam).ground = func(_x: float, _z: float) -> float: return 0.0
		(body as Sasabonsam).notice_distance = 0.0
	if body.has_node("Visual"):
		(body.get_node("Visual") as Node3D).rotation.y = PI
	_stage.add_child(body)
	if body is Creature:
		(body as Creature).rng.seed = 7
		if (body as Creature).data == null:
			_parts.note(
				"creatura non si carica",
				FindingBook.Severity.CRITICAL,
				id,
				"la scena non ha i dati."
			)
			body.free()
			return null
	await _ticks(20)
	return body


## Takes a creature away with what it left on the ground or holds in its hands.
func _dismiss(creature: Creature) -> void:
	for left in _stage.get_children():
		if left is HumbabaHazard or left is MapinguariClub or left is FeverCloud:
			left.free()
	creature.free()


func _check_stance(id: String, creature: Creature) -> void:
	var from := creature.global_position
	var yaw := creature.visual.rotation.y
	await _ticks(6 * TICKS)
	if not _is_sound(id, creature):
		return
	var moved := creature.global_position.distance_to(from)
	var turned := absf(angle_difference(yaw, creature.visual.rotation.y))
	_parts.facts[id]["idle_moved_m"] = snappedf(moved, 0.01)
	if moved > STILL_METRES or turned > STILL_TURN:
		_parts.note(
			"creatura, si muove da sola",
			FindingBook.Severity.MEDIUM,
			id,
			(
				"senza nessuno vicino si sposta di %.1f m e si gira di %d gradi in 6 secondi."
				% [moved, roundi(rad_to_deg(turned))]
			)
		)
	if creature is Sasabonsam:
		await _bring_down(creature as Sasabonsam)
	creature.bt_player.set_active(false)
	creature.stop()
	await _ticks(TICKS)
	var figure := Figure.new(creature.visual)
	var idle := await _stand_boxes(creature, figure, Vector3.ZERO, 0.0)
	_parts.check_fit(id, creature, idle["box"])
	_check_feet(id, "da ferma", idle, false)
	for pace: Array in [
		["al passo", creature.data.walk_speed], ["di corsa", creature.data.run_speed]
	]:
		var goal := creature.global_position + creature.facing() * 200.0
		var gait := await _stand_boxes(creature, figure, goal, pace[1])
		_parts.facts[id]["metres " + String(pace[0])] = snappedf(gait["metres"], 0.1)
		_check_feet(id, pace[0], gait, true)
		if (gait["metres"] as float) < 1.0:
			_parts.note(
				"creatura, non cammina",
				FindingBook.Severity.SERIOUS,
				id,
				"%s non si sposta: in 4 secondi fa %.1f m." % [pace[0], gait["metres"]]
			)


## The drawn body over some seconds, in the frame of the creature: its whole box standing still,
## and the lowest point of each moment.
func _stand_boxes(creature: Creature, figure: Figure, goal: Vector3, speed: float) -> Dictionary:
	var lows := PackedFloat32Array()
	var box := AABB()
	var from := creature.global_position
	for tick in 4 * TICKS:
		if speed > 0.0:
			creature.move_toward_point(goal, speed, 1.0 / TICKS)
		await _tree.physics_frame
		if tick < TICKS or tick % 4 != 0:
			continue
		var frame := Transform3D(creature.visual.global_basis, creature.global_position)
		var now: AABB = await figure.box(_tree, frame.orthonormalized())
		box = now if box.size == Vector3.ZERO else box.merge(now)
		lows.append(now.position.y)
	creature.stop()
	return {"box": box, "lows": lows, "metres": creature.global_position.distance_to(from)}


func _check_feet(id: String, pace: String, seen: Dictionary, moving: bool) -> void:
	var lows: PackedFloat32Array = seen["lows"]
	lows.sort()
	var tall: float = (seen["box"] as AABB).size.y
	var slack := maxf(FOOT_LEAST, tall * FOOT_SHARE)
	var touch := lows[int(lows.size() * GAIT_TOUCHES)] if moving else lows[lows.size() / 2]
	_parts.facts[id]["feet " + pace] = [snappedf(lows[0], 0.01), snappedf(touch, 0.01)]
	var kind := "creatura, piedi"
	var severity := FindingBook.Severity.MEDIUM
	if SWIMMERS.has(id):
		severity = FindingBook.Severity.MINOR
	var deep := lows[lows.size() / 2]
	if touch > slack:
		_parts.note(
			kind,
			severity,
			id,
			"%s resta sollevata da terra di %d cm." % [pace, roundi(touch * 100.0)]
		)
	elif deep < -slack:
		_parts.note(
			kind, severity, id, "%s entra nel terreno di %d cm." % [pace, roundi(-deep * 100.0)]
		)


## Wren stands in sight: it must notice her, come, and strike her; then, when she is gone, go home.
func _check_fight(id: String, scene: String) -> void:
	var creature := await _bring(id, scene) as Creature
	var spot := Vector3(
		0.0, 0.05, maxf(Figure.front(creature) + 1.0, creature.data.sight_range * 0.6)
	)
	if creature is Kappa:
		# It waits for a wrestler: only one who comes close is challenged.
		spot.z = (creature as Kappa).wrestle_range * 0.9
	elif creature is Sasabonsam:
		(creature as Sasabonsam).notice_distance = 22.0
		spot.z = 6.0
	var seen := {"noticed": -1.0, "attacks": 0, "nearest": INF, "turns": 0.0}
	creature.attack_started.connect(func(_a: AttackData) -> void: seen["attacks"] += 1)
	_landed = 0
	_put_wren(spot)
	var yaw := creature.visual.rotation.y
	for tick in int(FIGHT_SECONDS * TICKS):
		await _tree.physics_frame
		if not _is_sound(id, creature):
			_dismiss(creature)
			return
		_keep_wren(spot, PUSHED)
		if seen["noticed"] < 0.0 and creature.target() != null:
			seen["noticed"] = tick / float(TICKS)
		seen["nearest"] = minf(seen["nearest"], creature.distance_to(_wren))
		seen["turns"] += absf(angle_difference(yaw, creature.visual.rotation.y)) / TAU
		yaw = creature.visual.rotation.y
	seen["landed"] = _landed
	_parts.facts[id]["fight"] = seen
	_judge_fight(id, creature, seen)
	if not creature is Sasabonsam:
		await _check_way_home(id, creature)
	_dismiss(creature)


func _judge_fight(id: String, creature: Creature, seen: Dictionary) -> void:
	var kind := "creatura, non reagisce"
	if seen["noticed"] < 0.0:
		_parts.note(
			kind,
			FindingBook.Severity.SERIOUS,
			id,
			"Wren le sta davanti per %d secondi e non se ne accorge." % FIGHT_SECONDS
		)
	elif seen["attacks"] == 0:
		_parts.note(
			kind,
			FindingBook.Severity.SERIOUS,
			id,
			(
				"vede Wren ma in %d secondi non attacca mai: arriva al massimo a %.1f m."
				% [FIGHT_SECONDS, seen["nearest"]]
			)
		)
	elif seen["attacks"] < FEWEST_ATTACKS:
		_parts.note(
			kind,
			FindingBook.Severity.MEDIUM,
			id,
			(
				"in %d secondi attacca solo %d volte: resta ferma tra un colpo e l'altro."
				% [FIGHT_SECONDS, seen["attacks"]]
			)
		)
	elif (
		seen["landed"] == 0
		and creature.data.attacks.any(func(a: AttackData) -> bool: return a.damage > 0.0)
	):
		_parts.note(
			kind,
			FindingBook.Severity.SERIOUS,
			id,
			"%d attacchi contro Wren ferma e nessuno la tocca." % seen["attacks"]
		)
	elif seen["attacks"] >= ENOUGH_ATTACKS and seen["landed"] < seen["attacks"] * FEWEST_HITS:
		_parts.note(
			kind,
			FindingBook.Severity.MEDIUM,
			id,
			(
				"contro Wren ferma manca quasi sempre: %d colpi a segno su %d."
				% [seen["landed"], seen["attacks"]]
			)
		)
	if seen["turns"] > MOST_TURNS:
		_parts.note(
			"creatura, gira su se stessa",
			FindingBook.Severity.MEDIUM,
			id,
			(
				"davanti a Wren ferma fa %.0f giri su se stessa in %d secondi."
				% [seen["turns"], FIGHT_SECONDS]
			)
		)


func _check_way_home(id: String, creature: Creature) -> void:
	_put_wren(Vector3(0.0, 0.05, FAR))
	var away := INF
	for tick in int(HOME_SECONDS * TICKS):
		await _tree.physics_frame
		away = creature.global_position.distance_to(creature.home)
		if creature.target() == null and away < HOME_RADIUS:
			_parts.facts[id]["home_after_s"] = snappedf(tick / float(TICKS), 0.1)
			return
	_parts.note(
		"creatura, non torna a casa",
		FindingBook.Severity.MEDIUM,
		id,
		"un minuto dopo che Wren se n'è andata è ancora a %.0f m dal suo posto." % away
	)


## Every attack by itself, from where the brain starts it: it must reach a Wren who stands still.
func _check_attacks(id: String, scene: String) -> void:
	var data := _data.get(id) as CreatureData
	if data == null:
		return
	var results := {}
	var idle := PackedStringArray()
	for attack in data.attacks:
		var hit := false
		for share: float in [0.9, 0.55, 0.0]:
			hit = await _attack_lands(id, scene, attack, share)
			if hit:
				results[attack.id] = share
				break
		if not hit:
			results[attack.id] = -1
			idle.append(attack.id)
	_parts.facts[id]["attacks_land_at"] = results
	if not idle.is_empty():
		_parts.note(
			"creatura, colpo a vuoto",
			FindingBook.Severity.SERIOUS,
			id,
			(
				"attacchi che non toccano mai Wren, nemmeno ferma e a ogni distanza: %s."
				% ", ".join(idle)
			)
		)


## True when `attack`, begun at `share` of its reach, touches her or wraps her in fever.
func _attack_lands(id: String, scene: String, attack: AttackData, share: float) -> bool:
	var creature := await _bring(id, scene) as Creature
	creature.bt_player.set_active(false)
	if creature is Kappa:
		(creature as Kappa).wrestling = true
	var above := creature is Sasabonsam and FROM_ABOVE.has(attack.id)
	if creature is Sasabonsam and not above:
		await _bring_down(creature as Sasabonsam)
		creature.visual.rotation.y = PI
	var near := 0.5 if above else Figure.front(creature) + BODY_RADIUS + 0.3
	var spot := creature.global_position + Vector3(0.0, 0.0, maxf(attack.reach * share, near))
	spot.y = 0.05
	_put_wren(spot)
	await _ticks(5)
	creature.bt_player.blackboard.set_var(&"target", _wren)
	_landed = 0
	var struck := creature.start_attack(attack)
	for tick in int(ATTACK_SECONDS * TICKS):
		await _tree.physics_frame
		_keep_wren(spot)
		if _landed > 0 or _in_fever():
			break
	struck = struck and (_landed > 0 or _in_fever())
	_dismiss(creature)
	return struck


func _in_fever() -> bool:
	for cloud in _tree.get_nodes_in_group(FeverCloud.GROUP):
		if (
			not cloud.is_queued_for_deletion()
			and (cloud as FeverCloud).covers(_wren.global_position)
		):
			return true
	return false


## Wren's own blade reaches it, and blow after blow it gives up and stays down.
func _check_calming(id: String, scene: String) -> void:
	var creature := await _bring(id, scene) as Creature
	creature.bt_player.set_active(false)
	if creature is Kappa:
		(creature as Kappa).wrestling = true
	if creature is Sasabonsam:
		await _bring_down(creature as Sasabonsam)
	creature.bt_player.set_active(false)
	var after := await _swing_at(creature)
	_parts.facts[id]["blade_after_s"] = after
	if after < 0.0:
		_parts.note(
			"creatura, non si può colpire",
			FindingBook.Severity.CRITICAL,
			id,
			"Wren la attacca da vicino per %d secondi e nessun colpo la tocca." % SWING_SECONDS
		)
	creature.bt_player.set_active(true)
	creature.bt_player.blackboard.set_var(&"target", _wren)
	var box := _main_hurtbox(creature)
	var tick := 0
	while box != null and not creature.resolve.has_yielded() and tick < CALM_SECONDS * TICKS:
		await _tree.physics_frame
		tick += 1
		_keep_wren(_wren.global_position)
		if tick % CALM_EVERY == 0:
			_strike(creature, box)
		if not _is_sound(id, creature):
			_dismiss(creature)
			return
	_parts.facts[id]["yields_after_s"] = snappedf(tick / float(TICKS), 0.1)
	if not creature.resolve.has_yielded():
		_parts.note(
			"creatura, non si calma",
			FindingBook.Severity.CRITICAL,
			id,
			(
				"dopo %d secondi di colpi non si arrende: la tenacia resta al %d%%."
				% [CALM_SECONDS, roundi(creature.resolve.ratio() * 100.0)]
			)
		)
		_dismiss(creature)
		return
	var ready := -1.0
	for wait in int(KNEEL_SECONDS * TICKS):
		await _tree.physics_frame
		if creature.can_be_catalogued() and not creature.is_attacking():
			ready = wait / float(TICKS)
			break
	var from := creature.global_position
	await _ticks(5 * TICKS)
	if ready < 0.0:
		_parts.note(
			"creatura, non si calma",
			FindingBook.Severity.CRITICAL,
			id,
			"si arrende, ma Wren non può scriverla nel libro."
		)
	elif creature.is_attacking() or creature.global_position.distance_to(from) > 1.0:
		_parts.note(
			"creatura, non si calma",
			FindingBook.Severity.SERIOUS,
			id,
			"dopo la resa continua a muoversi o ad attaccare."
		)
	_dismiss(creature)


## Seconds until the blade first lowers its Resolve; negative if it never does.
func _swing_at(creature: Creature) -> float:
	var near := Figure.front(creature) + BODY_RADIUS + 0.3
	_put_wren(creature.global_position + creature.facing() * (near + 1.0))
	_wren.lock_on.set_target(creature)
	var whole := creature.resolve.resolve
	for tick in int(SWING_SECONDS * TICKS):
		var gap := creature.distance_to(_wren)
		_wren.camera_rig.yaw = atan2(
			_wren.global_position.x - creature.global_position.x,
			_wren.global_position.z - creature.global_position.z
		)
		_wren.input.move = Vector2(0.0, -1.0) if gap > near else Vector2.ZERO
		_wren.input.attack_light_pressed = tick % 45 == 0
		await _tree.physics_frame
		if creature.resolve.resolve < whole:
			_wren.input = PlayerInput.new()
			return snappedf(tick / float(TICKS), 0.1)
	_wren.input = PlayerInput.new()
	return -1.0


func _strike(creature: Creature, box: Hurtbox) -> void:
	var info := DamageInfo.new()
	info.attacker = _wren
	info.target = creature
	info.amount = creature.resolve.max_resolve * CALM_BLOW
	info.direction = _wren.global_position.direction_to(creature.global_position)
	box.receive_hit(info)


static func _main_hurtbox(creature: Creature) -> Hurtbox:
	for node in creature.find_children("*", "Hurtbox", true, false):
		if (node as Hurtbox).damageable == creature.resolve:
			return node as Hurtbox
	return null


## False, and one line in the book, when it fell, flew away or its place is no longer a number.
func _is_sound(id: String, creature: Creature) -> bool:
	var at := creature.global_position
	var high := Sasabonsam.PERCH_HEIGHT + 1.0 if creature is Sasabonsam else 4.0
	if at.is_finite() and at.y > -0.5 and at.y < high:
		return true
	_parts.note(
		"creatura, cade o vola via",
		FindingBook.Severity.CRITICAL,
		id,
		"su un prato piatto finisce a %.1f m di altezza." % at.y
	)
	return false


func _bring_down(him: Sasabonsam) -> void:
	him.ground_time = 100000.0
	him.travel(Sasabonsam.DESCEND)
	for tick in 12 * TICKS:
		await _tree.physics_frame
		if him.place == Sasabonsam.Place.GROUND and him.current_move() == &"":
			break
	him.bt_player.set_active(false)
	him.bt_player.blackboard.set_var(&"target", null)
	await _ticks(10)


func _try_wild_man(man: WildMan) -> void:
	man.ground = func(_x: float, _z: float) -> float: return 0.0
	man.stand_at(Vector2.ZERO, Vector2(0.0, 5.0))
	await _ticks(2 * TICKS)
	await _check_model_feet("wild_man", man)
	man.walk([Vector2(0.0, 6.0)])
	for tick in 20 * TICKS:
		await _tree.physics_frame
		if not man.is_walking() and tick > 30:
			break
	_expect(
		"wild_man",
		man.position.distance_to(Vector3(0, 0, 6)) < 1.0,
		"si incammina e non arriva dove deve."
	)
	_hit_quiet(man)
	await _ticks(20)
	_expect(
		"wild_man",
		man.is_frightening() or man.current_clip() == &"ClubDown",
		"colpito da Wren non reagisce."
	)
	await _ticks(12 * TICKS)
	_expect(
		"wild_man",
		man.current_clip() == &"Idle",
		'dopo lo spavento non torna a riposo: resta in "%s".' % man.current_clip()
	)


func _try_leshy(leshy: Leshy) -> void:
	leshy.ground = func(_x: float, _z: float) -> float: return 0.0
	leshy.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	await _ticks(4 * TICKS)
	_expect("leshy", leshy.here and leshy.visible, "esce dal tronco ma non si vede.")
	await _check_model_feet("leshy", leshy)
	leshy.walk([Vector2(0.0, 5.0)])
	for tick in 20 * TICKS:
		await _tree.physics_frame
		if not leshy.is_walking():
			break
	_expect(
		"leshy",
		leshy.position.distance_to(Vector3(0, 0, 5)) < 1.0,
		"si incammina e non arriva dove deve."
	)
	_hit_quiet(leshy)
	await _ticks(4 * TICKS)
	_expect("leshy", leshy.is_tree, "colpito da Wren non diventa un tronco.")


func _try_squonk(squonk: Squonk) -> void:
	await _ticks(3 * TICKS)
	_expect("squonk", squonk.body.visible, "al tramonto non compare.")
	await _check_model_feet("squonk", squonk)
	_wren.input = PlayerInput.new()
	_put_wren(squonk.body.global_position + Vector3(0.0, 0.05, 0.4))
	await _ticks(2 * TICKS)
	_expect(
		"squonk", squonk.state != Squonk.State.WEEPING, "Wren gli arriva addosso e non reagisce."
	)
	_put_wren(Vector3(0.0, 0.05, FAR))


func _hit_quiet(body: Node3D) -> void:
	var box := body.get_node_or_null("Hurtbox") as Hurtbox
	if box == null:
		return
	var info := DamageInfo.new()
	info.attacker = _wren
	info.target = body
	info.amount = 5.0
	info.direction = Vector3.FORWARD
	box.receive_hit(info)


func _check_model_feet(id: String, body: Node3D) -> void:
	var model := Anatomy.model_of(body)
	var figure := Figure.new(model)
	var lows := PackedFloat32Array()
	var box := AABB()
	for i in 30:
		await _ticks(3)
		box = await figure.box(_tree, Transform3D.IDENTITY)
		lows.append(box.position.y)
	_check_feet(id, "da fermo", {"box": box, "lows": lows}, false)


func _expect(id: String, true_now: bool, text: String) -> void:
	if not true_now:
		_parts.note(
			"creatura, non reagisce",
			FindingBook.Severity.SERIOUS,
			"%s: %s" % [id, text.left(20)],
			text
		)


func _put_wren(at: Vector3) -> void:
	_wren.global_position = at
	_wren.velocity = Vector3.ZERO


## She stands whole on her spot, or within `slack` metres of it, whatever hits her.
func _keep_wren(spot: Vector3, slack := BODY_RADIUS * 2.0) -> void:
	_wren.health.current = _wren.health.max_health
	if _wren.global_position.distance_to(spot) > slack:
		_put_wren(spot)


func _on_hit_landed(info: DamageInfo) -> void:
	if info.target == _wren and info.attacker is Creature:
		_landed += 1


func _ticks(count: int) -> void:
	for i in count:
		await _tree.physics_frame
