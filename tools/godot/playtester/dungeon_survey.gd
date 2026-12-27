## Walks the dungeon La Sentina with the real Wren: every link in both directions at every water
## height, every lever and gate, the whole route from the landing to the great hall, and the ways to
## climb out of the plan. The walks give a graph, and the graph says whether some order of actions
## locks her in. Shared tools of the lands do not fit here: they need a terrain.
##
## Usage: `var totals: Dictionary = await DungeonSurvey.new(get_tree(), book).run()`. Needs no land
## and leaves nothing in the tree. Works without a graphics card.
extends "res://tools/godot/playtester/dungeon_walker.gd"

const HOME := "res://src/levels/sentina/"
const LEVELS_DIR := "res://src/levels"
const LEVELS: Array[String] = ["low", "mid", "high"]
const LEVEL_NAMES := {"low": "bassa", "mid": "media", "high": "alta"}
## Folders of src/levels that hold scenes but are not closed places: the lands and the test rooms.
const NOT_DUNGEONS: Array[String] = [
	"stillmere",
	"cedar_deep",
	"hollow_plains",
	"eight_vales",
	"floe",
	"narrows",
	"scrivenhold",
	"test_range",
	"audio",
]

## Rooms behind the low doors: she can be there only with the low lake.
const LOW_ONLY: Array[String] = ["sala_di_sotto", "volte", "passo_gola", "gola", "molo"]
## Furnishings in the words of the report.
const PIECES := {
	"barrel": "la botte",
	"crate": "la cassa",
	"bunk": "il letto a castello",
	"table": "il tavolo",
	"stove": "la stufa",
	"brazier": "il braciere",
	"trough": "la tinozza",
	"pillar": "il pilastro",
}

## Points that Wren reaches from a place, with the corners before them.
const POINT_WAYS := {
	"volantino_bassa": ["chiuse", [[27.2, 6.4]]],
	"volantino_media": ["chiuse", [[27.2, 6.4]]],
	"volantino_alta": ["chiuse", [[27.2, 6.4]]],
	"kappa": ["pozzo", []],
	"freno_ruota": ["ruota", [[19.0, 5.0]]],
	"montacarichi": ["ruota", []],
	"leva_gola": ["molo", []],
}
## Set when the fight with the wheel is won.
const WHEEL_STOPPED := &"ruota_ferma"
## How close to a point she goes before she uses it (m); its reach is USE_RANGE of the level.
const BESIDE := 0.9
## The sluice gallery: on the boat, and where the balcony is boarded from it.
const BOAT_DECK := Vector2(37.4, 8.6)
const BALCONY_EDGE := Vector2(40.6, 8.6)
const BALCONY_DROP := Vector2(40.6, 6.2)
const BALCONY := 3.2
## Height of the deck over the origin of the boat (m), with a hair to spare.
const BOAT_DECK_HEIGHT := 0.4
const ON_BOAT := "sulla barca"
## Spots of the gallery where a moving lake could catch her: name -> [x, height, z].
const RISKY_SPOTS := {
	"accanto alla barca": [37.4, -2.4, 10.4],
	ON_BOAT: [37.4, 0.0, 8.6],
	"in mezzo alla tinozza": [33.0, -2.4, 12.0],
	"sotto il ballatoio": [40.6, 0.0, 13.0],
	"sulla rampa della tinozza": [30.0, -1.2, 16.0],
}
## The race against the lake: from the MIDDLE wheel down to the low door of the west room.
const RACE := [[27.2, 6.4], [27.2, 12.0], [20.0, 12.0], [19.0, 5.0], [5.0, 5.0], [4.0, 21.0]]
## Out of the pit of the gallery when the lake is low: by its ramp.
const PIT_OUT: Array = [[33.0, 16.0], [27.0, 16.0]]

const PUSH_SECONDS := 3.5
const WALK_SECONDS := 2.0
const CLIMB_SECONDS := 5.0
const FALL_SECONDS := 4.0
const COMPASS := 8
## A furnishing this close to a wall may be a step over it (m).
const BY_WALL := 1.2
const LAMP_GRID := 2.0
## Weaker than this the flat light does not count.
const AMBIENT_FLOOR := 0.05
## With no flat light, at least this share of the floor must be in reach of a lamp.
const DARK_SHARE := 0.5

## Measured ways: "level|from|to" -> true.
var _open_ways := {}
## Measured points: "level|point" -> true.
var _usable := {}
## Heights of the lake from which the boat carried her to the balcony.
var _boat_from: Array[String] = []


