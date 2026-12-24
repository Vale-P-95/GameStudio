## The rendering ideas of docs/tech/tecniche-nuove-rendering.md with and without, on the heaviest
## views of the Hollow Plains: adaptive shading (src/rendering/adaptive_shading.gd) and the ground
## memory (src/rendering/ground_memory.gd). Milliseconds, pictures with the time stopped, and the
## map of the shading tiles.
##
## Usage: godot --path . --resolution 2560x1440 res://tools/godot/rendering_ideas_probe.tscn \
##   -- <out_dir> [view,view...] [sensitivity,sensitivity...]
## With `shadows` as fourth argument it only measures the sun's shadow: 16 readings a pixel, 8 and 4
## with the same softness of the edge.
## The views are those of hollow_plains_shots. The variants take turns, so that a card that warms
## up favours none. On software rendering only the pictures and the maps count.
extends Node

const Shots := preload("res://tools/godot/hollow_plains_shots.gd")
const WANTED := "borgo_alto,piazza_alto,arrivo,borgo"
const ROUNDS := 3
const WARMUP_FRAMES := 40
const MEASURED_FRAMES := 120
## Metres from which the ground memory is read, then its rings. The light one takes less memory.
const FULL := [12.0, 24.0, 48.0, 96.0, 192.0]
const LIGHT := [20.0, 48.0, 96.0, 192.0]
const WALK_SPEED := 6.0
const WALK_FRAMES := 600

