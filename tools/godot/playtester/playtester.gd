## The automatic playtester: Wren walks a whole land by herself, with her own controller, and
## writes down where she gets stuck or falls, what she can walk through, what pops into view and
## every error of the log, with place, photo and severity.
##
## Usage without a graphics card (ways and collisions, faster than real time):
##   godot --headless --fixed-fps 60 --path . res://tools/godot/playtester/playtester.tscn \
##     -- <land> <out folder> [word...]
## With a card, the same without `--headless --fixed-fps 60` and with `--disable-vsync` also times
## every frame. The word `flashes`, with `--fixed-fps 60`, looks for flashes instead of timing.
## Words: `paths=a,b` only these paths; `grid=<m>` spacing of the walk off the paths (0: none);
## `part=<i>/<n>` only that share of it; `nosurvey` skips the check of the objects, `nopaths` the
## paths; `photos=<n>` most photos; `from=<resoconto.json>` does not walk: takes the photos of a
## report made without a graphics card (see README.md).
## `merge=<folder>,<folder>` does not open the land: one report out of those of the shares.
## `size=<w>x<h>` size of the window, in place of the one the player chose; `limit=<minutes>` closes
## the game if the round is not over by then (180).
## `check=rooms,uses,creatures` does not walk: only those checks of the open land. `check=camera`
## plays the land with the eye on the camera (`camera=walk,turn,fight,aim,shore,rooms` only some
## parts, `part=<i>/<n>` a share of the paths and rooms; numbers in `telecamera.json`).
## `plates` takes the pictures of the places beside their concepts (`plates=main` the main ones).
## In place of a land: `gear` tries what Wren wears and carries, `creatures` the creatures on a
## bare floor, `sentina` walks the dungeon (`sentina <out> camera` with the eye on the camera).
## `all <out> gather=<folder>,<folder>` makes one list out of all the reports.
## `selfcheck` tries the playtester itself on defects made on purpose.
## Exit code 0 when the round is complete, 1 when it could not be done: defects are observations.
extends Node

const Stage := preload("res://tools/godot/playtester/stage.gd")
const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")
const Track := preload("res://tools/godot/playtester/track.gd")
const ErrorEar := preload("res://tools/godot/playtester/error_ear.gd")
const HeroDriver := preload("res://tools/godot/playtester/hero_driver.gd")
const LandSurvey := preload("res://tools/godot/playtester/land_survey.gd")
const ReportWriter := preload("res://tools/godot/playtester/report_writer.gd")
const FrameMeter := preload("res://tools/godot/playtester/frame_meter.gd")
const SelfCheck := preload("res://tools/godot/playtester/self_check.gd")
const Photographer := preload("res://tools/godot/playtester/photographer.gd")
const RoomSurvey := preload("res://tools/godot/playtester/room_survey.gd")
const UseSurvey := preload("res://tools/godot/playtester/use_survey.gd")
const CreatureSurvey := preload("res://tools/godot/playtester/creature_survey.gd")
const GearSurvey := preload("res://tools/godot/playtester/gear_survey.gd")
const DungeonSurvey := preload("res://tools/godot/playtester/dungeon_survey.gd")
const CameraTour := preload("res://tools/godot/playtester/camera_tour.gd")
const CameraDungeon := preload("res://tools/godot/playtester/camera_dungeon.gd")
const PlateShots := preload("res://tools/godot/playtester/plate_shots.gd")
const MasterList := preload("res://tools/godot/playtester/master_list.gd")

const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "floe", "narrows", "scrivenhold"
]
## What is checked without a land.
const BENCHES: Array[String] = ["gear", "creatures", "sentina"]
const FIRST_FRAMES := 10
const SENTINA := "res://src/levels/sentina/sentina_graybox.tscn"
const CHECKS: Array[String] = ["rooms", "uses", "creatures", "camera"]
## Kinds of path that nobody walks: the boat.
const NOT_WALKED: Array[String] = ["punt"]
## Off the paths she explores this far from them (m).
const OFF_ROAD := 45.0
const GRID := 25.0
## Said only without a graphics card, by the engine's stand-in for it: not a defect of the game.
const BLIND_NOISE: Array[String] = ["Multimesh that is a different size"]
const LIMIT_MINUTES := 180.0
const OWN_FOLDER := "tools/godot/playtester/"
## Said of every model whose texture was imported anew: one line for all of them.
const STALE_UID := "invalid UID"
const SAVE_FOLDER := "user://playtester"

