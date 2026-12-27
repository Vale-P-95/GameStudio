## Does everything usable of a land work? Wren is stood next to each machine, find, bench, person,
## rest and ladder, at a spot that a path of the land leads to; the game must offer it, the
## interact key must do what the data says, and the thing must not float. Each use is undone.
##
## `run()` for an open land with its player, before the scene triggers are removed if they too
## have to be tried; `try_machines()` builds every kind of machine on a slab up in the air and
## tries it there: today no land has one.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const ErrorEar := preload("res://tools/godot/playtester/error_ear.gd")
const UseWalk := preload("res://tools/godot/playtester/use_walk.gd")
const UseTargets := preload("res://tools/godot/playtester/use_targets.gd")
const UseHands := preload("res://tools/godot/playtester/use_hands.gd")
const UseActions := preload("res://tools/godot/playtester/use_actions.gd")
const Seat := preload("res://tools/godot/playtester/use_seat.gd")

const LANGUAGES: Array[String] = ["en", "it"]
## Paths that nobody walks, as in playtester.gd.
const NOT_WALKED: Array[String] = ["punt"]
const SETTLE := UseHands.SETTLE
const NOTICE := UseHands.NOTICE
## Spots tried for the way there, and for the prompt.
const WAYS_TRIED := 8
const STANDS_TRIED := 4
## Deeper than this the head of Wren is under water (m).
const OVER_HEAD := 1.6
## She is on her feet again after a use within this time (ticks).
const ANSWER := 300
## Farther than this from her place a use has moved her (m).
const PUSHED := 1.5
const NOON := 12.0
const SAME := UseHands.SAME
## The slab of `try_machines`: height over the ground, side, and where she comes from (m).
const SLAB_HEIGHT := 300.0
const SLAB_SIDE := 80.0
const SLAB_WAY := 16.0
const RIDE := Vector3(12.0, 0.0, 0.0)
## Said only without a graphics card: not a defect of the game.
const BLIND_NOISE: Array[String] = ["Multimesh that is a different size"]
## Words of the prompts that the stations write once, when the land is built.
const STATION_WORDS: Array[String] = [
	"UI.NPC.TALK",
	"UI.LESHY.STUMP",
	"UI.LESHY.COAT",
	"UI.LESHY.PAGE",
	"Sit at the table",
	"The little hammer",
	"Turn the cloak",
]
## The photo of a defect: this far back and up from the thing (m).
const PHOTO_BACK := 4.0
const PHOTO_UP := 1.6

## Prints a line for each thing tried.
var talks := false

var _world: StillmereWorld
var _book: FindingBook
var _hero: Player
var _walk: UseWalk
var _hands: UseHands
var _actions: UseActions
var _seat: Seat
var _ear := ErrorEar.new()
var _totals: Dictionary[String, Dictionary] = {}


func _init(world: StillmereWorld, book: FindingBook) -> void:
	_world = world
	_book = book
	_hero = world.player as Player
	_hands = UseHands.new(world)
	_actions = UseActions.new(world, _hands)


## Totals by kind: {"found", "tried", "worked", "closed" (the story does not offer it now),
## "unknown" (the way there was not decided)}.
func run() -> Dictionary:
	_begin()
	_seat = Seat.new(_world)
	_walk = UseWalk.new(_world)
	_walk.use_paths(NOT_WALKED)
	_actions.walk = _walk
	var before := _hands.remember()
	var clocks := _hands.set_hour(NOON)
	# The scenes would carry her away in the middle of a check: they are heard, not played.
	var listeners := _world.scene_triggered.get_connections()
	for link: Dictionary in listeners:
		_world.scene_triggered.disconnect(link["callable"])
	for target in UseTargets.collect(_world):
		await _check(target)
	await _check_ladders()
	await _check_triggers()
	_check_words(STATION_WORDS, "richieste delle scene", Vector3.ZERO)
	_tally(UseTargets.HOOK)["found"] = _world.get_tree().get_nodes_in_group("hook_anchor").size()
	_hands.restore(before)
	_world._fired_triggers.clear()
	for link: Dictionary in listeners:
		_world.scene_triggered.connect(link["callable"], link["flags"])
	for clock: DayNightCycle in clocks:
		clock.time_of_day = clocks[clock][0]
		clock.day_minutes = clocks[clock][1]
	_end()
	return _totals


