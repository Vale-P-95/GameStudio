## Takes Wren through every door of a land that leads to a furnished room, from room to room and
## back out, and writes down what stops her: a door she cannot use, no floor, an arrival inside a
## piece of furniture, a way out she cannot walk to, too little floor to move, objects out of
## reach. Each room is measured once, each door is used once. The way out is walked with her own
## controller; what cannot be reached on foot is reached by hand, so that one defect does not hide
## the next ones.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const FloorFlood := preload("res://tools/godot/playtester/floor_flood.gd")

const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "floe", "narrows", "scrivenhold"
]
const LAND_FILE := "res://src/levels/%s/data/%s_%s.json"
## Ticks she stands still in a room she has just entered: the rules of the open air (cold water,
## falls) must not reach her there.
const STAY := 150
## Fineness of the floor in a room and in front of a door (m).
const ROOM_CELL := 0.1
const YARD_CELL := 0.2
## In a room she may step down this much (m), in the open this much on her way to a door.
const ROOM_DROP := 0.6
const YARD_DROP := 0.5
## A door is joined to the land when she gets this far from it (m).
const YARD := 6.0
## Places tried in front of a door besides the middle: rings of the area where it answers (m).
const RINGS: Array[float] = [0.35, 0.7]
const TURNS := 8
## The floor may be this far under the doorstep: more is a hole (m).
const HOLE := 1.0
## A ladder may end this far over the ground and still be taken: as KitLadder has it (m).
const LADDER_HANG := 1.35
## Tries to get through by force, with a jump now and then (ticks).
const FORCE_TICKS := 240
const JUMP_EVERY := 40
## Rule 11 of docs/REGOLE.md: floor (m²) with this room around her (m).
const AMPLE_FLOOR := 6.0
const AMPLE_RADIUS := 0.55
## Measured on a grid: under the rule by less than this is not under it (m²).
const AMPLE_SLACK := 0.3
## A spot nearer than this to where she landed still counts as the arrival (m).
const NUDGE := 1.2
## Pushed farther than this while standing still: something was in her place (m).
const PUSHED := 0.2
## A fall longer than this on arrival is seen (m).
const LANDING := 0.5
## Free of a thing when she is this far from where she was in it (m).
const ARM := 1.0
## Back out farther than this from the doorstep is another place (m).
const SAME_DOORSTEP := 1.0
## Ticks for the ground to be built around her, and to come to rest.
const GROUND_TICKS := 10
const REST_TICKS := 40
## No new spot of the way in this many ticks: she is stuck.
const PATIENCE := 90
const NEAR := 0.12
## Looks this many spots ahead along the way.
const AHEAD := 3
## Height of the eyes, for the photos (m).
const EYES := 1.5
const CHEST := 0.9
const NAMES_SHOWN := 5
## Props lower or higher than this over the floor of the room are only to be seen: the candles of
## a chandelier, what lies at the bottom of a stair well (m).
const PROP_LOW := -0.3
const PROP_HIGH := 2.2
## So many out of reach means that a whole part of the room is.
const MANY_PROPS := 8

var _world: StillmereWorld
var _hero: Player
var _book: FindingBook
var _visits: InteriorVisits
var _tree: SceneTree
var _rooms: Dictionary
## Rooms measured -> {exit: Vector3 in the room}, where each exit is used from.
var _measured: Dictionary[StringName, Dictionary] = {}
var _doorstep := Vector3.ZERO
var _links := 0
var _smallest := INF


func _init(world: StillmereWorld, book: FindingBook) -> void:
	_world = world
	_hero = world.player as Player
	_book = book
	_tree = world.get_tree()
	_visits = world.visits
	_rooms = InteriorRoom.load_data()["rooms"]