var _book := FindingBook.new()
var _ear := ErrorEar.new()
var _world: StillmereWorld
var _driver: HeroDriver
var _facts: Array = []
var _limit := LIMIT_MINUTES


func _ready() -> void:
	var words := OS.get_cmdline_user_args()
	if words.size() > 1 and words[0] == "all":
		get_tree().quit(MasterList.write(words[1], _word(words, "gather", "").split(",")))
		return
	if words.size() < 2 or not (LANDS + BENCHES).has(words[0]):
		printerr("usage: -- <%s> <out folder> [word...]" % "|".join(LANDS + BENCHES))
		get_tree().quit(1)
		return
	if _word(words, "merge", "") != "":
		get_tree().quit(ReportWriter.merge(words[1], _word(words, "merge", "").split(",")))
		return
	OS.add_logger(_ear)
	_limit = float(_word(words, "limit", str(LIMIT_MINUTES)))
	Stage.prepare(get_window(), _word(words, "size", ""))
	DirAccess.make_dir_recursive_absolute(words[1])
	# Never the player's own save.
	GameSession.save_service = SaveService.new(SAVE_FOLDER)
	if BENCHES.has(words[0]):
		# The root takes no new children until this scene is ready.
		await get_tree().process_frame
		var done := await _test_bench(words)
		OS.remove_logger(_ear)
		get_tree().quit(done)
		return
	var checks := _word(words, "check", "").split(",", false)
	for check in checks:
		if not CHECKS.has(check):
			printerr("playtester: no check %s, only %s" % [check, ", ".join(CHECKS)])
			get_tree().quit(1)
			return
	await _open_land(words[0], checks)
	if _world.player == null:
		printerr("playtester: %s has no player" % words[0])
		get_tree().quit(1)
		return
	var source := _word(words, "from", "")
	var code := 0
	if words.has("selfcheck"):
		code = await _check_itself()
	elif not checks.is_empty():
		code = await _run_checks(words, checks)
	elif words.has("plates") or words.has("plates=main"):
		code = await _shoot_plates(_world, words)
	elif source != "":
		code = await _photograph_report(source, words)
	else:
		code = await _test_land(words)
	OS.remove_logger(_ear)
	get_tree().quit(code)


func _process(_delta: float) -> void:
	if Time.get_ticks_msec() > _limit * 60000.0:
		printerr("playtester: out of time")
		get_tree().quit(1)
	for line in _ear.take():
		var said: String = line["text"]
		if (
			_is_blind()
			and BLIND_NOISE.any(func(noise: String) -> bool: return said.contains(noise))
		):
			continue
		# A slip of the playtester is not a defect of the game: it goes in the log, not in the list.
		if String(line["from"]).contains(OWN_FOLDER):
			printerr("PLAYTESTER ERROR: %s, %s" % [said, line["from"]])
			continue
		var at := Vector3.ZERO
		var place := "all'avvio della terra"
		if _driver != null:
			at = _driver.position()
			place = "durante: %s" % _driver.label
		_book.add(
			"avviso nel registro" if line["warning"] else "errore nel registro",
			FindingBook.Severity.MINOR if line["warning"] else FindingBook.Severity.SERIOUS,
			at,
			_same_words(said),
			"%s, da %s, %s." % [said.strip_edges(), line["from"], place],
			{},
			true
		)


## An error without its numbers: the same one from two nodes is one line of the report.
static func _same_words(text: String) -> String:
	if text.contains(STALE_UID):
		return STALE_UID
	return RegEx.create_from_string("-?\\d+").sub(text, "", true)


func _open_land(land: String, checks: PackedStringArray) -> void:
	# Minutes for each picture on a software card: nothing is drawn before the first photo.
	RenderingServer.render_loop_enabled = not Photographer.is_software()
	if Photographer.is_software():
		PipelineWarmup.set_process(false)
	_world = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
	_world.show_poi_labels = false
	add_child(_world)
	await get_tree().process_frame
	_close_first_screen()
	# One light for the whole round: two rounds can be compared, and the photos are not at night.
	for cycle: DayNightCycle in _world.find_children("*", "DayNightCycle", true, false):
		cycle.day_minutes = 0.0
	# The ring of the leshy carries Wren away until his quest is done.
	GameSession.story.leshy_path_open = true
	if checks.has("creatures"):
		_facts.append(["Creature della terra", str(await _watch_creatures())])
	# Nobody to fight and no scene to watch: they would take Wren away from her round.
	var gone: Array[String] = ["creature_placeholder", "creature_spawn"]
	if not checks.has("uses"):
		gone.append("scene_trigger")
	for group in gone:
		for node in get_tree().get_nodes_in_group(group):
			node.queue_free()
	for i in 5:
		await get_tree().physics_frame


