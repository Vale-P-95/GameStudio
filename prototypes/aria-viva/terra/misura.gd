## What the living air costs on a real graphics card: the same land, air off and on by turns.
## Usage, in a window and never on software drawing:
##   godot --path <game> --rendering-method forward_plus --resolution 2560x1440 \
##     -s <full path of>/terra/misura.gd -- terra=cedar_deep uscita=<full path>/aria.json
## Other words: viste=villaggio_tavola,gola (names of views.json), giri=3, fotogrammi=300,
## attesa=90 (frames before each measure), qualita=0|1|2 (0 = full; the land chooses if absent).
## prova=1 only tries the script on software drawing: no Wren, low quality, times worth nothing.
## For the air it also writes, pass by pass, the time on the card ("aria", ms, mean of the frames;
## a pass that does not run at every frame counts for its share), and once for each view what the
## engine alone spends to hand colours and depth to an effect that does nothing ("vuoto").
## Wren and her weapons stand in front of the camera. For every view and turn it writes the mean and
## the 95th percentile of the graphics card and of the processor, the worst frame, and the memory.
extends SceneTree

const VIEWS := "data/views.json"
## The air of the game, not the one of the prototype.
const AIR := "res://src/rendering/living_air/living_air.gd"
const KIT := "res://src/rendering/living_air/gpu_kit.gd"
const WREN_AHEAD := 5.0

var _options := {
	"terra": "cedar_deep",
	"uscita": "",
	"viste": "",
	"giri": "3",
	"fotogrammi": "300",
	"attesa": "90",
	"qualita": "",
	"prova": "",
}
var _camera: Camera3D
var _world: Node3D


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var here := (get_script() as Script).resource_path.get_base_dir()
	for argument in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		if pair.size() == 2 and _options.has(pair[0]):
			_options[pair[0]] = pair[1]
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(here.path_join(VIEWS)))
	var land: Dictionary = spec["lands"][_options["terra"]]
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	_world = (load(land["scene"]) as PackedScene).instantiate()
	_world.set("show_poi_labels", false)
	var trial: bool = _options["prova"] == "1"
	if trial:
		_world.set("with_player", false)
	root.add_child(_world)
	if trial:
		_world.set("high_quality", false)
		_world.call("apply_quality", false)
		root.msaa_3d = Viewport.MSAA_4X  # the software card does not know two points a pixel
	await process_frame
	for node in root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	var warm_up := root.get_node_or_null(^"PipelineWarmup")
	if warm_up != null and trial:
		warm_up.queue_free()
	paused = false
	_camera = Camera3D.new()
	_camera.far = float(spec["far_m"])
	root.add_child(_camera)
	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"size": str(root.size),
		"scale_3d": root.scaling_3d_scale,
		"msaa": root.msaa_3d,
		"views": {},
	}
	var living: GDScript = load(AIR)
	(load(KIT) as GDScript).set("mark_time", true)
	for view in _views(spec):
		var clock := _world.get_node(^"DayNightCycle")
		clock.set("holding", false)
		_world.call("apply_preset", land["clock_preset"])
		clock.set("day_minutes", 0.0)
		for i in 3:
			await process_frame
		clock.set("time_of_day", float(spec["views"][view]["hour"]))
		clock.call("apply")
		clock.set("holding", true)
		_aim(spec["views"][view], land)
		if not trial:
			await _measure()  # thrown away: shaders and textures of the view still arrive
		var turns: Array[Dictionary] = []
		living.call("remove", _world)
		var nothing := await _measure_nothing()
		for turn in int(_options["giri"]):
			living.call("remove", _world)
			var off := await _measure()
			var air: Node = living.call("apply", _world)
			if air == null:
				printerr("misura: l'aria non si accende")
				quit(1)
				return
			if _options["qualita"] != "":
				# Before it starts, which takes some frames.
				air.get("settings").get("data")["quality"] = int(_options["qualita"])
			root.disable_3d = trial  # software drawing would take minutes here
			while not (air.call("is_on") and air.call("is_settled")):
				await process_frame
			root.disable_3d = false
			turns.append({"off": off, "on": await _measure()})
			print("%s giro %d: %s" % [view, turn + 1, turns[-1]])
		report["views"][view] = {"giri": turns, "vuoto": nothing}
	var file := FileAccess.open(_options["uscita"], FileAccess.WRITE)
	if file == null:
		printerr("misura: non riesco a scrivere '%s'" % _options["uscita"])
		quit(1)
		return
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	print("misura: fatto")
	quit()