## The whole check. Totals: walks done and passed, states of the graph, what is still a placeholder,
## share of the floor in reach of a lamp, other closed places found in src/levels.
func run() -> Dictionary:
	var began := Time.get_ticks_msec()
	await _open_world()
	var totals := {"uncovered_links": _uncovered_links(), "lamps": _check_lamps()}
	totals["placeholders"] = _check_placeholders()
	totals["entrances"] = _check_entrance()
	totals["other_places"] = _other_places()
	totals["legs"] = await _walk_legs()
	totals["points"] = await _try_points()
	totals["gates"] = await _try_gates()
	totals["balcony_without_boat"] = await _try_boat()
	totals["boat_works_from"] = _boat_from
	totals["water_changes"] = await _try_moving_water()
	totals["swim"] = await _measure_swim()
	totals["race"] = await _race_the_lake()
	# The furnishings first: their way out is easier to try by hand than a bare wall.
	totals["climbs"] = await _climb_furnishings()
	totals["pushes"] = await _push_walls()
	totals["graph"] = _check_graph()
	totals["whole_route"] = await _whole_route()
	_close_world()
	totals["walked_m"] = snappedf(walked, 1.0)
	totals["play_minutes"] = snappedf(ticks / 3600.0, 0.1)
	totals["seconds"] = (Time.get_ticks_msec() - began) / 1000.0
	return totals


# --- What the data say ---


## Links of the layout that no leg crosses: the plan has changed and this file must follow.
func _uncovered_links() -> PackedStringArray:
	var missing: PackedStringArray = []
	for link: Dictionary in _world.layout.data["links"]:
		var a := _doorway_middle(link)
		var crossed := LEGS.any(func(leg: Array) -> bool: return _passes(_line(leg), a))
		# The balcony is reached only by boat; its way on is a leg of its own.
		if not crossed:
			missing.append("%s-%s" % [link["a"], link["b"]])
	return missing


func _doorway_middle(link: Dictionary) -> Vector2:
	var a := SentinaLayout.rect_of(_world.layout.space(link["a"]))
	var b := SentinaLayout.rect_of(_world.layout.space(link["b"]))
	var middle: float = (float(link["from"]) + float(link["to"])) * 0.5
	match SentinaLayout.side_towards(a, b):
		&"west":
			return Vector2(a.position.x, middle)
		&"east":
			return Vector2(a.end.x, middle)
		&"north":
			return Vector2(middle, a.position.y)
	return Vector2(middle, a.end.y)


static func _passes(line: PackedVector2Array, spot: Vector2) -> bool:
	for i in range(1, line.size()):
		var foot := Geometry2D.get_closest_point_to_segment(spot, line[i - 1], line[i])
		if foot.distance_to(spot) < 1.5:
			return true
	return false


## Lamps in reach of each room. The rooms also have a flat light: black only without both.
func _check_lamps() -> Dictionary:
	var lamps := _world.find_children("*", "OmniLight3D", true, false)
	var flat := 0.0
	for node: WorldEnvironment in _world.find_children("*", "WorldEnvironment", true, false):
		var sky := node.environment
		flat = maxf(flat, sky.ambient_light_energy * sky.ambient_light_color.get_luminance())
	var shares := {}
	for space: Dictionary in _world.layout.data["spaces"]:
		var rect := SentinaLayout.rect_of(space)
		var lit := 0
		var all := 0
		var x := rect.position.x + LAMP_GRID * 0.5
		while x < rect.end.x:
			var z := rect.position.y + LAMP_GRID * 0.5
			while z < rect.end.y:
				var at := Vector3(x, float(space["floor"]) + 1.0, z)
				all += 1
				if lamps.any(_reaches.bind(at)):
					lit += 1
				z += LAMP_GRID
			x += LAMP_GRID
		shares[space["id"]] = snappedf(float(lit) / maxf(all, 1.0), 0.01)
		if lit < all * DARK_SHARE and flat < AMBIENT_FLOOR:
			_add(
				"buio totale",
				FindingBook.Severity.SERIOUS,
				_center(space),
				_name_of(space["id"]),
				"Questa stanza non ha luce diffusa e più di metà è fuori dalle lampade: lì è nera."
			)
	return {"ambient": snappedf(flat, 0.01), "floor_in_reach": shares}


static func _reaches(lamp: OmniLight3D, at: Vector3) -> bool:
	return lamp.light_energy > 0.0 and lamp.global_position.distance_to(at) < lamp.omni_range