## Goes through the doors of the land; with `only` just those that lead to these rooms, on their
## own or from inside. Totals: doors and rooms seen, inner passages used, smallest free floor.
func run(only: PackedStringArray) -> Dictionary:
	var doors := 0
	if _visits != null:
		var fade := _visits.fade_time
		_visits.fade_time = 0.0
		_hero.read_device_input = false
		var home := _hero.global_position
		for node in _tree.get_nodes_in_group(&"way_in"):
			var door := node as Area3D
			var behind := rooms_from([String(door.get_meta(&"room"))], _rooms)
			if only.is_empty() or behind.any(func(id: String) -> bool: return only.has(id)):
				doors += 1
				await _use(door)
		await _stand(home)
		_visits.fade_time = fade
	return {
		"doors": doors,
		"rooms": _measured.size(),
		"passages": _links,
		"smallest_m2": 0.0 if is_inf(_smallest) else snappedf(_smallest, 0.1),
	}


## Rooms of interiors.json that no door of the seven lands leads to, not even from another room.
static func unused_rooms() -> Array[String]:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	var doors: Array[String] = []
	for land in LANDS:
		doors.append_array(rooms_of_land(land))
	var reached := rooms_from(doors, rooms)
	var out: Array[String] = []
	for id: String in rooms:
		if not reached.has(id):
			out.append(id)
	return out


## Writes the rooms nobody can enter in the book: once for the whole game, not for each land.
static func report_unused(book: FindingBook) -> void:
	for id in unused_rooms():
		book.add(
			"stanza senza porta",
			FindingBook.Severity.MEDIUM,
			Vector3.ZERO,
			id,
			"La stanza «%s» è fatta e arredata, ma nessuna porta delle sette terre ci porta." % id,
			{"room": id},
			true
		)


## Rooms right behind the street doors of a land, from its data: only of houses that stand there.
static func rooms_of_land(land: String) -> Array[String]:
	var standing: Dictionary[String, bool] = {}
	for item: Dictionary in _read(land, "layout").get("objects", []):
		standing[item["k"]] = true
	for piece: Dictionary in _read(land, "levels").get("pieces", []):
		standing[piece["piece"]] = true
	var ways: Array = []
	var kinds: Dictionary = _read(land, "objects").get("kinds", {})
	for kind: String in kinds:
		if standing.has(kind):
			ways += kinds[kind].get("doors", []) + kinds[kind].get("ways", [])
	var table := _read(land, "rooms")
	for kind: String in table.get("kinds", {}):
		if standing.has(kind):
			ways += table["kinds"][kind]
	for place: Dictionary in table.get("places", []):
		ways += place["ways"]
	var out: Array[String] = []
	for way: Dictionary in ways:
		if way.has("room"):
			out.append(way["room"])
	for house: Dictionary in table.get("houses", []):
		if standing.has(house["piece"]):
			out.append_array(house["rooms"])
	return out


## `doors` and every room that opens from them, one after the other.
static func rooms_from(doors: Array, rooms: Dictionary) -> Array:
	var out := doors.duplicate()
	var next := 0
	while next < out.size():
		for exit: Dictionary in rooms.get(out[next], {}).get("exits", []):
			if not InteriorRoom.is_way_out(exit["to"]) and not out.has(exit["to"]):
				out.append(exit["to"])
		next += 1
	return out


static func _read(land: String, what: String) -> Dictionary:
	var path := LAND_FILE % [land, land, what]
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


## One street door: the doorstep, the rooms behind it, the way back.
func _use(door: Area3D) -> void:
	var room: StringName = door.get_meta(&"room")
	_doorstep = door.global_position - Vector3.UP * InteriorVisits.DOOR_AREA.y * 0.5
	await _stand(_doorstep)
	await _stand(await _before_door(door, room))
	if _visits.offered() != room:
		var other := _visits.offered()
		_add_outside(
			"porta che non risponde",
			FindingBook.Severity.SERIOUS,
			room,
			(
				"Davanti alla porta di «%s» il gioco non propone di entrare." % room
				if other == &""
				else "La porta di «%s» fa entrare in «%s»." % [room, other]
			)
		)
		return
	await _visits.use_door()
	if _visits.current_room != room:
		_add_outside(
			"stanza che non si apre",
			FindingBook.Severity.CRITICAL,
			room,
			"La porta di «%s» si apre ma la stanza non c'è." % room
		)
		return
	for i in STAY:
		await _tree.physics_frame
	if _visits.current_room != room:
		_add_outside(
			"stanza che caccia Wren",
			FindingBook.Severity.CRITICAL,
			room,
			(
				"Dopo pochi istanti dentro «%s», senza toccare nulla, Wren si ritrova all'aperto."
				% room
			)
		)
		return
	var way: StringName = door.get_meta(&"way", InteriorRoom.OUTSIDE)
	await _tour(room, [room], way)
	if _visits.current_room != room:
		_visits._return_outdoors()
		return
	await _go_out(door, room, way)


