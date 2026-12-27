## What Wren does with each usable thing, and what has to come of it: presses the interact key, or
## climbs, and says in Italian what went wrong, or "" when it did what the data says.
extends RefCounted

const UseWalk := preload("res://tools/godot/playtester/use_walk.gd")
const UseTargets := preload("res://tools/godot/playtester/use_targets.gd")
const UseHands := preload("res://tools/godot/playtester/use_hands.gd")

const SETTLE := UseHands.SETTLE
const NOTICE := UseHands.NOTICE
const SAME := UseHands.SAME
## A gesture takes no longer than this (ticks).
const ANSWER := 300
const NIGHT_HOUR := 23.0
## Slower than its own speed by this much, a machine is stuck.
const LATE := 1.5
## Farther than this from her place on the deck, a ride has not carried her (m).
const LEFT_BEHIND := 1.5
## From the place where a ride ends, where she may get off (m).
const GET_OFF := 4.0
## A platform rather than the ground, on what carries her (m).
const DECK := 0.8
const RAW_KEY := "[A-Z]{2,}[.][A-Z0-9_.]+"

## Set before the first use: the ways of the place where the things are.
var walk: UseWalk

var _world: StillmereWorld
var _hero: Player
var _hands: UseHands
var _raw := RegEx.create_from_string(RAW_KEY)


func _init(world: StillmereWorld, hands: UseHands) -> void:
	_world = world
	_hero = world.player as Player
	_hands = hands


## True when a text shows the code of a line in place of the line.
func is_raw(text: String) -> bool:
	return _raw.search(text) != null


## Presses the key and looks at what changed. What went wrong, or "".
func use(target: UseTargets.Target) -> String:
	match target.kind:
		UseTargets.MACHINE:
			return await _use_machine(target.node as Machine)
		UseTargets.GATHER, UseTargets.COLLECTIBLE, UseTargets.WEAPON:
			return await _use_find(target.node)
		UseTargets.STALL:
			return await _use_panel("WeaponShopPanel")
		UseTargets.REST:
			return await _use_panel("BenchPanel")
		UseTargets.STATION:
			return await _use_station(target.node as Station)
	return ""


func _use_find(node: Node) -> String:
	var had := _belongings()
	_hands.press(&"interact")
	for i in ANSWER:
		await _hands.frames(1)
		if not _world.field._busy:
			break
	if _world.field._busy:
		return "Wren resta ferma nel gesto e non finisce mai"
	var got := _belongings() != had
	if node is WeaponSpot:
		return await _weapon_error(node as WeaponSpot, got)
	if node is GatherPoint and not (got and (node as GatherPoint).taken):
		return "il gesto finisce ma non si raccoglie nulla"
	if node is CollectibleSpot:
		if not GameSession.collection.has((node as CollectibleSpot).id):
			return "il gesto finisce ma nel taccuino non entra nulla"
	return ""


func _weapon_error(spot: WeaponSpot, got: bool) -> String:
	if not GameSession.arsenal.opened.has(spot.id) or not got:
		return "il gesto finisce ma non si prende nulla"
	if spot.weapon_id != &"" and not GameSession.arsenal.has(spot.weapon_id):
		return "l'arma «%s» non arriva nella rastrelliera" % spot.weapon_id
	await _hands.frames(int(WeaponSpot.LID_TIME * 60.0) + NOTICE)
	if spot._lid != null and absf(spot._lid.rotation.x - WeaponSpot.LID_OPEN) > SAME:
		return "il coperchio della cassa non si apre"
	return ""


func _belongings() -> String:
	return str([GameSession.stores.save_state(), GameSession.arsenal.owned])


## A page that opens over the game and must close, giving the game back.
func _use_panel(panel_class: String) -> String:
	_hands.press(&"interact")
	await _hands.frames(NOTICE)
	var panel := _panel(panel_class)
	if panel == null:
		return "si preme il tasto ma la pagina non si apre"
	if _has_raw_text(panel):
		return "nella pagina si legge un codice al posto del testo"
	_hands.press(&"ui_cancel")
	await _hands.frames(NOTICE)
	if _panel(panel_class) != null:
		return "la pagina non si chiude con il tasto per tornare indietro"
	return ""