## The wanted views, or all those of the land.
func _views(spec: Dictionary) -> PackedStringArray:
	if _options["viste"] != "":
		return _options["viste"].split(",")
	var found := PackedStringArray()
	for view: String in spec["views"]:
		if spec["views"][view]["land"] == _options["terra"]:
			found.append(view)
	return found


func _aim(view: Dictionary, land: Dictionary) -> void:
	var eye: Vector3
	var target: Vector3
	_camera.fov = 70.0
	if view.has("shot"):
		var shots := (
			(load(land["shots"]) as GDScript).get_script_constant_map()["VIEWS"] as Dictionary
		)
		eye = shots[view["shot"]][0]
		target = shots[view["shot"]][1]
		_camera.fov = shots[view["shot"]][2]
	else:
		eye = Vector3(view["eye"][0], view["eye"][1], view["eye"][2])
		target = Vector3(view["target"][0], view["target"][1], view["target"][2])
		_camera.fov = view["fov"]
	eye.y += _floor_at(eye)
	if land["target_above_ground"]:
		target.y += _floor_at(target)
	_camera.look_at_from_position(eye, target)
	_camera.make_current()
	var wren := get_first_node_in_group(&"player") as Node3D
	if wren == null:
		printerr("misura: Wren non c'e', la memoria sara' piu' bassa del vero")
		return
	var ahead := (target - eye).normalized() * WREN_AHEAD
	var at := Vector3(eye.x + ahead.x, 0.0, eye.z + ahead.z)
	wren.global_position = Vector3(at.x, _floor_at(at) + 0.1, at.z)


func _floor_at(at: Vector3) -> float:
	var ground := float(_world.call("height_at", at.x, at.z))
	var layout: Object = _world.get("layout")
	if layout != null and layout.call("has_water"):
		ground = maxf(ground, float(layout.call("water_level")))
	return ground


## An effect that asks for what ours asks and does nothing.
func _measure_nothing() -> Dictionary:
	var idle := CompositorEffect.new()
	idle.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	idle.access_resolved_color = true
	idle.access_resolved_depth = true
	var before := _camera.compositor
	_camera.compositor = Compositor.new()
	_camera.compositor.compositor_effects = [idle]
	var found := await _measure()
	_camera.compositor = before
	return found


## Adds the times of the passes of the air in the last finished frame to `sums`.
func _add_passes(sums: Dictionary) -> void:
	var rd := RenderingServer.get_rendering_device()
	var last := 0
	for i in rd.get_captured_timestamps_count():
		var name := rd.get_captured_timestamp_name(i)
		if not name.begins_with("aria "):
			continue
		var now := rd.get_captured_timestamp_gpu_time(i)
		if not name.ends_with(" begins"):
			var pass_name := name.trim_prefix("aria ")
			sums[pass_name] = float(sums.get(pass_name, 0.0)) + (now - last) / 1e6
		last = now


func _measure() -> Dictionary:
	for i in int(_options["attesa"]):
		_camera.make_current()
		await process_frame
	var screen := root.get_viewport_rid()
	var frame := PackedFloat32Array()
	var gpu := PackedFloat32Array()
	var cpu := PackedFloat32Array()
	var passes := {}
	var last := Time.get_ticks_usec()
	for i in int(_options["fotogrammi"]):
		await process_frame
		var now := Time.get_ticks_usec()
		frame.append((now - last) / 1000.0)
		last = now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(screen))
		cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(screen))
		_add_passes(passes)
	for name: String in passes:
		passes[name] = snappedf(float(passes[name]) / frame.size(), 0.001)
	return {
		"frame_ms": _summary(frame),
		"gpu_ms": _summary(gpu),
		"render_cpu_ms": _summary(cpu),
		"aria": passes,
		"video_mb": roundi(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0),
	}


func _summary(times: PackedFloat32Array) -> Dictionary:
	var sorted := times.duplicate()
	sorted.sort()
	var total := 0.0
	for value in sorted:
		total += value
	return {
		"mean": snappedf(total / sorted.size(), 0.01),
		"p95": snappedf(sorted[int((sorted.size() - 1) * 0.95)], 0.01),
		"worst": snappedf(sorted[-1], 0.01),
	}