## Where she can stand to use the door: the doorstep itself, or a place next to it from which the
## land is within a walk. The doorstep counts on its own: there she lands on her way out.
func _before_door(door: Area3D, room: StringName) -> Vector3:
	var body := _flood()
	var places: Array[Vector3] = [_doorstep]
	for ring in RINGS:
		for i in TURNS:
			places.append(_doorstep + Vector3.RIGHT.rotated(Vector3.UP, TAU * i / TURNS) * ring)
	var free: Array[Vector3] = []
	for place in places:
		place.y = body.floor_under(place, _hero.stats.step_height, HOLE)
		if not is_nan(place.y) and body.fits(place) and body.around(place) == null:
			free.append(place)
	for place in free:
		if _joined(place):
			return place
	if free.is_empty():
		_add_outside(
			"soglia nel vuoto",
			FindingBook.Severity.SERIOUS,
			room,
			"Davanti alla porta di «%s» Wren non ha un posto dove stare in piedi." % room
		)
		return _doorstep
	if _open_from_inside(door, room):
		return free[0]
	var out := await _gets_away(free[0], YARD, true)
	_add_outside(
		"porta isolata",
		FindingBook.Severity.MEDIUM if out else FindingBook.Severity.SERIOUS,
		room,
		(
			"Alla porta di «%s» non si arriva camminando: intorno ci sono solo muri o pendii ripidi%s."
			% [room, "" if out else ", e da lì Wren non esce nemmeno saltando"]
		)
	)
	return free[0]


## True when another door of the same house leads to the room: this one may be on a balcony.
func _open_from_inside(door: Area3D, room: StringName) -> bool:
	for other in door.get_parent().get_children():
		if other == door or not other.is_in_group(&"way_in"):
			continue
		if rooms_from([String(other.get_meta(&"room"))], _rooms).has(String(room)):
			return true
	return false


## True when the land is within a walk of `from`, down the ladders too.
func _joined(from: Vector3) -> bool:
	var starts: Array[Vector3] = [from]
	var used: Array[KitLadder] = []
	while not starts.is_empty():
		var start: Vector3 = starts.pop_back()
		var area := Rect2(
			Vector2(start.x, start.z) - Vector2.ONE * YARD * 1.5, Vector2.ONE * YARD * 3.0
		)
		var flood := _flood()
		if flood.fill(start, area, YARD_CELL, _hero.stats.step_height, YARD_DROP, YARD):
			return true
		for node in _tree.get_nodes_in_group(KitLadder.GROUP):
			var ladder := node as KitLadder
			if used.has(ladder) or not _touches(flood, ladder.exit):
				continue
			used.append(ladder)
			# Some ladders come down through a pier: she takes hold from its planks.
			var foot := ladder.hold_at(ladder.foot.y)
			foot.y = ladder.top.y - HOLE
			foot.y = flood.floor_under(foot, 0.0, foot.y - ladder.foot.y + LADDER_HANG)
			if not is_nan(foot.y):
				starts.append(_free_start(foot))
	return false


func _touches(flood: FloorFlood, at: Vector3) -> bool:
	for spot in flood.spots:
		if spot.distance_to(at) < KitLadder.GRAB_REACH:
			return true
	return false