var _world: HollowPlainsWorld
var _camera: Camera3D
var _node: WorldEnvironment
var _out := ""
var _only_shadows := false
var _memory := GroundMemory.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0] if args.size() > 0 else "user://adaptive_shading"
	var views := (args[1] if args.size() > 1 else WANTED).split(",")
	var levels := (args[2] if args.size() > 2 else "0.01,0.02,0.03").split_floats(",")
	_only_shadows = args.size() > 3 and args[3] == "shadows"
	DirAccess.make_dir_recursive_absolute(_out)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_camera = Camera3D.new()
	_camera.far = 4000.0
	add_child(_camera)
	_camera.current = true
	add_child(_memory)
	_world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	_world.with_player = false
	_world.show_poi_labels = false
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	_node = _world.find_children("*", "WorldEnvironment", true, false)[0]
	var software := RenderingServer.get_video_adapter_name().contains("llvmpipe")
	if software:  # lavapipe is unstable with anisotropy on the ground arrays
		var ground := _world.terrain.material.shader_override
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"driver": RenderingServer.get_current_rendering_driver_name(),
		"size": str(get_viewport().get_texture().get_size()),
		"msaa": get_viewport().msaa_3d,
		"views": {},
	}
	for view_name in views:
		var view: Array = Shots.VIEWS[view_name]
		await _set_light(view[3])
		_camera.fov = view[2]
		_camera.global_position = _above(view[0])
		_camera.look_at(_above(view[1]))
		for i in 4:
			await get_tree().process_frame
		for ring in _world.ground.grass:
			ring.finish()
		var found := {}
		if _only_shadows:
			for round_index in 0 if software else ROUNDS:
				await _measure_shadows(found)
			await _shoot_shadows(view_name)
			report["views"][view_name] = found
			print(view_name, " ", JSON.stringify(found))
			continue
		if not software:
			for round_index in ROUNDS:
				_note(found, "off", await _measure(null))
				found["video_mb_off"] = _video_mb()
				for level in levels:
					_note(found, str(level), await _measure(_effect(level)))
				await _measure_shadows(found)
				await _remember()
				_note(found, "ground_memory", await _measure(null))
				_note(found, "both", await _measure(_effect(0.02)))
				found["video_mb_ground_memory"] = _video_mb()
				_memory.forget()
				await _remember(LIGHT)
				_note(found, "ground_memory_light", await _measure(null))
				found["video_mb_ground_memory_light"] = _video_mb()
				_memory.forget()
			AdaptiveShading.apply(get_viewport(), _node, null)
			found["walk_off"] = await _walk()
			await _remember()
			found["walk_ground_memory"] = await _walk()
			found["walk_tiles"] = _memory.painted()
			_memory.forget()
		found.merge(await _pictures(view_name, levels, software))
		report["views"][view_name] = found
		print(view_name, " ", JSON.stringify(found))
	var file := FileAccess.open(_out.path_join("report.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	get_tree().quit()


## `light` is a preset, or an hour of the day cycle ("14.8"), as in hollow_plains_shots.
func _set_light(light: String) -> void:
	if not light.is_valid_float():
		_world.apply_preset(light)
		return
	var cycle := _world.get_node("DayNightCycle") as DayNightCycle
	_world.apply_preset("plains_noon")
	cycle.day_minutes = 0.0
	for i in 2:
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true


func _effect(level: float) -> AdaptiveShading:
	var effect := AdaptiveShading.new()
	effect.sensitivity = level
	effect.rehearse = true
	return effect


## Readings a pixel for the soft edge of the sun's shadow, and the blur that gives each the same
## width: the engine spreads HIGH over a circle of 3, MEDIUM and LOW over one of 2.
func _set_sun_shadow(taps: int) -> void:
	var filters := {
		16: RenderingServer.SHADOW_QUALITY_SOFT_HIGH,
		8: RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM,
		4: RenderingServer.SHADOW_QUALITY_SOFT_LOW,
	}
	RenderingServer.directional_soft_shadow_filter_set_quality(filters[taps])
	_world.sun.shadow_blur = 1.6 if taps == 16 else 2.4


func _measure_shadows(found: Dictionary) -> void:
	for taps: int in [16, 8, 4]:
		_set_sun_shadow(taps)
		_note(found, "sun_shadow_%d" % taps, await _measure(null))
	_world.apply_quality(true)


## The same instant with 16, 8 and 4 readings, then a few steps ahead: grain shows when moving.
func _shoot_shadows(view_name: String) -> void:
	for i in 8:
		await get_tree().process_frame
	Engine.time_scale = 0.0
	var start := _camera.position
	for step in 4:
		_camera.position = start - _camera.basis.z * 0.037 * step
		for taps: int in [16, 8, 4]:
			_set_sun_shadow(taps)
			await _shoot("%s_sun_%d_step%d" % [view_name, taps, step], 3)
	_camera.position = start
	Engine.time_scale = 1.0
	_world.apply_quality(true)


## Waits until the ground around the camera is all painted.
func _remember(from: Array = FULL) -> void:
	_memory.rings = PackedFloat32Array(from.slice(1))
	_memory.kept_from = from[0]
	var by_frame := _memory.tiles_per_frame
	_memory.tiles_per_frame = 256
	if not _memory.keep(_world.terrain):
		push_error("the ground memory did not start")
	for i in 60:
		await get_tree().process_frame
		if i > 3 and _memory.missing() == 0:
			break
	_memory.tiles_per_frame = by_frame


func _video_mb() -> float:
	return snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, 1.0)


## Moves the camera forward at a run: mean, 95th percentile and worst time of the card.
func _walk() -> Dictionary:
	var start := _camera.global_position
	var ahead := -_camera.global_basis.z
	ahead = Vector3(ahead.x, 0.0, ahead.z).normalized()
	var viewport := get_viewport().get_viewport_rid()
	var times := PackedFloat32Array()
	for i in WALK_FRAMES:
		_camera.global_position = start + ahead * WALK_SPEED * i / 60.0
		await get_tree().process_frame
		if i > 10:
			times.append(RenderingServer.viewport_get_measured_render_time_gpu(viewport))
	_camera.global_position = start
	times.sort()
	var total := 0.0
	for time in times:
		total += time
	return {
		"mean": snappedf(total / times.size(), 0.01),
		"p95": snappedf(times[int(times.size() * 0.95)], 0.01),
		"max": snappedf(times[-1], 0.01),
	}


func _note(found: Dictionary, key: String, milliseconds: float) -> void:
	var list: Array = found.get_or_add("gpu_ms", {}).get_or_add(key, [])
	list.append(snappedf(milliseconds, 0.01))


## Mean time of the card for one frame, while the camera turns a little: a still one would
## flatter the map, which looks at the frame before.
func _measure(effect: AdaptiveShading) -> float:
	AdaptiveShading.apply(get_viewport(), _node, effect)
	var start := _camera.rotation
	var viewport := get_viewport().get_viewport_rid()
	var total := 0.0
	for i in WARMUP_FRAMES + MEASURED_FRAMES:
		_camera.rotation.y = start.y + 0.03 * sin(i * TAU / MEASURED_FRAMES)
		await get_tree().process_frame
		if i >= WARMUP_FRAMES:
			total += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
	_camera.rotation = start
	return total / MEASURED_FRAMES


## The same instant with and without the effect, and the share of the colours not computed.
func _pictures(view_name: String, levels: PackedFloat64Array, software: bool) -> Dictionary:
	var settle := 3 if software else 60
	AdaptiveShading.apply(get_viewport(), _node, null)
	for i in settle:
		await get_tree().process_frame
	Engine.time_scale = 0.0
	await _shoot("%s_off" % view_name, settle)
	var found := {}
	for level in levels:
		var effect := _effect(level)
		AdaptiveShading.apply(get_viewport(), _node, effect)
		await _shoot("%s_%s" % [view_name, level], maxi(settle, 4))
		var held: Array[PackedByteArray] = []
		RenderingServer.call_on_render_thread(
			func() -> void:
				held.append(RenderingServer.get_rendering_device().texture_get_data(effect.map, 0))
		)
		RenderingServer.force_sync()
		found["in_use"] = effect.in_use
		found.get_or_add("spared", {})[str(level)] = snappedf(spared(held[0]), 0.001)
		var file := FileAccess.open(
			_out.path_join("%s_%s.map" % [view_name, level]), FileAccess.WRITE
		)
		file.store_buffer(held[0])
		file.close()
	AdaptiveShading.apply(get_viewport(), _node, null)
	await _remember()
	found["ground_missing"] = _memory.missing()
	await _shoot("%s_ground_memory" % view_name, settle)
	_memory.forget()
	await _remember(LIGHT)
	await _shoot("%s_ground_memory_light" % view_name, settle)
	_memory.forget()
	Engine.time_scale = 1.0
	return found


## Share of the colours of the screen that the map leaves out.
static func spared(map: PackedByteArray) -> float:
	var total := 0.0
	for rate in map:
		total += 1.0 - 1.0 / ((1 << (rate >> 2)) * (1 << (rate & 3)))
	return total / maxi(map.size(), 1)


func _shoot(shot_name: String, frames: int) -> void:
	for i in frames:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_out.path_join(shot_name + ".png"))


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.z) + at.y, at.z)
