## Finds what makes a land stutter while Wren runs through it. Wren herself follows the paths of
## the layout with her own controller, weapons and HUD; each frame is timed, and the work of every
## script is timed on its own, so a slow frame comes with the name of who caused it.
##
## Usage (a window on the real card; `--headless` times the scripts alone):
##   godot --path . --resolution 2560x1440 --disable-vsync res://tools/godot/hitch_hunt.tscn -- \
##     <land> <out.json> <path>[:<from metre>[:<to metre>]] [more paths] [words]
## Words: `walk` walks instead of running; `whole` leaves the scripts to the engine (no names, and
## none of the cost of taking the time); `slow=<ms>` is the frame worth a line (20 if absent);
## `warm=<frames>` left to the land to settle; `hour=<0-24>`; `seconds=<s>` stops each path
## earlier; `label=<text>` goes in the report.
## The report also names the paints that came after the loading: PaintWarmup never saw them, and the
## card prepares their programs in the middle of the walk. This works without a card too.
## The report has mean, p95, p99 and worst frame, video memory, the slow frames one by one and the
## scripts by their worst single frame.
extends Node

const SLOW := 20.0
## Frames left to the land to finish loading, and those left to a new place after a jump.
const WARMUP := 240
const SETTLE := 120
## Wren turns to the next point of the path when she is this near to it (m).
const NEAR := 1.2
const LOOK_AHEAD := 3.0
## Not a metre in this many frames: she is stuck and is put further along.
const PATIENCE := 120
## A script that took less than this in a slow frame is not named (ms).
const WORTH := 0.3

var _world: StillmereWorld
var _words: Dictionary[String, String] = {}
## Who is timed here instead of being called by the engine: node -> name for the report.
var _drawn: Dictionary[Node, String] = {}
var _ticked: Dictionary[Node, String] = {}
var _new_nodes: Array[Node] = []
## What each script took since the last frame (ms), and its worst over the round.
var _now: Dictionary[String, float] = {}
var _worst: Dictionary[String, float] = {}
var _total: Dictionary[String, float] = {}
var _frames := 0
## Tells the kinds of paint apart, those already there and those that came later.
var _paints := PaintWarmup.new()
var _known: Dictionary[String, bool] = {}
var _late: Array[String] = []
var _just_added: Array[Node] = []