## True when she gets `far` metres away from `from` in one of eight directions.
func _gets_away(from: Vector3, far: float, jumping: bool) -> bool:
	for i in TURNS:
		await _stand(from)
		var way := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / TURNS)
		for tick in FORCE_TICKS:
			_push(_hero.global_position + way, tick if jumping else 0)
			await _tree.physics_frame
			var gone := _hero.global_position - from
			if Vector2(gone.x, gone.z).length() > far:
				return true
	return false


func _push(goal: Vector3, tick: int) -> void:
	_steer(goal)
	_hero.input.jump_pressed = tick % JUMP_EVERY == JUMP_EVERY - 1


## Measures the room Wren has just entered, then goes on to those that open from it and back.
func _tour(room: StringName, seen: Array, from: StringName) -> void:
	if not _measured.has(room):
		await _measure(room, from)
	for exit: StringName in _measured[room]:
		if InteriorRoom.is_way_out(exit) or seen.has(exit):
			continue
		seen.append(exit)
		if not await _pass(room, exit):
			continue
		await _tour(exit, seen, room)
		if not _measured[exit].has(room) or not await _pass(exit, room):
			return


## Through an inner door. False, with a line in the book, when it does not work.
func _pass(room: StringName, exit: StringName) -> bool:
	await _stand_in(room, _measured[room][exit])
	if _visits.offered() == exit:
		await _visits.use_door()
		_links += 1
	if _visits.current_room == exit:
		return true
	_add_inside(
		"passaggio che non funziona",
		FindingBook.Severity.SERIOUS,
		_origin() + (_measured[room][exit] as Vector3),
		room,
		"Dalla stanza «%s» non si passa in «%s»." % [room, exit]
	)
	return false


## Leaves by the street door she came from: free ground in front of the same door.
func _go_out(door: Area3D, room: StringName, way: StringName) -> void:
	if not _measured[room].has(way):
		_add_inside(
			"stanza senza uscita",
			FindingBook.Severity.CRITICAL,
			_hero.global_position,
			room,
			"Dalla stanza «%s» non si torna in strada dalla porta da cui si è entrati." % room
		)
		_visits._return_outdoors()
		return
	await _stand_in(room, _measured[room][way])
	if _visits.offered() == way:
		await _visits.use_door()
	if _visits.current_room != InteriorRoom.OUTSIDE:
		_add_inside(
			"uscita che non risponde",
			FindingBook.Severity.CRITICAL,
			_origin() + (_measured[room][way] as Vector3),
			room,
			"Sull'uscita di «%s» il gioco non propone di uscire." % room
		)
		_visits._return_outdoors()
		return
	var solid := _flood(FloorFlood.SLACK).touched(_doorstep)
	await _rest()
	var at := _hero.global_position
	var away := Vector2(at.x - _doorstep.x, at.z - _doorstep.z).length()
	if at.y < _doorstep.y - HOLE:
		var under := at.y < _world.height_at(at.x, at.z) - HOLE
		_add_outside(
			"caduta uscendo",
			FindingBook.Severity.CRITICAL if under else FindingBook.Severity.SERIOUS,
			room,
			"Uscendo da «%s» Wren cade %.1f m sotto la porta." % [room, _doorstep.y - at.y]
		)
	elif away > SAME_DOORSTEP or not _hero.is_on_floor():
		_add_outside(
			"uscita fuori posto",
			FindingBook.Severity.SERIOUS,
			room,
			"Uscendo da «%s» Wren finisce a %.1f m dalla sua porta." % [room, away]
		)
	elif solid != null and (away > PUSHED or at.y - _doorstep.y > LANDING):
		_add_outside(
			"soglia occupata",
			FindingBook.Severity.MEDIUM,
			room,
			(
				"Uscendo da «%s» Wren compare dentro %s, che la spinge di %.1f m."
				% [room, _name(solid), _doorstep.distance_to(at)]
			)
		)
	elif not door.overlaps_body(_hero):
		_add_outside(
			"uscita fuori posto",
			FindingBook.Severity.MINOR,
			room,
			"Uscita da «%s», Wren non è più davanti alla porta e non può rientrare subito." % room
		)