## Things that stand in for something still to make, said once.
func _check_placeholders() -> PackedStringArray:
	var found: PackedStringArray = []
	for point: Dictionary in _world.layout.data["points"]:
		if not point.has("water"):
			found.append("paletto giallo «%s»" % point["label"])
	for prop: Dictionary in _world.layout.data["props"]:
		found.append("scatola colorata al posto di «%s»" % prop["kind"])
	var signs := _world.find_children("*", "Label3D", true, false).size()
	if signs > 0:
		found.append("%d scritte di lavoro sospese nell'aria" % signs)
	if not found.is_empty():
		_add(
			"segnaposto",
			FindingBook.Severity.MINOR,
			_spot(_world.layout.data["points"][3]["at"]),
			"La Sentina",
			"Il dungeon è ancora una bozza giocabile. Segnaposto: %s." % "; ".join(found)
		)
	return found


## Files of the game, outside the dungeon's own folder, that lead to its scene.
func _check_entrance() -> PackedStringArray:
	var found: PackedStringArray = []
	_search("res://src", found)
	if found.is_empty():
		_add(
			"ingresso mancante",
			FindingBook.Severity.SERIOUS,
			_spot(_world.layout.data["spawn"]),
			"La Sentina",
			(
				"Dal gioco non ci si arriva: nessuna terra, porta o menu porta alla Sentina, "
				+ "e nemmeno l'uscita riporta fuori. Si apre solo dall'editor."
			)
		)
	return found


func _search(folder: String, found: PackedStringArray) -> void:
	for sub in DirAccess.get_directories_at(folder):
		if folder.path_join(sub) + "/" != HOME:
			_search(folder.path_join(sub), found)
	for file in DirAccess.get_files_at(folder):
		if not ["gd", "tscn", "json", "tres"].has(file.get_extension()):
			continue
		var text := FileAccess.get_file_as_string(folder.path_join(file))
		if text.contains(HOME) or text.contains("SentinaGraybox"):
			found.append(folder.path_join(file))


## Other folders of src/levels with a scene of their own: a new dungeon shows up here.
func _other_places() -> PackedStringArray:
	var found: PackedStringArray = []
	for sub in DirAccess.get_directories_at(LEVELS_DIR):
		var folder := LEVELS_DIR.path_join(sub)
		if NOT_DUNGEONS.has(sub) or folder + "/" == HOME:
			continue
		for file in DirAccess.get_files_at(folder):
			if file.get_extension() == "tscn":
				found.append(folder.path_join(file))
	return found


# --- Walks ---


## Every leg, both ways, at every height of the lake that lets her be there. All gates open.
func _walk_legs() -> Dictionary:
	var tried := 0
	var passed := 0
	for level in LEVELS:
		await _open_world()
		for leg: Array in LEGS:
			if leg[4] != "":
				_world.set_flag(StringName(leg[4]))
		await _set_lake(level)
		for leg: Array in LEGS:
			if LOW_ONLY.has(leg[0]) and level != "low":
				continue
			var allowed: bool = (leg[3] as Array).is_empty() or (leg[3] as Array).has(level)
			tried += 1
			passed += int(await _try_leg(leg, false, level, allowed))
			if allowed:
				tried += 1
				passed += int(await _try_leg(leg, true, level, true))
	# Down from the balcony to the gallery: the way back from the kappa's well.
	for level in LEVELS:
		await _set_lake(level)
		await _stand("ballatoio")
		_label = "discesa dal ballatoio, acqua %s" % LEVEL_NAMES[level]
		var line := [BALCONY_DROP, Vector2(27.2, 6.4), _place_flat("chiuse")]
		tried += 1
		if await _walk_line(line) != Walk.STUCK and _is_at("chiuse"):
			passed += 1
			_open_ways["%s|ballatoio|chiuse" % level] = true
		else:
			_report_blocked("ballatoio", "chiuse", level)
	return {"tried": tried, "passed": passed}


## One leg one way. True when she arrived.
func _try_leg(leg: Array, back: bool, level: String, allowed: bool) -> bool:
	var from: String = leg[1] if back else leg[0]
	var to: String = leg[0] if back else leg[1]
	var line := _line(leg)
	if back:
		line.reverse()
	_label = "%s > %s, acqua %s" % [from, to, LEVEL_NAMES[level]]
	await _stand(from)
	var way := await _walk_line(Array(line).slice(1))
	var there := way != Walk.STUCK and _is_at(to)
	log_lines.append("%s: %s %s" % [_label, Walk.keys()[way], _wren.global_position])
	if there:
		_open_ways["%s|%s|%s" % [level, from, to]] = true
	if there and not allowed:
		_add(
			"passaggio non previsto",
			FindingBook.Severity.MEDIUM,
			_wren.global_position,
			"%s > %s" % [from, to],
			(
				"Con l'acqua %s Wren passa da %s a %s: il progetto dice che lì deve fermarla."
				% [LEVEL_NAMES[level], _name_of(from), _name_of(to)]
			)
		)
	elif allowed and not there:
		_report_blocked(from, to, level)
	elif way == Walk.HELPED and there:
		_add(
			"intralcio",
			FindingBook.Severity.MINOR,
			_wren.global_position,
			"%s > %s" % [from, to],
			"Da %s a %s Wren passa solo aggirando o saltando." % [_name_of(from), _name_of(to)]
		)
	return there


