# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## The corridor of `livelli/demo.gd` with the texture streaming of Godot 4.8 instead of ours.
##
## Arguments: --mode=stream|full --speed=5 --budget=256 (MB, 0 = none, as the engine ships) --route=70 (m)
## --after=90 (frames after the teleport) --every=10 (photo interval) --flush=0 (frames after the teleport, 0 = never)
## --out=<folder> --trace --keep=<frame>. Run with run.sh: slow_world.c holds the clock of the engine, so that
## every drawn frame is worth 1/60 s for the engine too. Photos are compared at the end with the full textures.

const FullFolder := "/tmp/flusso-livelli"
const StreamedFolder := "/tmp/flusso-48"
const SEGMENT := 10.0
const HALF_WIDTH := 1.5
const HEIGHT := 5.0
const MATERIALS := 14
const MAPS: Dictionary[String, float] = {"colour": 4096.0, "normal": 4096.0, "orm": 2048.0}
const FRAME := 1.0 / 60.0
## Zero of `Time.get_ticks_usec()` on the clock of slow_world.c.
const CLOCK_ZERO := 1_000_000_000

var _options := {
	"mode": "stream", "speed": "5", "budget": "256", "route": "70", "after": "90", "every": "10", "flush": "0",
	"out": "/tmp/flusso-48/run",
}
var _materials: Array[ORMMaterial3D] = []
var _camera := Camera3D.new()
var _lamp := OmniLight3D.new()
var _panels: Array[Dictionary] = []
var _frame := 0
var _clock := 0
var _rows: Array[Dictionary] = []
var _photos: Array[Dictionary] = []


func _ready() -> void:
	for argument: String in OS.get_cmdline_user_args():
		var pair := argument.trim_prefix("--").split("=")
		_options[pair[0]] = pair[1]
	ProjectSettings.set_setting("rendering/textures/streaming/memory_budget_enabled", int(_options.budget) > 0)
	ProjectSettings.set_setting("rendering/textures/streaming/memory_budget_mb", int(_options.budget))
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(_options.out)
	_build_view()
	for i: int in 4:
		await RenderingServer.frame_post_draw
	var base := _memory()
	_materials = _load_materials(_options.mode == "stream")
	_build_corridor()
	_place(0.0)
	await _settle()

	var speed := float(_options.speed)
	_clock = Time.get_ticks_usec()
	for i: int in int(float(_options.route) / speed / FRAME):
		await _advance(i * FRAME * speed, "walk")
	for i: int in int(_options.after):
		if i > 0 and i == int(_options.flush):
			TextureStreaming.flush_texture_streaming()
		await _advance(15.0, "teleport")
	OS.set_environment("SLOW_WORLD_LIMIT", "")
	await _compare_photos()
	_report(base)
	get_tree().quit()


func _build_view() -> void:
	_camera.fov = 60.0
	_camera.near = 0.05
	add_child(_camera)
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.5, 0.55, 0.65)
	environment.ambient_light_energy = 0.5
	_camera.environment = environment
	_lamp.omni_range = 14.0
	_lamp.light_energy = 2.0
	_lamp.position = Vector3(0.6, 0.9, -1.0)
	_camera.add_child(_lamp)


func _build_corridor() -> void:
	for segment: int in MATERIALS / 2:
		var near := -segment * SEGMENT
		var far := near - SEGMENT
		var left := segment * 2
		_add_panel(Vector3(-HALF_WIDTH, 0, near), Vector3(-HALF_WIDTH, 0, far), Vector3(0, HEIGHT, 0), left)
		_add_panel(Vector3(HALF_WIDTH, 0, far), Vector3(HALF_WIDTH, 0, near), Vector3(0, HEIGHT, 0), left + 1)
		_add_panel(Vector3(-HALF_WIDTH, 0, near), Vector3(HALF_WIDTH, 0, near), Vector3(0, 0, -SEGMENT), left)


func _load_materials(streamed: bool) -> Array[ORMMaterial3D]:
	var path := StreamedFolder + "/m%d_%s.stex" if streamed else FullFolder + "/m%d_%s.ctex"
	var materials: Array[ORMMaterial3D] = []
	for index: int in MATERIALS:
		var material := ORMMaterial3D.new()
		material.albedo_texture = load(path % [index, "colour"])
		material.normal_enabled = true
		material.normal_texture = load(path % [index, "normal"])
		material.orm_texture = load(path % [index, "orm"])
		materials.append(material)
	return materials