## Everything about a room, from where she has just arrived.
func _measure(room: StringName, from: StringName) -> void:
	var exits: Dictionary = {}
	_measured[room] = exits
	var landed := _hero.global_position
	var origin := _origin()
	var wanted := _room_node().arrival(from).origin
	if wanted.y <= InteriorVisits.ON_STAIRS:
		# By now the physics may already have thrown her out of what stands there.
		landed = origin + wanted
	var solid := _flood(FloorFlood.SLACK).touched(landed)
	await _rest()
	var stood := _hero.global_position
	if stood.y < origin.y - LANDING or not _hero.is_on_floor():
		_add_inside(
			"pavimento mancante",
			FindingBook.Severity.CRITICAL,
			landed,
			room,
			"Entrando in «%s» Wren non trova il pavimento e cade." % room
		)
		for way: Area3D in _room_node().find_children("Exit_*", "Area3D", false, false):
			exits[_target(way)] = way.global_position - Vector3.UP * CHEST - origin
		return
	await _check_arrival(room, landed, stood, solid)
	var size: Array = _rooms[String(room)]["size"]
	var half := Vector2(float(size[0]), float(size[1])) * 0.5
	var area := Rect2(Vector2(origin.x, origin.z) - half, half * 2.0)
	var flood := _flood()
	flood.fill(_free_start(stood), area, ROOM_CELL, _hero.stats.step_height, ROOM_DROP)
	for way: Area3D in _room_node().find_children("Exit_*", "Area3D", false, false):
		var exit := _target(way)
		var at := _nearest(flood, way)
		if at >= 0:
			exits[exit] = flood.spots[at] - origin
			await _walk_to(room, exit, flood.way_to(at))
			continue
		await _report_far_exit(room, exit, way, flood)
		exits[exit] = way.global_position - Vector3.UP * CHEST - origin
	_check_space(room, flood)
	_check_uses(room, flood)


func _check_arrival(room: StringName, landed: Vector3, stood: Vector3, solid: Node) -> void:
	var pushed := Vector2(stood.x - landed.x, stood.z - landed.z).length()
	var shell := _flood().around(stood)
	if shell != null or (solid != null and pushed > PUSHED):
		var free := await _gets_away(stood, ARM, false)
		var end := "ci resta chiusa finché non salta"
		if shell == null:
			end = "viene spinta di %.1f m" % pushed
		elif free:
			end = "ne esce attraversandolo"
		_add_inside(
			"arrivo dentro un oggetto",
			FindingBook.Severity.MEDIUM if free else FindingBook.Severity.SERIOUS,
			landed,
			room,
			(
				"Entrando in «%s» Wren compare dentro %s e %s."
				% [room, _name(shell if shell != null else solid), end]
			)
		)
		await _stand(stood)
	if landed.y - stood.y > LANDING:
		_add_inside(
			"arrivo a mezz'aria",
			FindingBook.Severity.MINOR,
			landed,
			room,
			"Entrando in «%s» Wren cade di %.1f m." % [room, landed.y - stood.y]
		)