func _report_blocked(from: String, to: String, level: String) -> void:
	if _out:
		return
	_add(
		"blocco",
		FindingBook.Severity.CRITICAL,
		_wren.global_position,
		"%s > %s" % [from, to],
		(
			"Con l'acqua %s Wren non riesce ad andare da %s a %s, e il progetto dice che si passa."
			% [LEVEL_NAMES[level], _name_of(from), _name_of(to)]
		)
	)


## Every point at every height: she walks to it and presses the key.
func _try_points() -> Dictionary:
	var tried := 0
	var worked := 0
	for level in LEVELS:
		for point: Dictionary in _world.layout.data["points"]:
			var id: String = point["id"]
			if point.has("stops_water"):
				continue
			if not POINT_WAYS.has(id):
				_add(
					"punto non provato",
					FindingBook.Severity.MINOR,
					_spot(point["at"]),
					id,
					(
						"Il punto «%s» è nuovo: il collaudatore non sa ancora arrivarci."
						% point["label"]
					)
				)
				continue
			var place: String = POINT_WAYS[id][0]
			if LOW_ONLY.has(place) and level != "low":
				continue
			await _open_world()
			await _set_lake(level)
			if point.has("needs"):
				_world.set_flag(StringName(point["needs"]))
			await _stand(place)
			_label = "punto %s, acqua %s" % [id, LEVEL_NAMES[level]]
			tried += 1
			if await _use(id):
				worked += 1
				_usable["%s|%s" % [level, id]] = true
			elif not _out:
				_add(
					"punto inutilizzabile",
					FindingBook.Severity.CRITICAL,
					_spot(point["at"]),
					id,
					(
						"Con l'acqua %s «%s» non si raggiunge o non risponde al tasto."
						% [LEVEL_NAMES[level], point["label"]]
					)
				)
	return {"tried": tried, "worked": worked}


## Walks from the place of a point to its side and presses the key. True when it did its work.
func _use(id: String) -> bool:
	var point := _point(id)
	var at := Vector2(point["at"][0], point["at"][2])
	for corner: Array in POINT_WAYS[id][1]:
		if await _walk(Vector2(corner[0], corner[1])) == Walk.STUCK:
			return false
	if await _walk(at, LEG_SECONDS, BESIDE) == Walk.STUCK:
		return false
	return await _press_on(point)


func _press_on(point: Dictionary) -> bool:
	# The wheel of the height the lake already has does nothing, and that is right.
	var already: bool = point.get("water", "") == _world.water_name
	await _press()
	if point.has("to"):
		return _wren.global_position.distance_to(_spot(point["to"])) < 1.0
	if point.has("flag"):
		return _world.has_flag(StringName(point["flag"]))
	if point.has("boss"):
		# The fight is a matter for a player: here it is enough that it starts and that it ends.
		var began: bool = _world.boss.active
		_world.boss.defeat()
		await _settle()
		return began and _world.has_flag(WHEEL_STOPPED)
	if already:
		var near := _wren.global_position.distance_to(_spot(point["at"]))
		return near <= SentinaGraybox.USE_RANGE
	var turned := _world.water_name == String(point["water"])
	await _settle()
	return turned


## The gates while still shut: pushed, jumped at and rolled at, none may let her by. The points that
## wait for something must not answer before it.
func _try_gates() -> int:
	var tried := 0
	for leg: Array in LEGS:
		if leg[4] == "":
			continue
		await _open_world()
		await _set_lake("low")
		await _stand(leg[0])
		_label = "cancello %s chiuso" % leg[4]
		tried += 1
		await _walk_line(Array(_line(leg)).slice(1), true)
		await _push(_flat().direction_to(_place_flat(leg[1])), PUSH_SECONDS, true, true)
		if _is_at(leg[1]) and _flat().distance_to(_place_flat(leg[1])) < 2.0:
			_add(
				"passaggio non previsto",
				FindingBook.Severity.MEDIUM,
				_wren.global_position,
				"%s > %s" % [leg[0], leg[1]],
				(
					"Wren passa da %s a %s anche con il cancello chiuso."
					% [_name_of(leg[0]), _name_of(leg[1])]
				)
			)
	for point: Dictionary in _world.layout.data["points"]:
		if not point.has("needs"):
			continue
		await _open_world()
		await _stand(POINT_WAYS[point["id"]][0])
		_label = "punto %s prima del tempo" % point["id"]
		tried += 1
		if await _use(point["id"]):
			_add(
				"ordine saltato",
				FindingBook.Severity.MEDIUM,
				_spot(point["at"]),
				point["id"],
				"«%s» risponde prima di ciò che dovrebbe sbloccarlo." % point["label"]
			)
	return tried