## Every kind of machine on a slab over the land. Totals as in `run()`.
func try_machines() -> Dictionary:
	_begin()
	_seat = Seat.new(_world)
	var before := _hands.remember()
	var ground := _world.height_at(0.0, 0.0)
	var centre := Vector3(0.0, (0.0 if is_nan(ground) else ground) + SLAB_HEIGHT, 0.0)
	var slab := _slab(centre)
	for kind: String in Machine.data():
		var machine := Machine.create(kind, "prova_%s" % kind, MachineState.new(), Stores.new())
		machine.position = centre
		machine.destination = RIDE
		machine.night_probe = func() -> bool: return true
		_world.add_child(machine)
		await _hands.frames(SETTLE)
		_walk = UseWalk.new(_world)
		_actions.walk = _walk
		for i in 24:
			_walk.add_goal(centre + Vector3.FORWARD.rotated(Vector3.UP, TAU * i / 24.0) * SLAB_WAY)
		await _check(UseTargets.of_machine(machine))
		await _check_ladders(machine)
		machine.free()
		await _hands.frames(NOTICE)
	slab.free()
	_hands.restore(before)
	_end()
	return _totals


func _begin() -> void:
	_totals = {}
	for kind in UseTargets.ALL:
		_tally(kind)
	OS.add_logger(_ear)
	_hero.read_device_input = false
	_hero.input.move = Vector2.ZERO


func _end() -> void:
	OS.remove_logger(_ear)


func _check(target: UseTargets.Target) -> void:
	var tally := _tally(target.kind)
	tally["found"] += 1
	_ear.take()
	_check_words(target.words, target.title, target.middle)
	_check_seat(target)
	if target.kind == UseTargets.STATION and target.node.get_parent() is MarshLights:
		await _open_at_night(target)
	var stands := _stands(target, tally)
	if stands.is_empty():
		return
	if not target.open:
		tally["closed"] += 1
		return
	if _is_ride(target):
		stands = _on_deck(target, stands)
	var state := _hands.remember()
	var seen := await _find_offer(target, stands)
	if seen:
		await _check_language(target)
		tally["tried"] += 1
		var wrong := await _actions.use(target)
		if wrong == "":
			tally["worked"] += 1
		else:
			_report("non funziona", FindingBook.Severity.SERIOUS, target, wrong)
		await _check_after(target)
	_undo(target, state)
	await _hands.frames(NOTICE)
	_check_errors(target)
	if target.kind == UseTargets.STATION and target.node.get_parent() is MarshLights:
		_hands.set_hour(NOON)
		await _hands.frames(NOTICE)
	if talks:
		print("%s: %s, stood at %s" % [target.kind, target.title, _hands.stood])


## The spots near a thing that a path leads to; a line in the book when there is none.
func _stands(target: UseTargets.Target, tally: Dictionary) -> PackedVector3Array:
	var spots := _walk.around(target.middle, target.reach)
	if spots.is_empty():
		_report(
			"irraggiungibile",
			FindingBook.Severity.SERIOUS,
			target,
			"intorno non c'è un punto dove Wren possa stare in piedi e toccarlo"
		)
		return spots
	var good := PackedVector3Array()
	var unsure := PackedVector3Array()
	# Spread over the whole ring: the first ones are neighbours.
	var stride := maxi(spots.size() / WAYS_TRIED, 1)
	for i in range(0, spots.size(), stride):
		match _walk.way_to(spots[i]):
			UseWalk.Way.REACHED:
				good.append(spots[i])
			UseWalk.Way.UNKNOWN:
				unsure.append(spots[i])
				break
	if good.is_empty() and not unsure.is_empty():
		tally["unknown"] += 1
		return unsure
	if good.is_empty():
		_report(
			"irraggiungibile",
			FindingBook.Severity.SERIOUS,
			target,
			"nessun sentiero della terra porta fin lì: è isolato, troppo in alto o dentro un muro"
		)
	elif _is_under_water(good):
		_report(
			"irraggiungibile",
			FindingBook.Severity.MEDIUM,
			target,
			"si raggiunge solo con la testa sott'acqua"
		)
	return good