## The comfort screen of a first launch pauses the game and covers the view.
func _close_first_screen() -> void:
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false


func _watch_creatures() -> int:
	return (await CreatureSurvey.new(get_tree(), _book).run_land(_world)).size()


## The checks of an open land that need no walk along its paths.
func _run_checks(words: PackedStringArray, checks: PackedStringArray) -> int:
	if checks.has("uses"):
		_tell("Oggetti usabili", await UseSurvey.new(_world, _book).run())
	if checks.has("rooms"):
		_tell("Interni", await RoomSurvey.new(_world, _book).run(PackedStringArray()))
	if checks.has("camera"):
		await _watch_camera(words)
	_write_facts(words)
	return 0


## The whole land played with the eye on the camera, with its numbers in a file of their own.
func _watch_camera(words: PackedStringArray) -> void:
	var parts := _word(words, "camera", ",".join(CameraTour.PARTS)).split(",", false)
	var part := _word(words, "part", "1/1")
	var share: Array[int] = [int(part.get_slice("/", 0)), int(part.get_slice("/", 1))]
	var tour := CameraTour.new(_world, _book)
	tour.only_rooms = _word(words, "rooms", "").split(",", false)
	var began := Time.get_ticks_msec()
	var totals := await tour.run(_ways(_word(words, "paths", "")), parts, share)
	print("camera round: %.0f s" % _since(began))
	_write_camera(words, totals, tour.meter.worst)


func _watch_dungeon(words: PackedStringArray) -> void:
	var dungeon := CameraDungeon.new(get_tree(), _book)
	var totals := await dungeon.run()
	_write_camera(words, totals, [])
	_write_facts(words)


func _write_camera(words: PackedStringArray, totals: Dictionary, worst: Array) -> void:
	for phase: String in totals:
		_tell("Telecamera, %s" % phase, totals[phase])
	var file := FileAccess.open(words[1].path_join("telecamera.json"), FileAccess.WRITE)
	if file == null:
		printerr("playtester: cannot write in ", words[1])
		return
	file.store_string(JSON.stringify({"totals": totals, "worst": worst}, "\t"))
	file.close()


## What is checked on its own: Wren's things, the creatures on a bare floor, the dungeon.
func _test_bench(words: PackedStringArray) -> int:
	if words.has("plates") or words.has("plates=main"):
		if words[0] != "sentina":
			printerr("playtester: no plates of ", words[0])
			return 1
		var dungeon: Node3D = load(SENTINA).instantiate()
		add_child(dungeon)
		# The first frames open the comfort screen and light the rooms.
		for i in FIRST_FRAMES:
			await get_tree().process_frame
		_close_first_screen()
		return await _shoot_plates(dungeon, words)
	RenderingServer.render_loop_enabled = not Photographer.is_software()
	match words[0]:
		"gear":
			_tell("Controllati", await GearSurvey.new(get_tree(), _book).run())
		"creatures":
			var seen := await CreatureSurvey.new(get_tree(), _book).run_bench()
			_facts.append(["Creature provate", ", ".join(seen.keys())])
			RoomSurvey.report_unused(_book)
		"sentina":
			if words.has("camera"):
				await _watch_dungeon(words)
				return 0
			_tell("Percorso", await DungeonSurvey.new(get_tree(), _book).run())
	_write_facts(words)
	return 0


## The numbers of a check, in one line of the report.
func _tell(what: String, totals: Dictionary) -> void:
	_facts.append([what, JSON.stringify(totals).replace('"', "").trim_prefix("{").trim_suffix("}")])


func _write_facts(words: PackedStringArray) -> void:
	_process(0.0)
	var run := {
		"land": words[0],
		"totals": {},
		"facts": _facts,
		"paths": {},
		"findings": _book.ranked(),
	}
	ReportWriter.write(words[1], run)
	print("playtester %s: %s" % [words[0], ReportWriter.headline(run)])