## Up to the balcony on the boat with the real wheel, from each height of the lake; and whether she
## can climb there without it.
func _try_boat() -> Array[String]:
	var by_hand: Array[String] = []
	for level in LEVELS:
		await _open_world()
		await _set_lake(level)
		await _stand("chiuse")
		_label = "barca, da acqua %s" % LEVEL_NAMES[level]
		if await _ride_boat():
			_boat_from.append(level)
		log_lines.append("%s: %s %s" % [_label, _boat_from.has(level), _wren.global_position])
		await _open_world()
		await _set_lake(level)
		await _put(Vector3(BALCONY_DROP.x, 0.05, BALCONY_DROP.y))
		_label = "ballatoio senza barca, acqua %s" % LEVEL_NAMES[level]
		await _push(Vector2.DOWN, CLIMB_SECONDS, true)
		var up := _wren.global_position.y > BALCONY - 0.2
		log_lines.append("%s: %s %s" % [_label, up, _wren.global_position])
		if up:
			by_hand.append(level)
		if up and level != "high":
			_add(
				"passaggio non previsto",
				FindingBook.Severity.MEDIUM,
				_wren.global_position,
				"ballatoio",
				(
					"Con l'acqua %s Wren sale sul ballatoio saltando: l'enigma della barca si salta."
					% LEVEL_NAMES[level]
				)
			)
	if _boat_from.is_empty():
		_add(
			"blocco",
			FindingBook.Severity.CRITICAL,
			_spot([BOAT_DECK.x, 0.0, BOAT_DECK.y]),
			"barca",
			"Con nessuna altezza dell'acqua la barca porta Wren sul ballatoio."
		)
	return by_hand


## From the gallery: turns the HIGH wheel, steps on the boat, waits, steps off on the balcony.
func _ride_boat() -> bool:
	if not await _use("volantino_alta"):
		return false
	return await _board_and_climb()


func _board_and_climb() -> bool:
	if await _walk(BOAT_DECK) == Walk.STUCK:
		return false
	await _settle()
	await _walk(BALCONY_EDGE)
	return _wren.global_position.y > BALCONY - 0.2


## Every change of height with Wren in the spots where the lake or the boat could catch her: she
## must still walk out of the gallery.
func _try_moving_water() -> int:
	var tried := 0
	await _open_world()
	for from in LEVELS:
		for to in LEVELS:
			if from == to:
				continue
			for spot_name: String in RISKY_SPOTS:
				await _set_lake(from)
				var spot := _spot(RISKY_SPOTS[spot_name])
				if spot_name == ON_BOAT:
					spot.y = _world.boat.global_position.y + BOAT_DECK_HEIGHT
				await _put(spot)
				_label = (
					"acqua da %s a %s, Wren %s" % [LEVEL_NAMES[from], LEVEL_NAMES[to], spot_name]
				)
				tried += 1
				_world.set_water(to)
				await _settle()
				if not await _leaves_pit():
					log_lines.append("%s: STUCK %s" % [_label, _wren.global_position])
					_report_trap(spot_name)
	# All three wheels at once: the last one wins.
	await _set_lake("low")
	for to: String in ["high", "low", "mid", "high", "mid"]:
		_world.set_water(to)
		await _wait(TICKS)
	await _settle()
	if not is_equal_approx(_world.water_level, _world.layout.water_height("mid")):
		_add(
			"acqua sbagliata",
			FindingBook.Severity.SERIOUS,
			_wren.global_position,
			"volantini",
			"Girando i volantini uno dopo l'altro l'acqua non si ferma all'altezza dell'ultimo."
		)
	return tried


func _leaves_pit() -> bool:
	var goal := _place_flat("chiuse")
	if await _walk(goal, LEG_SECONDS, 1.0) != Walk.STUCK:
		return true
	for corner: Array in PIT_OUT:
		await _walk(Vector2(corner[0], corner[1]))
	return await _walk(goal, LEG_SECONDS, 1.0) != Walk.STUCK