func _is_under_water(spots: PackedVector3Array) -> bool:
	if not _world.layout.has_water():
		return false
	var level := _world.layout.water_level()
	for spot in spots:
		if level - spot.y < OVER_HEAD:
			return false
	return true


## Stands Wren at the spots until the thing is offered, alone if possible. False if it never is.
func _find_offer(target: UseTargets.Target, stands: PackedVector3Array) -> bool:
	var shared := Vector3.INF
	var others := PackedStringArray()
	var stood := false
	for i in mini(stands.size(), STANDS_TRIED):
		if not await _hands.stand(stands[i], target.middle):
			continue
		stood = true
		var offers := _offers()
		var mine := offers.has(_offered_node(target))
		if mine and offers.size() == 1:
			return true
		if mine and shared == Vector3.INF:
			shared = stands[i]
		for other in offers:
			var other_name := _name_of(other)
			if other != _offered_node(target) and not others.has(other_name):
				others.append(other_name)
	if not stood:
		_report(
			"irraggiungibile",
			FindingBook.Severity.MEDIUM,
			target,
			"nei punti vicini Wren non riesce a stare ferma: scivola o cade"
		)
		return false
	if shared == Vector3.INF:
		var instead := "" if others.is_empty() else ", al suo posto c'è: %s" % ", ".join(others)
		_report(
			"richiesta assente",
			FindingBook.Severity.SERIOUS,
			target,
			"Wren è lì accanto ma il gioco non lo propone%s" % instead
		)
		return false
	_report(
		"richieste sovrapposte",
		FindingBook.Severity.MEDIUM,
		target,
		"da ogni punto provato si vedono insieme anche: %s" % ", ".join(others)
	)
	return await _hands.stand(shared, target.middle)


## The nodes whose prompt is on the screen now.
func _offers() -> Array[Node]:
	var out: Array[Node] = []
	var field := _world.field
	if field != null and field._prompt != "":
		out.append(_field_offer(field))
	for node in _world.find_children("*", "Area3D", true, false):
		var station := node as Station
		if station != null and station.prompt_shown():
			out.append(station)
	if _world.visits != null and _world.visits.offered() != &"":
		out.append(_world.visits)
	return out


## What the prompt of the HUD is about, in the order of FieldInteraction.
func _field_offer(field: FieldInteraction) -> Node:
	if field.props.target != null:
		return field.props.target
	var near: Array[Node] = []
	if field.weapon_finds != null:
		near.append(field.weapon_finds.in_reach(_hero))
		near.append(field.weapon_finds.stall if field.weapon_finds.at_stall(_hero) else null)
	if field.collectibles != null:
		near.append(field.collectibles.in_reach(_hero))
	if field.gathering != null:
		near.append(field.gathering.in_reach(_hero))
	for node in near:
		if node != null:
			return node
	for node in _world.get_tree().get_nodes_in_group(&"rest_point"):
		if (node as Area3D).overlaps_body(_hero):
			return node
	return field


func _offered_node(target: UseTargets.Target) -> Node:
	var machine := target.node as Machine
	if machine == null:
		return target.node
	return machine._station if machine._station != null else machine.get_node("Refuge")


func _name_of(node: Node) -> String:
	if node is Station:
		return "«%s»" % (node as Station).prompt_text()
	if node is InteriorVisits:
		return "una porta"
	return "«%s»" % (_world.field._prompt if _world.field != null else String(node.name))