## An exit that the floor does not lead to. Before saying so she tries by force.
func _report_far_exit(room: StringName, exit: StringName, way: Area3D, flood: FloorFlood) -> void:
	var goal := way.global_position - Vector3.UP * CHEST
	var foot := goal
	var gap := INF
	for spot in flood.spots:
		var away := Vector2(spot.x - goal.x, spot.z - goal.z).length()
		if away < gap:
			gap = away
			foot = spot
	var why := "si ferma a %.1f m" % foot.distance_to(goal)
	var tries: Array[Vector3] = [foot]
	if flood.slope_angle > 0.0:
		foot = flood.slope_at
		tries.append(foot)
		why = (
			"la salita ha una pendenza di %.0f°, Wren cammina fino a %.0f°"
			% [rad_to_deg(flood.slope_angle), rad_to_deg(_hero.floor_max_angle)]
		)
	var forced := false
	for from in tries:
		forced = forced or await _forces(from, goal, exit)
	var out := InteriorRoom.is_way_out(exit)
	var severity := FindingBook.Severity.CRITICAL if out else FindingBook.Severity.SERIOUS
	if forced:
		# Stairs that cannot be walked are plainly broken; a way out behind a stool is a nuisance.
		severity = (
			FindingBook.Severity.SERIOUS if flood.slope_angle > 0.0 else FindingBook.Severity.MEDIUM
		)
	_add_inside(
		"uscita irraggiungibile",
		severity,
		foot,
		room,
		(
			"In «%s» Wren non arriva a piedi all'uscita che porta %s: %s%s."
			% [
				room,
				"in strada" if out else "in «%s»" % exit,
				why,
				"; ci riesce solo saltando" if forced else ", e non ci riesce nemmeno saltando"
			]
		),
		{"exit": String(exit), "walkable_m2": flood.spots.size() * ROOM_CELL * ROOM_CELL}
	)


## Runs and jumps from `from` straight at an exit: true when it is offered in the end.
func _forces(from: Vector3, goal: Vector3, exit: StringName) -> bool:
	await _stand(from)
	for tick in FORCE_TICKS:
		_push(goal, tick)
		await _tree.physics_frame
		if _visits.offered() == exit:
			return true
	return false


## Rule 11: from the way in, ample floor with some room around her.
func _check_space(room: StringName, flood: FloorFlood) -> void:
	if flood.spots.is_empty():
		_add_inside(
			"stanza bloccata",
			FindingBook.Severity.CRITICAL,
			_hero.global_position,
			room,
			"In «%s» Wren non può muoversi da dove entra." % room
		)
		return
	var ample := flood.widest(_flood(0.0, AMPLE_RADIUS))
	_smallest = minf(_smallest, ample)
	if ample >= AMPLE_FLOOR - AMPLE_SLACK:
		return
	_add_inside(
		"stanza stretta",
		FindingBook.Severity.MEDIUM,
		flood.spots[0],
		room,
		(
			"In «%s» il pavimento comodo è di %.1f m²: la regola ne chiede almeno %.0f."
			% [room, ample, AMPLE_FLOOR]
		),
		{"ample_m2": ample, "walkable_m2": flood.spots.size() * ROOM_CELL * ROOM_CELL}
	)


## Props to touch and places to use, all within her reach from the floor she can walk.
func _check_uses(room: StringName, flood: FloorFlood) -> void:
	var far: Array[Node3D] = []
	for node in _tree.get_nodes_in_group(PropHandler.GROUP):
		var prop := node as Node3D
		if not _room_node().is_ancestor_of(prop):
			continue
		var height := prop.global_position.y - _origin().y
		if height < PROP_LOW or height > PROP_HIGH:
			continue
		if not _in_reach(prop.global_position, flood):
			far.append(prop)
	# One jug in a corner is set dressing; what she could take, or a whole shelf, is not.
	var takes := far.any(func(p: Node3D) -> bool: return p.get_meta(&"action", &"") == &"take")
	if takes or far.size() >= MANY_PROPS:
		var many := far.size() >= MANY_PROPS
		var names := PackedStringArray()
		for prop in far:
			var label := String(prop.get_meta(&"prop_kind", prop.name))
			if not names.has(label):
				names.append(label)
		_add_inside(
			"oggetto fuori portata",
			FindingBook.Severity.MEDIUM if many else FindingBook.Severity.MINOR,
			far[0].global_position,
			room,
			(
				"In «%s» Wren non arriva a %d oggetti da prendere o guardare (%s)."
				% [room, far.size(), ", ".join(names.slice(0, NAMES_SHOWN))]
			),
			{"props": far.map(func(p: Node3D) -> String: return String(p.name))}
		)
	for node in _room_node().find_children("*", "Area3D", true, false):
		var use := node as Area3D
		if String(use.name).begins_with("Exit_") or use.collision_mask & _hero.collision_layer == 0:
			continue
		if _nearest(flood, use) < 0:
			_add_inside(
				"punto da usare irraggiungibile",
				FindingBook.Severity.SERIOUS,
				use.global_position,
				room,
				"In «%s» Wren non arriva a «%s»." % [room, use.name]
			)