## Speeds and stamina in the lake at its three heights, against the dry floor.
func _measure_swim() -> Dictionary:
	await _open_world()
	var out := {}
	for level in LEVELS:
		await _set_lake(level)
		await _stand("ruota")
		_label = "nuoto, acqua %s" % LEVEL_NAMES[level]
		var from := _wren.global_position
		var stamina := _wren.stamina.current
		await _push(Vector2.RIGHT, 2.0, false)
		out[level] = {
			"depth": snappedf(_world.water_level - _wren.global_position.y, 0.01),
			"speed": snappedf(from.distance_to(_wren.global_position) / 2.0, 0.01),
			"stamina_spent": snappedf(stamina - _wren.stamina.current, 0.1),
		}
	if out["high"]["depth"] >= StillmereWater.WADE_MAX and out["high"]["stamina_spent"] <= 0.0:
		_add(
			"regola mancante",
			FindingBook.Severity.MINOR,
			_wren.global_position,
			"nuoto",
			"Con l'acqua alta Wren nuota senza spendere fiato; il progetto dice che ne spende."
		)
	return out


## Raises the lake and runs for the low door: does she get under it before the water shuts it?
func _race_the_lake() -> Dictionary:
	await _open_world()
	await _set_lake("low")
	await _stand("chiuse")
	await _walk(Vector2(27.2, 6.4))
	await _walk(Vector2(32.4, 6.4))
	_label = "corsa contro l'acqua"
	await _press()
	var began := ticks
	for corner: Array in RACE:
		_wren.input.sprint = true
		await _walk(Vector2(corner[0], corner[1]), LEG_SECONDS, NEAR, true)
	_wren.input.sprint = false
	await _walk(_place_flat("porta_bassa_ovest"))
	var seconds := (ticks - began) / float(TICKS)
	await _walk(_place_flat("sala_di_sotto"))
	var inside := _is_at("sala_di_sotto") and _flat().y > 30.0
	if inside:
		_add(
			"trappola",
			FindingBook.Severity.CRITICAL,
			_wren.global_position,
			"sala_di_sotto",
			(
				"Wren alza l'acqua, corre giù ed entra nella Sala di sotto prima che si chiuda: "
				+ "resta dentro, senza volantini."
			)
		)
	return {"seconds_to_door": snappedf(seconds, 0.1), "gets_inside": inside}


## Runs and jumps against the walls from every place, in eight directions.
func _push_walls() -> int:
	var tried := 0
	for level in LEVELS:
		await _open_world()
		await _set_lake(level)
		for place: String in PLACES:
			var low: bool = PLACES[place][1] < _world.water_level
			# Shut in by the lake she cannot be there; dry rooms are the same at every height.
			if LOW_ONLY.has(place) and level != "low":
				continue
			if not low and level != "mid" and place not in ["ruota", "chiuse", "pozzo"]:
				continue
			for i in COMPASS:
				await _stand(place)
				if _out:
					break
				_label = "spinta contro i muri: %s" % place
				tried += 1
				await _push(Vector2.from_angle(TAU * i / COMPASS), PUSH_SECONDS, true)
				if _out:
					await _report_escape("")
	return tried


## Tries each furnishing by a wall as a step over it, then checks that she can still come back.
func _climb_furnishings() -> int:
	var tried := 0
	await _open_world()
	for item: Array in _world.layout.data["dressing"]:
		if not _world.layout.data["dressing_solids"].has(item[0]):
			continue
		var at := Vector2(item[1], item[3])
		var space := _space_at(at)
		var wall := _wall_beside(space, at)
		if wall == Vector2.ZERO:
			continue
		var level := "low" if float(space["floor"]) < 0.0 else "mid"
		if _world.water_name != level:
			await _set_lake(level)
		var start := _free_spot(at, wall, float(space["floor"]))
		if is_nan(start.x):
			continue
		await _put(Vector3(start.x, float(space["floor"]) + 0.05, start.y))
		_label = "salita su %s in %s" % [item[0], space["id"]]
		tried += 1
		# First as she walks by, without a jump: running into a low thing vaults it by itself.
		await _push(wall, WALK_SECONDS, false)
		var by_running := _out
		if not _out:
			await _push(wall, CLIMB_SECONDS, true)
		log_lines.append("%s %s: %s %s %s" % [_label, at, _wren.global_position, _out, by_running])
		if _out:
			await _report_escape(item[0], by_running)
		elif await _walk(start, LEG_SECONDS, 1.0) == Walk.STUCK:
			_report_trap("%s in %s" % [item[0], space["id"]])
	return tried


## Direction of the nearest wall within BY_WALL of a furnishing, zero if none.
func _wall_beside(space: Dictionary, at: Vector2) -> Vector2:
	var rect := SentinaLayout.rect_of(space)
	var gaps := {
		Vector2.LEFT: at.x - rect.position.x,
		Vector2.RIGHT: rect.end.x - at.x,
		Vector2.UP: at.y - rect.position.y,
		Vector2.DOWN: rect.end.y - at.y,
	}
	var best := Vector2.ZERO
	var gap := BY_WALL + 0.2
	for side: Vector2 in gaps:
		if gaps[side] < gap:
			gap = gaps[side]
			best = side
	return best