## Every text has to be in the catalogue of both languages.
func _check_words(words: Array[String], title: String, at: Vector3) -> void:
	var now := TranslationServer.get_locale()
	for word in words:
		for language in LANGUAGES:
			TranslationServer.set_locale(language)
			var said := String(TranslationServer.translate(word))
			var is_key := _actions.is_raw(word)
			# A plain English text is its own translation in English.
			if said == word and (is_key or language != "en"):
				_book.add(
					"testo non tradotto",
					FindingBook.Severity.MEDIUM,
					at,
					word,
					"Il testo «%s» (%s) non ha la traduzione in «%s»." % [word, title, language],
					{},
					true
				)
	TranslationServer.set_locale(now)


## The prompt on the screen, in both languages and without a restart.
func _check_language(target: UseTargets.Target) -> void:
	var now := TranslationServer.get_locale()
	var node := _offered_node(target)
	var shown: Dictionary[String, String] = {}
	for language in LANGUAGES:
		TranslationServer.set_locale(language)
		await _hands.frames(NOTICE)
		var text := (
			(node as Station).prompt_text() if node is Station else String(_world.field._prompt)
		)
		shown[language] = text
		if text == "" or text.contains("{") or _actions.is_raw(text):
			_report(
				"testo non tradotto",
				FindingBook.Severity.MEDIUM,
				target,
				"in «%s» la richiesta sullo schermo è «%s»" % [language, text]
			)
		for word in target.words:
			var said := String(TranslationServer.translate(word))
			if said != word and text.contains(word):
				_book.add(
					"testo non tradotto",
					FindingBook.Severity.MEDIUM,
					target.middle,
					"nome nella richiesta: %s" % target.kind,
					(
						(
							"In «%s» la richiesta mostra «%s»: il nome «%s» resta in inglese, "
							+ "ma la traduzione esiste («%s»)."
						)
						% [language, text, word, said]
					),
					{},
					true
				)
	if node is Station and shown[LANGUAGES[0]] == shown[LANGUAGES[1]]:
		_book.add(
			"testo non tradotto",
			FindingBook.Severity.MINOR,
			target.middle,
			"cambio di lingua",
			(
				(
					"Dopo un cambio di lingua nel menu la richiesta resta «%s» finché la terra non "
					+ "viene riaperta (%s e le altre richieste sospese)."
				)
				% [shown[LANGUAGES[0]], target.title]
			),
			{},
			true
		)
	TranslationServer.set_locale(now)
	await _hands.frames(NOTICE)


func _is_ride(target: UseTargets.Target) -> bool:
	var machine := target.node as Machine
	return machine != null and machine._config["mode"] == "ride"


## The spots on a machine that carries her; when only the ground is left, a line in the book.
func _on_deck(target: UseTargets.Target, stands: PackedVector3Array) -> PackedVector3Array:
	var floor_at := (target.node as Machine).global_position.y + UseActions.DECK
	var aboard := PackedVector3Array()
	for spot in _walk.around(target.middle, target.reach):
		if spot.y > floor_at and _walk.way_to(spot) == UseWalk.Way.REACHED:
			aboard.append(spot)
	if aboard.is_empty():
		_report(
			"irraggiungibile",
			FindingBook.Severity.SERIOUS,
			target,
			"Wren non riesce a salire a bordo: il comando si usa solo da terra"
		)
		return stands
	return aboard


## Climbs every ladder up and down with the stick; of one machine only, if given.
func _check_ladders(under: Node = null) -> void:
	var tally := _tally(UseTargets.LADDER)
	for node in _world.get_tree().get_nodes_in_group(KitLadder.GROUP):
		var ladder := node as KitLadder
		if under != null and not under.is_ancestor_of(ladder):
			continue
		tally["found"] += 1
		var target := UseTargets.Target.new()
		target.kind = UseTargets.LADDER
		target.node = ladder
		target.title = "scala di «%s»" % _owner_name(ladder)
		target.middle = ladder.foot + Vector3.UP
		target.reach = 1.0
		var feet := _feet_of(ladder)
		if feet.is_empty():
			_report(
				"irraggiungibile",
				FindingBook.Severity.SERIOUS,
				target,
				"davanti al primo piolo non c'è posto per Wren"
			)
			continue
		var foot := Vector3.INF
		for spot in feet:
			var way := _walk.way_to(spot)
			if foot == Vector3.INF and way != UseWalk.Way.CUT_OFF:
				foot = spot
				tally["unknown"] += 1 if way == UseWalk.Way.UNKNOWN else 0
		if foot == Vector3.INF:
			_report(
				"irraggiungibile",
				FindingBook.Severity.MEDIUM,
				target,
				"nessun sentiero della terra porta ai piedi della scala"
			)
			continue
		tally["tried"] += 1
		var wrong := await _actions.climb(ladder, foot)
		if wrong == "":
			tally["worked"] += 1
		else:
			_report("non funziona", FindingBook.Severity.SERIOUS, target, wrong)
		_check_errors(target)