## Every place beside its concept, on one page for the land.
func _shoot_plates(world: Node3D, words: PackedStringArray) -> int:
	if _is_blind():
		printerr("playtester: the plates need a renderer")
		return 1
	var plates := PlateShots.load_plates(words[0], words.has("plates=main"))
	var pairs := await PlateShots.new(world).shoot(words[1], plates)
	var page := FileAccess.open(words[1].path_join("tavole.html"), FileAccess.WRITE)
	if page == null:
		printerr("playtester: cannot write in ", words[1])
		return 1
	page.store_string(PlateShots.to_html(pairs))
	page.close()
	return 0


func _test_land(words: PackedStringArray) -> int:
	var began := Time.get_ticks_msec()
	var asked := _word(words, "paths", "")
	var ways := _ways(asked)
	for path in asked.split(",", false):
		if not ways.has(path):
			printerr("playtester: no path %s here, only %s" % [path, ", ".join(_ways("").keys())])
			return 1
	var tracks: Array = ways.values().map(
		func(way: Dictionary) -> Track: return Track.new(way["line"])
	)
	var index := VisualIndex.new()
	index.build(_world, [_world.player, _world.terrain])
	print("things to see: %d, %.1f s" % [index.things.size(), _since(began)])
	if not words.has("nosurvey"):
		LandSurvey.new(_world, _book, index, tracks).run()
		print("survey done, %.1f s" % _since(began))
	_driver = HeroDriver.new(_world, _book, index)
	var meter: FrameMeter = null
	if not _is_blind():
		meter = FrameMeter.new()
		meter.watch_picture = words.has("flashes")
		meter.folder = words[1]
		add_child(meter)
		_driver.interrupted.connect(meter.skip)
	var metres := 0.0
	for way_name: String in ways:
		if words.has("nopaths"):
			break
		var way: Dictionary = ways[way_name]
		var line: PackedVector2Array = way["line"]
		await _driver.follow(way_name, line, way["height"])
		line = line.duplicate()
		line.reverse()
		await _driver.follow("%s (ritorno)" % way_name, line, way["height"])
		print("walked %s, %d findings, %.1f s" % [way_name, _book.findings.size(), _since(began)])
	metres = _driver.walked
	# Half a round is already worth reading, if the other half takes long.
	_write(words, ways, index, began, metres, null)
	if meter != null:
		meter.skip()
	var grid := float(_word(words, "grid", str(GRID)))
	if grid > 0.0:
		await _off_road(tracks, grid, _word(words, "part", "1/1"))
		print("off road done, %.1f s" % _since(began))
	await _write(words, ways, index, began, metres, meter, true)
	return 0


## The report of what was found so far; with `meter` the round is over, and the photos come too.
func _write(
	words: PackedStringArray,
	ways: Dictionary,
	index: VisualIndex,
	began: int,
	metres: float,
	meter: FrameMeter,
	whole := false
) -> void:
	_process(0.0)
	var walked := [] if words.has("nopaths") else ways.keys()
	var totals := {
		"paths": walked,
		"path_km": metres / 1000.0,
		"off_km": (_driver.walked - metres) / 1000.0,
		"objects": 0 if words.has("nosurvey") else index.things.size(),
		"unseen": 0 if words.has("nosurvey") else index.unseen,
		"play_minutes": _driver.ticks / 3600.0,
		"minutes": _since(began) / 60.0,
	}
	_facts = [["Scheda grafica", _card()]]
	if not whole:
		_facts.append(["Stato", "GIRO A METÀ: si è interrotto prima della fine"])
	if meter != null:
		_facts.append_array(meter.facts())
		meter.report(_book)
		meter.free()
	var run := {
		"land": words[0],
		"totals": totals,
		"facts": _facts,
		"paths": _lines(ways),
		"findings": _book.ranked(),
	}
	if meter != null:
		# The photos come last: whatever happens to them, the numbers are safe.
		ReportWriter.write(words[1], run)
		await Photographer.new(_world).shoot(
			run["findings"], words[1], int(_word(words, "photos", "60"))
		)
	ReportWriter.write(words[1], run)
	print("playtester %s: %s" % [words[0], ReportWriter.headline(run)])