## Walks to the exit with her own controller and expects it to be offered there.
func _walk_to(room: StringName, exit: StringName, way: PackedVector3Array) -> void:
	await _stand(way[0])
	var reached := await _follow(way)
	# The shortest way grazes the foot of a stair: a player comes at it from another side.
	var foot := maxi(reached, 0)
	for i in TURNS * 2:
		if reached < 0 or _visits.offered() == exit:
			break
		var out := ARM if i < TURNS else ARM * 0.5
		var side := way[foot] + Vector3.RIGHT.rotated(Vector3.UP, TAU * i / TURNS) * out
		side.y = _flood().floor_under(side, _hero.stats.step_height, ROOM_DROP)
		if is_nan(side.y) or not _flood().fits(side) or _flood().around(side) != null:
			continue
		await _stand(side)
		reached = await _follow(way.slice(foot))
		if reached >= 0:
			reached += foot
	if _visits.offered() == exit:
		return
	var at := _hero.global_position
	await _stand(way[way.size() - 1])
	var where := "in strada" if InteriorRoom.is_way_out(exit) else "in «%s»" % exit
	if _visits.offered() != exit:
		_add_inside(
			"uscita che non risponde",
			FindingBook.Severity.SERIOUS,
			_hero.global_position,
			room,
			"In «%s» il gioco non propone di passare %s, anche stando sull'uscita." % [room, where]
		)
	elif reached >= 0:
		_add_inside(
			"passaggio stretto",
			FindingBook.Severity.MEDIUM,
			at,
			room,
			"In «%s» Wren si incastra andando verso l'uscita che porta %s." % [room, where],
			{"exit": String(exit), "left_m": (way.size() - reached) * ROOM_CELL}
		)


## Follows the spots one by one. -1 when she gets to the last, else the number where she stopped.
func _follow(way: PackedVector3Array) -> int:
	var next := 0
	var still := 0
	_hero.input.walking = true
	while next < way.size() and still < PATIENCE:
		var goal := way[mini(next + AHEAD, way.size() - 1)]
		_steer(goal)
		await _tree.physics_frame
		still += 1
		for i in range(way.size() - 1, next - 1, -1):
			var gap := way[i] - _hero.global_position
			var near := NEAR if i == way.size() - 1 else ROOM_CELL * 1.5
			if i <= next + AHEAD and Vector2(gap.x, gap.z).length() < near:
				next = i + 1
				still = 0
				break
	_hero.input.walking = false
	_hero.input.move = Vector2.ZERO
	return -1 if next >= way.size() else next


func _steer(goal: Vector3) -> void:
	var way := goal - _hero.global_position
	var forward := Vector3(way.x, 0.0, way.z).normalized()
	var yaw := _hero.camera_rig.yaw if _hero.camera_rig != null else _hero.camera_yaw
	var stick := forward.rotated(Vector3.UP, -yaw)
	_hero.input.move = Vector2(stick.x, stick.z)


## Number of the first spot of the flood where she touches `area`, best well inside it; or -1.
func _nearest(flood: FloorFlood, area: Area3D) -> int:
	var shape := area.find_children("*", "CollisionShape3D", true, false)
	if shape.is_empty():
		return -1
	var box := (shape[0] as CollisionShape3D).shape.get_debug_mesh().get_aabb()
	var into := (shape[0] as Node3D).global_transform.affine_inverse()
	for reach: float in [-ROOM_CELL, _radius() - ROOM_CELL]:
		var near := box.grow(reach)
		for i in flood.spots.size():
			var at := into * flood.spots[i]
			if (
				at.x > near.position.x
				and at.x < near.end.x
				and at.z > near.position.z
				and at.z < near.end.z
				and at.y < box.end.y
				and at.y + _tall() > box.position.y
			):
				return i
	return -1