func _owner_name(ladder: KitLadder) -> String:
	var node := ladder.get_parent()
	while node != _world and (String(node.name).begins_with("@") or node.name == &"Body"):
		node = node.get_parent()
	return String(node.name)


## Where she may stand to take hold: the first rung may be under ground or over her knees.
func _feet_of(ladder: KitLadder) -> PackedVector3Array:
	var out := PackedVector3Array()
	for away: float in [0.5, 0.65, 0.4]:
		var at := ladder.foot + ladder.normal * away
		for height in _walk.floors(at.x, at.z, ladder.foot.y - 1.3, ladder.top.y - 1.0):
			var feet := Vector3(at.x, height, at.z)
			if _walk.has_room(feet):
				out.append(feet)
	return out


func _check_triggers() -> void:
	var tally := _tally(UseTargets.TRIGGER)
	var standing := not _world.get_tree().get_nodes_in_group("scene_trigger").is_empty()
	for target in UseTargets.triggers(_world):
		tally["found"] += 1
		var stands := _stands(target, tally)
		if stands.is_empty() or not standing:
			continue
		tally["tried"] += 1
		var stood := await _hands.stand(stands[0], target.middle)
		var asleep := target.words.filter(
			func(scene: String) -> bool: return not _world._fired_triggers.has(scene)
		)
		if asleep.is_empty():
			tally["worked"] += 1
		elif stood:
			_report(
				"non funziona",
				FindingBook.Severity.SERIOUS,
				target,
				"Wren entra nel punto ma la scena %s non parte" % ", ".join(asleep)
			)
		_check_errors(target)


func _check_seat(target: UseTargets.Target) -> void:
	var gap := 0.0
	if target.kind == UseTargets.STATION and target.look == null:
		for figure in _figures(target.node.get_parent()):
			var off := _seat.gap_of_feet(figure)
			gap = off if absf(off) > absf(gap) else gap
	elif target.kind == UseTargets.STALL:
		gap = _seat.gap_of_feet((target.node as WeaponStall).keeper)
	elif target.look != null and target.kind != UseTargets.REST:
		gap = _seat.gap_of(target.look)
	if gap > Seat.FLOATS:
		_report(
			"sospeso in aria",
			FindingBook.Severity.MEDIUM,
			target,
			"sta %.1f m sopra qualunque superficie" % gap
		)
	elif gap < -Seat.FLOATS:
		_report(
			"sepolto",
			FindingBook.Severity.MEDIUM,
			target,
			"sta sotto il terreno di %.1f m e non si vede" % -gap
		)


func _figures(host: Node) -> Array[Node3D]:
	var out: Array[Node3D] = []
	if host is NpcTalk:
		out.assign((host as NpcTalk).people.values())
	elif host is WildMan:
		out.append(host as Node3D)
	return out