func _panel(panel_class: String) -> Node:
	for node in _world.field.get_children():
		var script := node.get_script() as Script
		if script != null and script.get_global_name() == panel_class:
			if not node.is_queued_for_deletion():
				return node
	return null


func _has_raw_text(root: Node) -> bool:
	for node in root.find_children("*", "Control", true, false):
		var text := ""
		if node is Label or node is Button:
			text = tr_text(node as Control)
		if _raw.search(text) != null:
			return true
	return false


## The text of a label or button as it is drawn: controls translate by themselves.
static func tr_text(control: Control) -> String:
	return control.atr(String(control.get("text")))


func _use_station(station: Station) -> String:
	var heard := [false]
	var hear := func(_player: Node3D) -> void: heard[0] = true
	station.used.connect(hear)
	_hands.press(&"interact")
	await _hands.frames(NOTICE * 4)
	station.used.disconnect(hear)
	if not heard[0]:
		return "si preme il tasto ma non succede nulla: risponde un'altra cosa vicina"
	var host := station.get_parent()
	var balloon := _balloon()
	if host is NpcTalk or host is WildMan or host is CommonTable or host is CobblerBench:
		if balloon == null:
			return "si preme il tasto ma il dialogo non si apre"
	if host is MarshLights:
		await _hands.frames(int(MarshLights.EFFECT_AT * 60.0) + NOTICE)
		if (host as MarshLights).state != MarshLights.State.REVEALED:
			return "Wren rivolta il mantello ma le luci restano"
	if balloon != null:
		var line := balloon.line_text()
		if line.strip_edges() == "" or _raw.search(line) != null:
			return "il dialogo si apre senza testo («%s»)" % line
		balloon.finished.emit()
		balloon.queue_free()
		await _hands.frames(NOTICE)
	return ""


func _balloon() -> DialogueBalloon:
	for node in _world.get_tree().root.find_children("*", "DialogueBalloon", true, false):
		if not node.is_queued_for_deletion():
			return node as DialogueBalloon
	return null


func _use_machine(machine: Machine) -> String:
	var mode: String = machine._config["mode"]
	if mode == "rest":
		return await _use_refuge(machine)
	if mode == "moon" and not machine.night_probe.is_valid():
		_hands.set_hour(NIGHT_HOUR)
	var at_rest := machine._values.duplicate()
	var place := machine.global_position
	var seat := machine.to_local(_hero.global_position)
	var had := _stock(machine)
	var wrong := await _work(machine)
	if wrong != "":
		return wrong
	match mode:
		"toggle", "moon", "ride":
			wrong = _pose_error(machine, 1)
			if wrong == "" and mode == "ride":
				wrong = _ride_error(machine, seat, place + machine.destination)
			if wrong == "" and mode == "moon" and not machine._light.visible:
				wrong = "lo specchio gira ma la luce non si accende"
			if wrong == "":
				wrong = await _work(machine)
			if wrong == "":
				wrong = _return_error(machine, at_rest, place)
		"once":
			wrong = _pose_error(machine, 1)
			if wrong == "" and machine._station.prompt_shown():
				wrong = "ha già fatto il suo lavoro ma la richiesta resta sullo schermo"
		"step":
			for i in int(machine._config["steps"]) - 1:
				if wrong == "":
					wrong = await _work(machine)
			if wrong == "" and _stock(machine) != had + int(machine._config["gives"]["count"]):
				wrong = "dopo tutte le pedalate non dà quello che deve"
		"harvest":
			if _stock(machine) != had + int(machine._config["gives"]["count"]):
				wrong = "si muove ma non dà quello che deve"
			else:
				wrong = _return_error(machine, at_rest, place)
	return wrong