## A free spot in front of a furnishing, away from the wall; NAN when there is none.
func _free_spot(at: Vector2, wall: Vector2, ground: float) -> Vector2:
	for metres: float in [1.2, 1.6, 2.0]:
		var spot := at - wall * metres
		var query := PhysicsShapeQueryParameters3D.new()
		var ball := SphereShape3D.new()
		ball.radius = 0.35
		query.shape = ball
		query.transform.origin = Vector3(spot.x, ground + 0.6, spot.y)
		query.collision_mask = SentinaGraybox.WORLD_LAYER
		if _world.get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty():
			return spot
	return Vector2(NAN, NAN)


## Out of the plan: goes on for a while to see how it ends, then writes it down, once for each room
## and way.
func _report_escape(step: String, by_running := false) -> void:
	var left_at := _wren.global_position
	var space := _nearest_space(left_at)
	var over := left_at.y > float(space["ceiling"]) - ON_WALL
	var outward := (_flat() - SentinaLayout.rect_of(space).get_center()).normalized()
	for way: Vector2 in [outward, Vector2.DOWN, Vector2.UP, Vector2.LEFT, Vector2.RIGHT]:
		if _wren.global_position.y < _lowest() - VOID:
			break
		await _push(way, FALL_SECONDS, false)
	var end := ", poi ricade in un'altra parte del dungeon, anche oltre un cancello chiuso"
	var severity := FindingBook.Severity.SERIOUS
	if _wren.global_position.y < _lowest() - VOID:
		end = ", poi cade nel vuoto e niente la riprende"
		severity = FindingBook.Severity.CRITICAL
	elif _space_at(_flat()).is_empty():
		end = ", e resta fuori dalle stanze, senza via per rientrare"
		severity = FindingBook.Severity.CRITICAL
	log_lines.append("ESCAPE %s: %s > %s" % [_label, left_at, _wren.global_position])
	var how := "saltando contro il muro"
	if step != "":
		var gait := "correndo" if by_running else "saltando"
		how = "%s contro %s vicino al muro" % [gait, PIECES.get(step, "«%s»" % step)]
	var wall := "passa dall'altra parte del muro"
	if over:
		wall = "sale in cima al muro (il soffitto si vede ma non ferma)"
	_add(
		"esce dal dungeon",
		severity,
		left_at,
		"%s, %s" % [space["id"], "sopra il muro" if over else "attraverso il muro"],
		"In %s, %s, Wren %s%s." % [_name_of(space["id"]), how, wall, end],
		true
	)


## The room whose edge is nearest to a spot, also from outside.
func _nearest_space(at: Vector3) -> Dictionary:
	var best := {}
	var gap := INF
	for space: Dictionary in _world.layout.data["spaces"]:
		var rect := SentinaLayout.rect_of(space)
		var flat := Vector2(at.x, at.z)
		var away := flat.distance_to(flat.clamp(rect.position, rect.end))
		if away < gap:
			gap = away
			best = space
	return best


func _report_trap(spot: String) -> void:
	if _out:
		return
	_add(
		"trappola",
		FindingBook.Severity.CRITICAL,
		_wren.global_position,
		spot,
		"Wren non riesce più a uscire da qui, nemmeno saltando (%s)." % _label
	)


# --- The graph ---


## All the states she can reach, by the walks measured above; from each the great hall must still be
## in reach.
func _check_graph() -> Dictionary:
	var start := "approdo|%s|" % String(_world.layout.data["water"]["start"])
	var ways := {}
	var came := {start: ""}
	var queue: Array[String] = [start]
	while not queue.is_empty():
		var state: String = queue.pop_front()
		ways[state] = _moves(state)
		for move: Array in ways[state]:
			if not came.has(move[1]):
				came[move[1]] = "%s, %s" % [came[state], move[0]]
				queue.append(move[1])
	var good := {}
	for state: String in ways:
		if state.begins_with("sala_grande|"):
			good[state] = true
	var goals := good.size()
	var grew := true
	while grew:
		grew = false
		for state: String in ways:
			if good.has(state):
				continue
			if ways[state].any(func(move: Array) -> bool: return good.has(move[1])):
				good[state] = true
				grew = true
	var dead := ways.keys().filter(func(state: String) -> bool: return not good.has(state))
	if goals == 0:
		_add(
			"blocco",
			FindingBook.Severity.CRITICAL,
			_spot(_world.layout.data["spawn"]),
			"percorso",
			"In nessun ordine di volantini e cancelli Wren arriva alla sala grande."
		)
	elif not dead.is_empty():
		var state: String = dead[0]
		_add(
			"ordine senza uscita",
			FindingBook.Severity.CRITICAL,
			_spot(PLACES[state.get_slice("|", 0)]),
			state.get_slice("|", 0),
			(
				"Con quest'ordine Wren resta chiusa dentro (%d situazioni): %s."
				% [dead.size(), String(came[state]).trim_prefix(", ")]
			)
		)
	return {"states": ways.size(), "locked": dead.size(), "goals": goals}