# Same panels as `livelli/demo.gd`: one texture repeat covers 10 m.
func _add_panel(a: Vector3, b: Vector3, up: Vector3, index: int) -> void:
	var corners := PackedVector3Array([a, b, b + up, a + up])
	var width := a.distance_to(b) / SEGMENT
	var height := up.length() / SEGMENT
	var uvs := PackedVector2Array([Vector2(0, height), Vector2(width, height), Vector2(width, 0), Vector2(0, 0)])
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in [0, 2, 1, 0, 3, 2]:
		tool.set_uv(uvs[i])
		tool.add_vertex(corners[i])
	tool.generate_normals()
	tool.generate_tangents()
	var instance := MeshInstance3D.new()
	instance.mesh = tool.commit()
	instance.material_override = _materials[index]
	add_child(instance)
	_panels.append({corners = corners, index = index, node = instance})


func _place(distance: float) -> void:
	_camera.position = Vector3(0.35 * sin(distance * 0.4), 1.7, 3.0 - distance)
	_camera.rotation = Vector3(-0.05, 0.25 * sin(distance * 0.23), 0)


## Level that every visible texture needs: {[material index, map]: level}.
func _needs() -> Dictionary:
	var focal := get_viewport().get_visible_rect().size.y / (2.0 * tan(deg_to_rad(_camera.fov) / 2.0))
	var result := {}
	for panel: Dictionary in _panels:
		var seen := SimpleNeed.visible_panel(panel.corners, _camera, focal)
		if seen.y <= 0.0:
			continue
		for map: String in MAPS:
			var level := SimpleNeed.level_for(MAPS[map], 1.0 / SEGMENT, seen.x, focal)
			var key := [panel.index, map]
			result[key] = minf(result.get(key, INF), level)
	return result


## Level really in video memory, from the size of the texture on the device.
func _level_of(index: int, map: String) -> int:
	var material := _materials[index]
	var texture: Texture2D = {"colour": material.albedo_texture, "normal": material.normal_texture, "orm": material.orm_texture}[map]
	var device := RenderingServer.get_rendering_device()
	var format := device.texture_get_format(RenderingServer.texture_get_rd_texture(texture.get_rid()))
	return roundi(log(MAPS[map] / format.width) / log(2.0))


func _advance(distance: float, phase: String) -> void:
	# Lockstep: a frame starts 1/60 s after the previous one on the clock of the engine.
	while Time.get_ticks_usec() < _clock - 10:
		OS.delay_usec(500)
	_clock += roundi(FRAME * 1e6)
	OS.set_environment("SLOW_WORLD_LIMIT", str(CLOCK_ZERO + _clock))
	# The swaps queued by the texture thread run on the main thread at its next flush: this one,
	# except those that arrive while the frame is drawn, which stay inside `draw`.
	var start := _real_usec()
	RenderingServer.force_sync()
	var sync_usec := _real_usec() - start
	await get_tree().process_frame
	_place(distance)
	var before := _levels()
	start = _real_usec()
	await RenderingServer.frame_post_draw
	var row := {
		phase = phase, debt = 0, worst = 0, sync = sync_usec,
		draw = _real_usec() - start, used = TextureStreaming.get_memory_budget_bytes_used(),
	}
	var needs := _needs()
	for key: Array in needs:
		# `before`: a swap can arrive in the middle of the draw.
		var gap: int = before[key] - maxi(floori(needs[key]), 0)
		if gap > 0:
			row.debt += 1
			row.worst = maxi(row.worst, gap)
	row.swaps = 0
	if not _rows.is_empty():
		for key: Array in before:
			row.swaps += int(_rows[-1].levels[key] != before[key])
	row.levels = before
	row.merge(_memory())
	if _options.mode == "stream" and (row.debt > 0 or _frame % int(_options.every) == 0):
		var image := get_viewport().get_texture().get_image()
		_photos.append({row = row, frame = _frame, distance = distance, image = image})
	_rows.append(row)
	if _options.has("trace") and row.debt > 0:
		var open: Array[String] = []
		for key: Array in needs:
			if before[key] > maxi(floori(needs[key]), 0):
				open.append("%d %s %d/%.2f" % [key[0], key[1], before[key], needs[key]])
		print(_frame, " ", int(row.used) >> 20, " MB ", open)
	if _frame % 60 == 0:
		print("frame %d, debt %d, swaps %d, %d MB" % [_frame, row.debt, row.swaps, int(row.textures) >> 20])
	_frame += 1


## Real time: the ordinary clock is slowed by slow_world.c.
func _real_usec() -> float:
	return Time.get_unix_time_from_system() * 1e6