func _ready() -> void:
	# After everyone else, so that the order of the calls stays that of the engine.
	process_priority = 1000
	process_physics_priority = 1000
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	var paths := PackedStringArray()
	for word in args.slice(2):
		var key := word.get_slice("=", 0)
		if "=" in word or key in ["walk", "whole"]:
			_words[key] = word.get_slice("=", 1) if "=" in word else ""
		else:
			paths.append(word)
	if paths.is_empty():
		printerr("usage: -- <land> <out.json> <path>[:<from>[:<to>]] [words]")
		get_tree().quit(1)
		return
	seed(1)
	_world = load("res://src/levels/%s/%s_world.tscn" % [args[0], args[0]]).instantiate()
	_world.show_poi_labels = false
	add_child(_world)
	await get_tree().process_frame
	# The moment when PaintWarmup looks at the land.
	_look_at_paints(get_tree().root.find_children("*", "GeometryInstance3D", true, false))
	_late.clear()
	get_tree().node_added.connect(_just_added.append)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	await _wait(int(_words.get("warm", str(WARMUP))))
	if _words.has("hour"):
		(_world.get_node("DayNightCycle") as DayNightCycle).time_of_day = float(_words["hour"])
	if not _words.has("whole"):
		get_tree().node_added.connect(_new_nodes.append)
		_new_nodes.append_array(get_tree().root.find_children("*", "", true, false))
	var report := {
		"land": args[0],
		"label": _words.get("label", ""),
		"card": RenderingServer.get_video_adapter_name(),
		"size": str(get_viewport().get_visible_rect().size),
		"paths": {},
	}
	for path in paths:
		report["paths"][path] = await _run(path)
	report["video_mb"] = roundi(
		Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0
	)
	report["late_paints"] = _late
	report["scripts"] = _scripts()
	_paints.free()
	var file := FileAccess.open(args[1], FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t", false))
	file.close()
	print("written ", args[1])
	# The teardown of a land is slow, and there is nothing left to save.
	OS.kill(OS.get_process_id())


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


## Notes the nodes with a paint not met before.
func _look_at_paints(nodes: Array[Node]) -> void:
	for node: Variant in nodes:
		if not is_instance_valid(node) or not node is GeometryInstance3D:
			continue
		var key: String = _paints.key_of(node) if LevelBlend.mesh_of(node) != null else node.get_class()
		if key != "" and not _known.has(key):
			_known[key] = true
			_late.append("frame %d: %s" % [_frames, node.get_path()])


func _process(delta: float) -> void:
	_look_at_paints(_just_added)
	_just_added.clear()
	_adopt()
	_call_all(_drawn, &"_process", &"is_processing", &"set_process", delta)


func _physics_process(delta: float) -> void:
	_call_all(_ticked, &"_physics_process", &"is_physics_processing", &"set_physics_process", delta)


## Takes over the scripts that work at every frame.
func _adopt() -> void:
	for node: Variant in _new_nodes:
		if not is_instance_valid(node) or node == self or node.get_script() == null:
			continue
		if (node as Node).is_processing() and node.has_method(&"_process"):
			_drawn[node] = _title(node)
			node.set_process(false)
		if (node as Node).is_physics_processing() and node.has_method(&"_physics_process"):
			_ticked[node] = _title(node)
			node.set_physics_process(false)
	_new_nodes.clear()


static func _title(node: Node) -> String:
	return (node.get_script() as Script).resource_path.get_file().get_basename()


func _call_all(
	who: Dictionary[Node, String],
	what: StringName,
	is_on: StringName,
	set_on: StringName,
	delta: float
) -> void:
	for node: Variant in who.keys():
		if not is_instance_valid(node):
			who.erase(node)
			continue
		if not node.is_inside_tree() or not node.can_process():
			continue
		# On during its own work: a script that switches itself off is let go.
		node.call(set_on, true)
		var from := Time.get_ticks_usec()
		node.call(what, delta)
		var took := (Time.get_ticks_usec() - from) / 1000.0
		var title := who[node] + (":tick" if what == &"_physics_process" else "")
		_now[title] = _now.get(title, 0.0) + took
		if not is_instance_valid(node):
			who.erase(node)
		elif not node.call(is_on):
			who.erase(node)
			_new_nodes.append(node)
		else:
			node.call(set_on, false)


## Runs along one path and times every frame.
func _run(words: String) -> Dictionary:
	var parts := words.split(":")
	var line := StillmereLevels.path_points(_world.layout.paths()[parts[0]])
	var along := float(parts[1]) if parts.size() > 1 else 0.0
	var end := float(parts[2]) if parts.size() > 2 else _length(line)
	var wren := _world.player as Player
	_put(wren, line, along)
	await _wait(mini(SETTLE, int(_words.get("warm", str(SETTLE)))))
	var left := float(_words.get("seconds", "600"))
	Input.action_press(&"move_forward")
	if not _words.has("walk"):
		Input.action_press(&"sprint")
	var times := PackedFloat32Array()
	var slow: Array[Dictionary] = []
	var was := _counts()
	var stuck := 0
	var from := along
	_now.clear()
	var last := Time.get_ticks_usec()
	while along < end and left > 0.0:
		var here := Vector2(wren.global_position.x, wren.global_position.z)
		while along < end and here.distance_to(_spot(line, along)) < NEAR:
			along += 0.5
			stuck = 0
		stuck += 1
		if stuck > PATIENCE:
			along += LOOK_AHEAD
			_put(wren, line, along)
			stuck = 0
			await _wait(SETTLE)
			last = Time.get_ticks_usec()
			was = _counts()
			_now.clear()
		var to := _spot(line, along + 0.5) - here
		wren.camera_rig.yaw = MovementMath.yaw_of(Vector3(to.x, 0.0, to.y))
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		var wall := (now - last) / 1000.0
		last = now
		left -= get_process_delta_time()
		times.append(wall)
		_frames += 1
		var counts := _counts()
		for title in _now:
			_worst[title] = maxf(_worst.get(title, 0.0), _now[title])
			_total[title] = _total.get(title, 0.0) + _now[title]
		if wall > float(_words.get("slow", str(SLOW))):
			slow.append(_slow_frame(times.size(), here, wall, counts, was))
		_now.clear()
		was = counts
	Input.action_release(&"move_forward")
	Input.action_release(&"sprint")
	var sum := _summary(times)
	sum["metres"] = snappedf(along - from, 0.1)
	sum["slow"] = slow
	print(words, " ", _summary(times), " slow frames: ", slow.size())
	return sum


func _slow_frame(
	frame: int, at: Vector2, wall: float, counts: Array[int], was: Array[int]
) -> Dictionary:
	var rid := get_viewport().get_viewport_rid()
	var names := {}
	for title in _now:
		if _now[title] >= WORTH:
			names[title] = snappedf(_now[title], 0.01)
	return {
		"frame": frame,
		"at": [snappedf(at.x, 0.1), snappedf(at.y, 0.1)],
		"ms": snappedf(wall, 0.01),
		"scripts": names,
		# The card answers for a frame some frames old.
		"card_ms": snappedf(RenderingServer.viewport_get_measured_render_time_gpu(rid), 0.01),
		"draw_cpu_ms": snappedf(RenderingServer.viewport_get_measured_render_time_cpu(rid), 0.01),
		"setup_cpu_ms": snappedf(RenderingServer.get_frame_setup_time_cpu(), 0.01),
		"pipelines": counts[0] - was[0],
		"nodes": counts[1] - was[1],
		"resources": counts[2] - was[2],
		"video_kb": (counts[3] - was[3]) / 1024,
	}


static func _counts() -> Array[int]:
	var pipelines := 0
	for monitor: int in [
		Performance.PIPELINE_COMPILATIONS_CANVAS,
		Performance.PIPELINE_COMPILATIONS_MESH,
		Performance.PIPELINE_COMPILATIONS_SURFACE,
		Performance.PIPELINE_COMPILATIONS_DRAW,
		Performance.PIPELINE_COMPILATIONS_SPECIALIZATION,
	]:
		pipelines += int(Performance.get_monitor(monitor))
	return [
		pipelines,
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)),
		int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)),
	]


