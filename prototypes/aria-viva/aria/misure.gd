# PROTOTYPE - NOT FOR PRODUCTION
## What the effect costs: reads of textures counted by the shaders themselves, and the time of each
## pass in software drawing (it says which way is faster, not how fast a card is).
## Reads are brought to QHD: each point costs the same, only their number grows.
## ./scatto.sh aria/misure.gd -- letture [views] [q=0,1,2] [no_fog] [moto]
## ./scatto.sh aria/misure.gd -- tempo [views] [q=0,1,2] [no_fog] [moto]
## `moto`: the camera walks as in moto.gd, or else it stands still.
extends SceneTree

const Scena := preload("scena.gd")
const Kit := preload("gpu_kit.gd")
const WARM := 20
const TIMED := 24
const QHD := 2560.0 * 1440.0
## Passes with the same work at every size.
const FIXED: Array[String] = ["blocks", "roof"]

var _walker: Camera3D


func _initialize() -> void:
	var words := OS.get_cmdline_user_args()
	var views := PackedStringArray()
	var levels := PackedStringArray(["0", "1", "2"])
	for word in words:
		if Scena.WEATHER.has(word):
			views.append(word)
		elif word.begins_with("q="):
			levels = word.trim_prefix("q=").split(",")
	if views.is_empty():
		views = PackedStringArray(["muro", "valle", "bosco", "casa"])
	Kit.count_reads = "letture" in words
	Kit.mark_time = not Kit.count_reads
	var scene := Scena.new(root, views[0], "no_fog" not in words)
	if "moto" in words:
		_walker = scene.land.camera
	for level in levels:
		for view in views:
			scene.hang(int(level))
			scene.look(view)
			for i in WARM:
				await _next()
			var told := "%s q%s " % [view, level]
			if Kit.count_reads:
				await _reads(scene.air, told)
			else:
				await _times(told)
	await scene.close()
	quit()


func _next() -> void:
	if _walker != null:
		_walker.translate_object_local(Vector3(0.12, 0.0, -0.05))
		_walker.rotate_y(deg_to_rad(-0.25))
	await RenderingServer.frame_post_draw


## Mean of the frames, which differ: the point that is looked at moves.
func _reads(air: Object, told: String) -> void:
	var kit: Kit = air.get("_kit")
	var before := kit.rd.buffer_get_data(kit.counters).to_int32_array()
	const FRAMES := 2
	for i in FRAMES:
		await _next()
	var after := kit.rd.buffer_get_data(kit.counters).to_int32_array()
	var names: Array = (air.get("_shaders") as Dictionary).keys()
	var total := 0.0
	var bigger := QHD / (root.size.x * root.size.y)
	# The clouds compile two shaders of their own first.
	for i in names.size():
		var at := (i + 2) * 3
		var many := (1.0 if names[i] in FIXED else bigger) / FRAMES
		var flat := float(after[at] - before[at]) * many
		var solid := float(after[at + 1] - before[at + 1]) * many
		var points := float(after[at + 2] - before[at + 2]) * many
		total += flat + solid
		if points > 0.0:
			var each := (flat + solid) / points
			told += (
				"| %s %.1f M (%.1f a punto, 3D %.1f M) "
				% [names[i], (flat + solid) / 1e6, each, solid / 1e6]
			)
	print(told, "| TOTALE %.1f M" % (total / 1e6))


## Middle value of many frames.
func _times(told: String) -> void:
	var rd := RenderingServer.get_rendering_device()
	var found: Dictionary[String, PackedFloat64Array] = {}
	for i in TIMED:
		await _next()
		var last := 0
		var sum := 0.0
		for k in rd.get_captured_timestamps_count():
			var name := rd.get_captured_timestamp_name(k)
			if not name.begins_with("aria "):
				continue
			var now := rd.get_captured_timestamp_gpu_time(k)
			if name != "aria begins":
				var ms := (now - last) / 1e6
				sum += ms
				found.get_or_add(name, PackedFloat64Array()).append(ms)
			last = now
		found.get_or_add("aria TOTALE", PackedFloat64Array()).append(sum)
	for name in found:
		found[name].sort()
		told += "| %s %.1f ms " % [name.trim_prefix("aria "), found[name][found[name].size() / 2]]
	print(told)