## Moves from a state "place|level|flags": [what she does, new state].
func _moves(state: String) -> Array:
	var place := state.get_slice("|", 0)
	var level := state.get_slice("|", 1)
	var flags := state.get_slice("|", 2).split(",", false)
	var held := ",".join(flags)
	var out := []
	for leg: Array in LEGS + [["ballatoio", "chiuse", [], [], ""]]:
		for pair: Array in [[leg[0], leg[1]], [leg[1], leg[0]]]:
			if pair[0] != place or not _open_ways.has("%s|%s|%s" % [level, place, pair[1]]):
				continue
			if leg[4] == "" or flags.has(leg[4]):
				out.append(["va a " + pair[1], "%s|%s|%s" % [pair[1], level, held]])
	for id: String in POINT_WAYS:
		if POINT_WAYS[id][0] != place or not _usable.has("%s|%s" % [level, id]):
			continue
		var point := _point(id)
		if point.has("needs") and not flags.has(point["needs"]):
			continue
		var after := flags.duplicate()
		if point.has("boss") and not after.has(String(WHEEL_STOPPED)):
			after.append(String(WHEEL_STOPPED))
			after.sort()
		if point.has("flag") and not after.has(point["flag"]):
			after.append(point["flag"])
			after.sort()
		var lake: String = point.get("water", level)
		var here := "approdo" if point.has("to") else place
		out.append(["usa " + id, "%s|%s|%s" % [here, lake, ",".join(after)]])
		if id == "volantino_alta" and _boat_from.has(level):
			out.append(["sale con la barca", "ballatoio|high|%s" % held])
	return out


# --- The whole route, from the landing to the great hall ---


## The intended order, on foot from one end to the other, with the real key on the real points: no
## placing, no opening by hand.
func _whole_route() -> Dictionary:
	await _open_world()
	_label = "percorso intero"
	var began := ticks
	var steps := [
		["approdo", "scala", "dormitorio", "rampa_ruota", "ruota", "passo_chiuse", "chiuse"],
		"boat",
		["ballatoio", "passo_kappa", "cengia", "pozzo"],
		"kappa",
		["pozzo", "cengia", "passo_kappa", "ballatoio", "chiuse"],
		"volantino_bassa",
		["chiuse", "passo_chiuse", "ruota", "porta_bassa_ovest", "sala_di_sotto"],
		["sala_di_sotto", "porta_bassa_ovest", "ruota"],
		"freno_ruota",
		["ruota", "porta_bassa_est", "volte", "passo_gola", "gola", "molo"],
		"leva_gola",
		["molo", "gola", "passo_gola", "volte", "porta_bassa_est", "ruota"],
		["ruota", "rampa_ruota", "dormitorio", "salita_camino", "sala_grande"],
	]
	var done := 0
	for step: Variant in steps:
		if not await _do_step(step):
			break
		done += 1
	var hurt := _wren.health.max_health - _wren.health.current
	if done < steps.size() and not _out:
		_add(
			"blocco",
			FindingBook.Severity.CRITICAL,
			_wren.global_position,
			"percorso intero",
			(
				"Percorrendo il dungeon dall'inizio Wren si ferma qui, al passo «%s»."
				% str(steps[done])
			)
		)
	return {
		"steps_done": done,
		"steps": steps.size(),
		"seconds": snappedf((ticks - began) / float(TICKS), 1.0),
		"health_lost": hurt,
	}


func _do_step(step: Variant) -> bool:
	if step is String:
		return await _ride_boat() if step == "boat" else await _use(step)
	var stops := step as Array
	for i in range(1, stops.size()):
		var corners := [_place_flat(stops[i])]
		for leg: Array in LEGS:
			if leg[0] == stops[i - 1] and leg[1] == stops[i]:
				corners = Array(_line(leg)).slice(1)
			elif leg[1] == stops[i - 1] and leg[0] == stops[i]:
				var line := _line(leg)
				line.reverse()
				corners = Array(line).slice(1)
		if stops[i - 1] == "ballatoio" and stops[i] == "chiuse":
			corners = [BALCONY_DROP, Vector2(27.2, 6.4), _place_flat("chiuse")]
		if await _walk_line(corners) == Walk.STUCK or not _is_at(stops[i]):
			return false
	return true