## Each script by its worst frame, with its mean (ms).
func _scripts() -> Dictionary:
	var frames := maxi(_frames, 1)
	var names := _worst.keys()
	names.sort_custom(func(a: String, b: String) -> bool: return _worst[a] > _worst[b])
	var out := {}
	for title: String in names.slice(0, 25):
		out[title] = {
			"worst": snappedf(_worst[title], 0.01), "mean": snappedf(_total[title] / frames, 0.001)
		}
	return out


func _put(wren: Player, line: PackedVector2Array, metre: float) -> void:
	var at := _spot(line, metre)
	wren.global_position = Vector3(at.x, _world.height_at(at.x, at.y) + 1.0, at.y)
	wren.velocity = Vector3.ZERO
	wren.reset_physics_interpolation()
	wren.camera_rig.snap()


static func _length(line: PackedVector2Array) -> float:
	var sum := 0.0
	for i in line.size() - 1:
		sum += line[i].distance_to(line[i + 1])
	return sum


static func _spot(line: PackedVector2Array, metre: float) -> Vector2:
	var left := metre
	for i in line.size() - 1:
		var length := line[i].distance_to(line[i + 1])
		if left <= length:
			return line[i].lerp(line[i + 1], left / maxf(length, 0.001))
		left -= length
	return line[-1]


func _summary(times: PackedFloat32Array) -> Dictionary:
	var sorted := times.duplicate()
	sorted.sort()
	var sum := 0.0
	for value in sorted:
		sum += value
	var last := sorted.size() - 1
	return {
		"frames": times.size(),
		"mean_ms": snappedf(sum / maxi(times.size(), 1), 0.01),
		"p95_ms": snappedf(sorted[int(last * 0.95)], 0.01),
		"p99_ms": snappedf(sorted[int(last * 0.99)], 0.01),
		"worst_ms": snappedf(sorted[-1], 0.01),
	}