func _levels() -> Dictionary:
	var result := {}
	for index: int in MATERIALS:
		for map: String in MAPS:
			result[[index, map]] = _level_of(index, map)
	return result


## Draws every photographed pose again with the ordinary textures, all loaded.
func _compare_photos() -> void:
	if _photos.is_empty():
		return
	var full := _load_materials(false)
	for panel: Dictionary in _panels:
		panel.node.material_override = full[panel.index]
	var worst := -1.0
	var kept := int(_options.get("keep", "-1"))
	for photo: Dictionary in _photos:
		_place(photo.distance)
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		var metrics: Dictionary = photo.image.compute_image_metrics(image, false)
		photo.row.max_difference = roundi(metrics.max)
		photo.row.mean_difference = metrics.mean
		if photo.frame == kept:
			photo.image.save_png(_options.out + "/kept_streamed.png")
			image.save_png(_options.out + "/kept_full.png")
		if metrics.mean > worst:
			worst = metrics.mean
			photo.image.save_png(_options.out + "/worst_streamed.png")
			image.save_png(_options.out + "/worst_full.png")


func _settle() -> void:
	var quiet := 0
	var last := {}
	for i: int in 600:
		await RenderingServer.frame_post_draw
		var levels := _levels()
		quiet = quiet + 1 if levels == last else 0
		last = levels
		if quiet > 40:
			break


func _memory() -> Dictionary:
	var device := RenderingServer.get_rendering_device()
	return {
		textures = device.get_memory_usage(RenderingDevice.MEMORY_TEXTURES),
		total = device.get_memory_usage(RenderingDevice.MEMORY_TOTAL),
	}


func _report(base: Dictionary) -> void:
	var result := {options = _options, frames = _rows.size()}
	for key: String in ["textures", "total"]:
		var column := _column(_rows, key)
		result[key + "_mean_mb"] = snappedf((_mean(column) - base[key]) / 1048576.0, 0.1)
		result[key + "_peak_mb"] = snappedf((column[-1] - base[key]) / 1048576.0, 0.1)
	for phase: String in ["walk", "teleport"]:
		var rows := _rows.filter(func(row: Dictionary) -> bool: return row.phase == phase)
		var debt := rows.filter(func(row: Dictionary) -> bool: return row.debt > 0)
		var last := -1
		for i: int in rows.size():
			if rows[i].debt > 0:
				last = i
		result[phase] = {
			frames = rows.size(), debt_frames = debt.size(), last_debt_frame = last,
			worst_levels = 0 if debt.is_empty() else _column(debt, "worst")[-1],
			swaps = _column(rows, "swaps").reduce(func(a: int, b: int) -> int: return a + b, 0),
		}
		for late: bool in [false, true]:
			var part := rows.filter(func(row: Dictionary) -> bool: return row.has("max_difference") and (row.debt > 0) == late)
			if not part.is_empty():
				result[phase]["compared_soft" if late else "compared_sharp"] = {
					frames = part.size(),
					different = part.filter(func(row: Dictionary) -> bool: return row.max_difference > 1).size(),
					visible = part.filter(func(row: Dictionary) -> bool: return row.max_difference > 8).size(),
					max_difference = _column(part, "max_difference")[-1],
					mean_difference = snappedf(_column(part, "mean_difference")[-1], 0.001),
				}
	for swapping: bool in [false, true]:
		var part := _rows.filter(func(row: Dictionary) -> bool: return (row.swaps > 0) == swapping)
		if part.is_empty():
			continue
		var entry := {frames = part.size()}
		for key: String in ["sync", "draw"]:
			var column := _column(part, key)
			entry[key + "_median_ms"] = snappedf(column[column.size() / 2] / 1000.0, 0.01)
			entry[key + "_p99_ms"] = snappedf(column[column.size() * 99 / 100] / 1000.0, 0.01)
			entry[key + "_max_ms"] = snappedf(column[-1] / 1000.0, 0.01)
		result["with_swaps" if swapping else "without_swaps"] = entry
	for row: Dictionary in _rows:
		row.erase("levels")
	var file := FileAccess.open(_options.out + "/result.json", FileAccess.WRITE)
	file.store_string(JSON.stringify({result = result, rows = _rows}))
	print("RESULT ", JSON.stringify(result))


func _column(rows: Array, key: String) -> Array:
	var values := rows.map(func(row: Dictionary) -> Variant: return row[key])
	values.sort()
	return values


func _mean(values: Array) -> float:
	return values.reduce(func(a: float, b: float) -> float: return a + b, 0.0) / values.size()