func _in_reach(at: Vector3, flood: FloorFlood) -> bool:
	for spot in flood.spots:
		if (spot + Vector3.UP * CHEST).distance_to(at) <= PropHandler.REACH:
			return true
	return false


## `stood`, or the nearest spot around it with room for her: an arrival against a table is one
## defect, not the end of the room.
func _free_start(stood: Vector3) -> Vector3:
	var body := _flood()
	if body.fits(stood) and body.around(stood) == null:
		return stood
	var ring := ROOM_CELL
	while ring <= NUDGE:
		for i in TURNS:
			var at := stood + Vector3.RIGHT.rotated(Vector3.UP, TAU * i / TURNS) * ring
			at.y = body.floor_under(at, _hero.stats.step_height, ROOM_DROP)
			if not is_nan(at.y) and body.fits(at) and body.around(at) == null:
				return at
		ring += ROOM_CELL
	return stood


## A new flood with the body of Wren; `slim` takes a little more off its width.
func _flood(slim := 0.0, radius := 0.0) -> FloorFlood:
	return FloorFlood.new(
		_hero.get_world_3d().direct_space_state,
		_hero.collision_mask,
		[_hero.get_rid()],
		(radius if radius > 0.0 else _radius()) - slim,
		_tall()
	)


func _radius() -> float:
	return (_hero.body_shape.shape as CapsuleShape3D).radius


func _tall() -> float:
	return (_hero.body_shape.shape as CapsuleShape3D).height


func _room_node() -> InteriorRoom:
	return _visits._room


func _target(way: Area3D) -> StringName:
	return StringName(String(way.name).trim_prefix("Exit_"))


func _origin() -> Vector3:
	return _room_node().global_position


func _stand_in(room: StringName, at: Vector3) -> void:
	if _visits.current_room == room:
		await _stand(_origin() + at)


## Puts her with her feet at `at`, waits for the ground there, and lets her come to rest.
func _stand(at: Vector3) -> void:
	_hero._set_state(Player.State.MOVE)
	_hero.input.move = Vector2.ZERO
	for i in GROUND_TICKS:
		_hero.velocity = Vector3.ZERO
		_hero.global_position = at + Vector3.UP * 0.05
		await _tree.physics_frame
	_hero.reset_physics_interpolation()
	_hero.traversal.forget_fall()
	_hero.health.reset()
	if _hero.camera_rig != null:
		_hero.camera_rig.snap()
	await _rest()


func _rest() -> void:
	_hero.input.move = Vector2.ZERO
	for i in REST_TICKS:
		await _tree.physics_frame


## What a player would call the thing: the prop by its kind, else the walls of the place.
func _name(body: Node) -> String:
	if body.has_meta(&"prop_kind"):
		return "«%s»" % body.get_meta(&"prop_kind")
	var room := _room_node()
	if room != null and room.is_ancestor_of(body):
		return "un muro o un mobile"
	return "«%s»" % body.name


func _add_outside(
	kind: String, severity: FindingBook.Severity, room: StringName, text: String
) -> void:
	var details := {"room": String(room), "door": _numbers(_doorstep)}
	_book.add(kind, severity, _doorstep, String(room), text, details)


func _add_inside(
	kind: String,
	severity: FindingBook.Severity,
	at: Vector3,
	room: StringName,
	text: String,
	more: Dictionary = {}
) -> void:
	var details := {"room": String(room), "door": _numbers(_doorstep)}
	var node := _room_node()
	if node != null:
		details["photo_from"] = _numbers(node.global_transform * node.arrival().origin)
		details["photo_from"][1] += EYES
		details["photo_at"] = _numbers(at)
		details["origin"] = _numbers(node.global_position)
	details.merge(more)
	_book.add(kind, severity, at, String(room), text, details)


static func _numbers(at: Vector3) -> Array:
	return [snappedf(at.x, 0.01), snappedf(at.y, 0.01), snappedf(at.z, 0.01)]