## One press, until every part has stopped. What went wrong, or "".
func _work(machine: Machine) -> String:
	var heard := [false]
	var hear := func(_state: int) -> void: heard[0] = true
	machine.used.connect(hear)
	_hands.press(&"interact")
	await _hands.frames(2)
	machine.used.disconnect(hear)
	if not heard[0]:
		return "si preme il tasto ma la macchina non parte"
	if not machine.moving():
		return "si preme il tasto ma nessuna parte si muove"
	var seconds := float(machine._config["seconds"]) * 2.0
	if machine._config["mode"] == "ride":
		seconds += machine.destination.length() / float(machine._config["speed"])
	var still := 0
	# The wagon stops, and only then furls its sail: still for a moment is not over.
	for i in ceili(seconds * LATE * 60.0):
		await _hands.frames(1)
		still = 0 if machine.moving() else still + 1
		if still > NOTICE:
			break
	if machine.moving():
		return "dopo %.0f secondi le parti si muovono ancora" % (seconds * LATE)
	if not walk.has_room(_hero.global_position):
		return "una parte in movimento finisce dentro Wren"
	return ""


func _pose_error(machine: Machine, state: int) -> String:
	var goal: Dictionary = machine._config["states"][state]
	for part: String in goal:
		# The sail of the wagon is furled again on arrival.
		if machine._config["mode"] == "ride":
			continue
		if absf(machine.value_of(part) - float(goal[part])) > SAME:
			return (
				"la parte «%s» si ferma a %.2f invece di %.2f"
				% [part, machine.value_of(part), float(goal[part])]
			)
	return ""


func _return_error(machine: Machine, values: Dictionary, place: Vector3) -> String:
	if machine.global_position.distance_to(place) > SAME:
		return "non torna al posto di partenza"
	for part: String in values:
		var gap := absf(machine.value_of(part) - float(values[part]))
		if machine._config["parts"][part]["move"] == "rot":
			gap = absf(wrapf(gap, -180.0, 180.0))
		if gap > SAME:
			return "la parte «%s» non torna com'era" % part
	return ""


func _ride_error(machine: Machine, seat: Vector3, goal: Vector3) -> String:
	if machine.global_position.distance_to(goal) > SAME:
		return "non arriva a destinazione"
	if machine.to_local(_hero.global_position).distance_to(seat) > LEFT_BEHIND:
		return "parte senza portare Wren con sé"
	for spot in walk.around(goal + Vector3.UP, GET_OFF):
		if spot.y < goal.y + DECK and walk.way_to(spot) == UseWalk.Way.REACHED:
			return ""
	return "all'arrivo Wren non ha un punto solido dove scendere"


func _use_refuge(machine: Machine) -> String:
	var open: Dictionary = machine._config["states"][1]
	await _hands.frames(int(float(machine._config["seconds"]) * LATE * 60.0))
	for part: String in open:
		if absf(machine.value_of(part) - float(open[part])) > SAME:
			return "Wren è vicina ma la porta non si apre"
	return await _use_panel("BenchPanel")


func _stock(machine: Machine) -> int:
	var gives: Dictionary = machine._config.get("gives", {})
	if gives.is_empty():
		return 0
	return int(machine._stores.materials.get(StringName(gives["material"]), 0))


func climb(ladder: KitLadder, foot: Vector3) -> String:
	if not await _hands.stand(foot, ladder.foot):
		return "Wren non riesce a stare in piedi davanti alla scala"
	var ticks := int(((ladder.top.y - foot.y) / _hero.stats.ladder_speed * LATE + 3.0) * 60.0)
	if not await _hands.push_along(-ladder.normal, ticks):
		return "Wren cammina contro la scala ma non la prende o non arriva in cima"
	await _hands.frames(SETTLE * 2)
	var gap := _hero.global_position.y - ladder.top.y
	if absf(gap) > UseHands.SAME_FLOOR or not _hero.is_on_floor():
		return "in cima Wren non trova un piano solido (%.1f m dal ripiano)" % gap
	if not walk.has_room(_hero.global_position):
		return "in cima Wren finisce dentro qualcosa"
	return await _climb_down(ladder, foot, ticks)


func _climb_down(ladder: KitLadder, foot: Vector3, ticks: int) -> String:
	if not await _hands.push_along(ladder.normal, ticks + 60):
		return "si sale ma dall'alto Wren non riesce a scendere"
	await _hands.frames(SETTLE * 2)
	if _hero.global_position.y > foot.y + UseHands.SAME_FLOOR:
		return "scendendo Wren si ferma a metà"
	return ""
