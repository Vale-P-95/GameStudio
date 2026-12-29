## How even the frames come while Wren goes along the routes of the harbour: the averages of the
## still views of harbour_cost hide the jerks.
##
## Usage:
##   godot --path . --disable-vsync res://tools/godot/harbour_walk.tscn -- <folder> [WxH]
##   [narrows_noon|narrows_dusk] [limite=30] [vsync]
## With `limite=` the frames are held to so many a second, as the option of the game does; with
## `vsync` they also wait for the screen, as in the game.
## Every route is walked twice, at her walking speed counted per frame, so that two runs draw the
## same pictures: the first time may pay for paints not yet ready, the second may not.
## She is put down frame by frame, without her physics: what is timed is the drawing.
## It writes cammino.json and cammino.md into <folder>.
extends "res://tools/godot/harbour_cost.gd"

## Metres a frame: 4.5 m/s at 60 frames a second.
const STEP_M := 0.075
const PASSES: Array[String] = ["primo", "secondo"]
## The budgets of a frame at 60 and at 30 frames a second (ms).
const BUDGET_60 := 16.7
const BUDGET_30 := 33.3
## A frame this many times the median one is a jerk.
const JERK := 2.0
const WORST_KEPT := 5

var _walks: Array[Dictionary] = []


func _ready() -> void:
	_began = Time.get_ticks_msec()
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	_folder = args[0] if args.size() > 0 else "user://harbour_walk"
	var every := NarrowsPorto.LIGHTS.keys()
	var asked := every.filter(func(light: String) -> bool: return args.has(light))
	_lights.assign(every if asked.is_empty() else asked)
	var size := FULL_SIZE
	if args.size() > 1 and args[1].contains("x"):
		var sides := args[1].split("x")
		size = Vector2i(int(sides[0]), int(sides[1]))
	DirAccess.make_dir_recursive_absolute(_folder)
	_software = RenderingServer.get_video_adapter_name().contains("llvmpipe")
	if not await _fill_screen(size):
		get_tree().quit(1)
		return
	await _open_level()
	for arg in args:
		if arg.begins_with("limite="):
			Engine.max_fps = int(arg.trim_prefix("limite="))
	if args.has("vsync"):
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED)
	var routes: Dictionary = _level.data["percorsi"]
	for light: String in _lights:
		if _level.current_preset != light:
			_level.show_light(light)
		for title: String in routes:
			# Without a graphics card a few frames prove that it runs.
			var places := places_along(routes[title], 4.0 if _software else STEP_M)
			for turn in PASSES:
				await _walk(light, title, turn, places)
				_write_walks()
			if _software:
				break
	print("HARBOUR|END|%.0f s" % _spent())
	get_tree().quit(0 if _faults.is_empty() and not _walks.is_empty() else 1)


## Places every `step` metres along a route: x and z, the height to look for the ground from, and
## the heading (radians) in w.
static func places_along(route: Dictionary, step: float) -> Array[Vector4]:
	var points: Array = route["punti"]
	var length := 0.0
	for i in range(1, points.size()):
		length += _flat(points[i]).distance_to(_flat(points[i - 1]))
	var from := float(points[0][1])
	var climb := float(route["arrivo"]) - from
	var places: Array[Vector4] = []
	var walked := 0.0
	var next := 0.0
	for i in range(1, points.size()):
		var start := _flat(points[i - 1])
		var way := _flat(points[i]) - start
		var yaw := atan2(-way.x, -way.y)
		while next <= walked + way.length():
			var at := start + way * (next - walked) / maxf(way.length(), 0.001)
			places.append(Vector4(at.x, from + climb * next / maxf(length, 0.001), at.y, yaw))
			next += step
		walked += way.length()
	return places


## The figures of a list of frame times (ms).
static func stats(times: Array[float]) -> Dictionary:
	if times.is_empty():
		return {}
	var ordered := times.duplicate()
	ordered.sort()
	var median: float = ordered[_rank(ordered.size(), 0.5)]
	var total := 0.0
	for one in times:
		total += one
	return {
		"fotogrammi": times.size(),
		"medio_ms": total / times.size(),
		"p50_ms": median,
		"p95_ms": ordered[_rank(ordered.size(), 0.95)],
		"p99_ms": ordered[_rank(ordered.size(), 0.99)],
		"massimo_ms": ordered[-1],
		"oltre_16_7": times.filter(func(t: float) -> bool: return t > BUDGET_60).size(),
		"oltre_33_3": times.filter(func(t: float) -> bool: return t > BUDGET_30).size(),
		"scatti": times.filter(func(t: float) -> bool: return t > median * JERK).size(),
	}


## Nearest rank: the smallest value with at least `share` of the list at or below it.
static func _rank(count: int, share: float) -> int:
	return clampi(ceili(count * share) - 1, 0, count - 1)


func _walk(light: String, title: String, turn: String, places: Array[Vector4]) -> void:
	await CardRest.rest(get_tree())
	_eye.make_current()
	var spots: Array[Vector3] = []
	var yaws: Array[float] = []
	for place in places:
		var ground := _ground_under(place)
		if ground != Vector3.INF:
			spots.append(ground)
			yaws.append(place.w)
	if spots.is_empty():
		_fail("%s: nessun punto con terra sotto" % title)
		return
	_level.call(&"_put", spots[0], yaws[0])
	await _frames(2 if _software else WARM_UP)
	var times: Array[float] = []
	var slow: Array[Dictionary] = []
	var last := Time.get_ticks_usec()
	for i in spots.size():
		_level.call(&"_put", spots[i], yaws[i])
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		var spent := (now - last) / 1000.0
		last = now
		times.append(spent)
		slow.append({"ms": spent, "x": spots[i].x, "z": spots[i].z})
	slow.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["ms"] > b["ms"])
	var card := CardRest.now()
	var row := {"luce": light, "percorso": title, "passaggio": turn}
	row.merge(stats(times))
	row["memoria_mb"] = Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / MB
	row["gradi"] = card.get("gradi", 0.0)
	row["mhz"] = card.get("mhz", 0.0)
	row["peggiori"] = slow.slice(0, WORST_KEPT)
	_walks.append(row)


func _write_walks() -> void:
	var size := "%d × %d" % [_size.x, _size.y]
	var lines: Array[String] = [
		"# Regolarità camminando nel porto a " + size,
		"",
		_machine(),
		"",
		(
			"| Luce | Percorso | Passaggio | Fotogrammi | Medio | p95 | p99 |"
			+ " Massimo | Oltre 16,7 | Oltre 33,3 | Scatti |"
		),
		"|---|---|---|---|---|---|---|---|---|---|---|",
	]
	for row in _walks:
		(
			lines
			. append(
				(
					"| %s | %s | %s | %d | %.2f | %.2f | %.2f | %.2f | %d | %d | %d |"
					% [
						NarrowsPorto.LIGHTS[row["luce"]],
						row["percorso"],
						row["passaggio"],
						row["fotogrammi"],
						row["medio_ms"],
						row["p95_ms"],
						row["p99_ms"],
						row["massimo_ms"],
						row["oltre_16_7"],
						row["oltre_33_3"],
						row["scatti"],
					]
				)
			)
		)
	_save("cammino.md", "\n".join(lines) + "\n")
	var all := {"macchina": _machine(), "errori": _faults, "misura": size, "percorsi": _walks}
	_save("cammino.json", JSON.stringify(all, "  "))