## The game runs again, Wren is where she was, free, on her feet.
func _check_after(target: UseTargets.Target) -> void:
	await _hands.frames(NOTICE)
	if _world.get_tree().paused:
		_report(
			"gioco fermo",
			FindingBook.Severity.CRITICAL,
			target,
			"dopo l'uso il gioco resta in pausa"
		)
		_world.get_tree().paused = false
	for i in ANSWER:
		if _hero.state == Player.State.MOVE and _hero.is_on_floor():
			break
		await _hands.frames(1)
	var at := _hero.global_position
	# The wild man takes her near to him to talk, and the lights lead her round.
	var led := target.kind == UseTargets.STATION
	if _hero.state != Player.State.MOVE or not _hero.is_on_floor():
		_report(
			"Wren bloccata",
			FindingBook.Severity.CRITICAL,
			target,
			"dopo l'uso Wren resta nello stato %s" % Player.State.keys()[_hero.state]
		)
	elif at.distance_to(_hands.stood) > PUSHED and not led and not _is_ride(target):
		_report(
			"Wren spostata",
			FindingBook.Severity.MEDIUM,
			target,
			"dopo l'uso Wren si ritrova a %.1f m da dov'era" % at.distance_to(_hands.stood)
		)
	elif _walk.has_room(_hands.stood) and not _walk.has_room(at) and not led:
		_report(
			"Wren bloccata", FindingBook.Severity.SERIOUS, target, "dopo l'uso è dentro qualcosa"
		)


func _check_errors(target: UseTargets.Target) -> void:
	for line in _ear.take():
		var said: String = line["text"]
		var noise := func(words: String) -> bool: return said.contains(words)
		if line["warning"] or BLIND_NOISE.any(noise):
			continue
		# One line for each place of the code: the same slip answers every press of the key.
		_book.add(
			"errore usando un oggetto",
			FindingBook.Severity.MEDIUM,
			target.middle,
			line["from"],
			(
				"Premendo il tasto accanto a «%s» il gioco scrive un errore: %s, da %s."
				% [target.title, said.strip_edges(), line["from"]]
			),
			{},
			true
		)


func _undo(target: UseTargets.Target, state: Dictionary) -> void:
	_hands.restore(state)
	var node := target.node
	if node is GatherPoint:
		(node as GatherPoint).set_taken(false)
	elif node is CollectibleSpot or node is WeaponSpot:
		(node as Node3D).visible = true
		node.set_deferred("monitoring", true)
		(node.get("_motes") as Node3D).visible = true
	if node is WeaponSpot:
		var spot := node as WeaponSpot
		if spot._held != null:
			spot._held.visible = true
		if spot._lid != null:
			spot._lid.rotation.x = 0.0
	elif node is Machine:
		(node as Machine)._restore()


func _open_at_night(target: UseTargets.Target) -> void:
	_hands.set_hour(UseActions.NIGHT_HOUR)
	await _hands.frames(SETTLE)
	target.open = target.node.is_visible_in_tree()


func _slab(centre: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "PianoDiProva"
	body.collision_layer = StillmereWorld.LAYER_WORLD
	var box := BoxShape3D.new()
	box.size = Vector3(SLAB_SIDE, 1.0, SLAB_SIDE)
	var shape := CollisionShape3D.new()
	shape.shape = box
	body.add_child(shape)
	body.position = centre + Vector3.DOWN * 0.5
	_world.add_child(body)
	return body


func _tally(kind: String) -> Dictionary:
	return _totals.get_or_add(
		kind, {"found": 0, "tried": 0, "worked": 0, "closed": 0, "unknown": 0}
	)


func _report(
	kind: String, severity: FindingBook.Severity, target: UseTargets.Target, what: String
) -> void:
	var middle := target.middle
	var from := (
		_hands.stood if _hands.stood.distance_to(middle) < SLAB_WAY else middle + Vector3.BACK
	)
	var back := (from - middle) * Vector3(1.0, 0.0, 1.0)
	back = back.normalized() if back.length() > SAME else Vector3.BACK
	var eye := middle + back * PHOTO_BACK + Vector3.UP * PHOTO_UP
	(
		_book
		. add(
			kind,
			severity,
			middle,
			target.title,
			"«%s» (%s): %s." % [target.title, target.kind, what],
			{
				"photo_from": [snappedf(eye.x, 0.1), snappedf(eye.y, 0.1), snappedf(eye.z, 0.1)],
				"photo_at":
				[snappedf(middle.x, 0.1), snappedf(middle.y, 0.1), snappedf(middle.z, 0.1)],
			}
		)
	)