## The first 40 m of the first path are the test bench.
func _check_itself() -> int:
	var way: Dictionary = _ways("").values()[0]
	var track := Track.new(way["line"])
	var bench := PackedVector2Array()
	for metre in range(10, 51, 2):
		bench.append(track.at(metre))
	var failed: PackedStringArray = await SelfCheck.new(_world).run(bench, way["height"])
	for line in failed:
		printerr("SELF CHECK: ", line)
	print("playtester self check: ", "OK" if failed.is_empty() else "FAILED")
	return 0 if failed.is_empty() else 1


## Second round, with a renderer: photos of the defects of a report made without one.
func _photograph_report(source: String, words: PackedStringArray) -> int:
	var run: Variant = JSON.parse_string(FileAccess.get_file_as_string(source))
	if not run is Dictionary:
		printerr("playtester: no report in ", source)
		return 1
	await Photographer.new(_world).shoot(
		run["findings"], words[1], int(_word(words, "photos", "60"))
	)
	ReportWriter.write(words[1], run)
	return 0


## The paths of the land as {name: {line, height}}: the height is that of the built way, so a
## deck or a pier counts as floor.
func _ways(only: String) -> Dictionary:
	var out := {}
	var wanted := only.split(",", false)
	for node in _world.get_node("Paths").get_children():
		var path := node as Path3D
		if path == null or NOT_WALKED.has(path.get_meta("kind", "")):
			continue
		if not wanted.is_empty() and not wanted.has(String(path.name)):
			continue
		var line := PackedVector2Array()
		var spots := PackedVector3Array()
		for i in path.curve.point_count:
			var spot := path.curve.get_point_position(i)
			spots.append(spot)
			line.append(Vector2(spot.x, spot.z))
		if line.size() > 1:
			out[String(path.name)] = {"line": line, "height": _height_along.bind(spots)}
	return out


static func _height_along(at: Vector2, spots: PackedVector3Array) -> float:
	var gap := INF
	var height := NAN
	for i in range(1, spots.size()):
		var a := Vector2(spots[i - 1].x, spots[i - 1].z)
		var b := Vector2(spots[i].x, spots[i].z)
		var foot := Geometry2D.get_closest_point_to_segment(at, a, b)
		if foot.distance_to(at) < gap:
			gap = foot.distance_to(at)
			height = lerpf(
				spots[i - 1].y, spots[i].y, a.distance_to(foot) / maxf(a.distance_to(b), 0.01)
			)
	return height


## Open ground around the paths, in rows walked back and forth, then the edges of the land.
func _off_road(tracks: Array, grid: float, part: String) -> void:
	var half := _world.layout.terrain_size() * 0.5 - 8.0
	var spots := PackedVector2Array()
	var row := 0
	var z := -half
	while z <= half:
		var line: Array[Vector2] = []
		var x := -half
		while x <= half:
			var spot := Vector2(x, z)
			if tracks.any(func(t: Track) -> bool: return t.distance_to(spot) < OFF_ROAD):
				line.append(spot)
			x += grid
		if row % 2 == 1:
			line.reverse()
		spots.append_array(PackedVector2Array(line))
		row += 1
		z += grid
	var shares := int(part.get_slice("/", 1))
	var share := int(part.get_slice("/", 0)) - 1
	var each := ceili(float(spots.size()) / shares)
	spots = spots.slice(share * each, (share + 1) * each)
	print("off road: %d spots" % spots.size())
	if spots.size() > 1:
		await _driver.wander(spots)
	for side: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		await _driver.leave_land(side * half, side)


func _lines(ways: Dictionary) -> Dictionary:
	var out := {}
	for way_name: String in ways:
		out[way_name] = Array(ways[way_name]["line"]).map(
			func(p: Vector2) -> Array: return [snappedf(p.x, 0.1), snappedf(p.y, 0.1)]
		)
	return out


func _word(words: PackedStringArray, key: String, fallback: String) -> String:
	for word in words:
		if word.begins_with(key + "="):
			return word.trim_prefix(key + "=")
	return fallback


func _is_blind() -> bool:
	return DisplayServer.get_name() == "headless"


func _card() -> String:
	return "nessuna (solo percorsi)" if _is_blind() else RenderingServer.get_video_adapter_name()


func _since(began: int) -> float:
	return (Time.get_ticks_msec() - began) / 1000.0
