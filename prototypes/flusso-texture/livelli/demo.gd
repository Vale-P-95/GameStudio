# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## Walk along a corridor with 42 textures, streamed or fully loaded. One process per configuration.
##
## Arguments: --mode=stream|full|compare --speed=5 --budget=256 (MB) --disk=500 (MB/s, 0 = this machine only)
## --lead=0.4 (s) --drop=0 (s) --upload=8 (MB a frame) --margin=0.5 --out=<folder> --together=1 --every=10 --route=70 (m)
## `compare` holds both versions: every N-th frame, each frame with a swap and each one in debt is
## drawn twice, streamed and full, and the two pictures are subtracted. Memory is measured in the others.
## Simulated time is 60 frames a second whatever the drawing takes: a load arrives after the
## simulated disk and copy time, so the slow software renderer neither hides nor invents late levels.
## In `stream` only frames within 4 of a swap are drawn: the old textures go away as frames pass.

const TextureFolder := "/tmp/flusso-livelli"
const SEGMENT := 10.0
const HALF_WIDTH := 1.5
const HEIGHT := 5.0
const MATERIALS := 14
const MAPS: Dictionary[String, float] = {"colour": 4096.0, "normal": 4096.0, "orm": 2048.0}
const FRAME := 1.0 / 60.0

var _options := {
	"mode": "stream", "speed": "5", "budget": "256", "disk": "500", "lead": "0.4", "drop": "0",
	"upload": "8", "margin": "0.5", "out": "/tmp/flusso-livelli/run", "every": "10", "together": "1", "route": "70",
}
var _streamer: TextureStreamer
var _full_materials: Array[ORMMaterial3D] = []
var _materials: Array[ORMMaterial3D] = []
var _worst_mean := 0.0
var _camera := Camera3D.new()
var _lamp := OmniLight3D.new()
var _panels: Array[Dictionary] = []
var _frame := 0
var _draw_until := 0
var _rows: Array[Dictionary] = []


func _ready() -> void:
	for argument: String in OS.get_cmdline_user_args():
		var pair := argument.trim_prefix("--").split("=")
		_options[pair[0]] = pair[1]
	if _options.mode == "compare":
		_full_materials = _load_materials()
	if _options.mode != "full":
		_streamer = TextureStreamer.new()
		_streamer.budget_bytes = int(_options.budget) << 20
		_streamer.upload_bytes_per_frame = int(_options.upload) << 20
		_streamer.swap_together = _options.together == "1"
		_streamer.margin = float(_options.margin)
		_streamer.drop_after = float(_options.drop)
		_streamer.simulated_disk = float(_options.disk) * 1e6
		add_child(_streamer)
		_streamer.install()
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(_options.out)
	_build_view()
	for i: int in 4:
		await RenderingServer.frame_post_draw
	var base := _memory()
	var start := Time.get_ticks_usec()
	_build_corridor()
	var load_msec := (Time.get_ticks_usec() - start) / 1000.0
	var speed := float(_options.speed)
	var route := float(_options.route)
	_place(0.0)
	await _settle()

	RenderingServer.render_loop_enabled = false
	var walk := int(route / speed / FRAME)
	for i: int in walk:
		await _advance(i * FRAME * speed, speed, "walk")
	# Far jump: back to the start area, whose fine levels may be long gone.
	for i: int in 90:
		await _advance(15.0, 0.0, "teleport")
	_report(base, load_msec)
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
	_materials = _load_materials()
	if _streamer != null:
		for material: ORMMaterial3D in _materials:
			_streamer.link_material(material)
		var known: Array[String] = []
		for index: int in MATERIALS:
			for map: String in MAPS:
				known.append("%s/m%d_%s.ctex" % [TextureFolder, index, map])
		_streamer.cover(known)
	for segment: int in MATERIALS / 2:
		var near := -segment * SEGMENT
		var far := near - SEGMENT
		var left := segment * 2
		_add_panel(Vector3(-HALF_WIDTH, 0, near), Vector3(-HALF_WIDTH, 0, far), Vector3(0, HEIGHT, 0), left, _materials[left])
		_add_panel(Vector3(HALF_WIDTH, 0, far), Vector3(HALF_WIDTH, 0, near), Vector3(0, HEIGHT, 0), left + 1, _materials[left + 1])
		_add_panel(Vector3(-HALF_WIDTH, 0, near), Vector3(HALF_WIDTH, 0, near), Vector3(0, 0, -SEGMENT), left, _materials[left])


func _load_materials() -> Array[ORMMaterial3D]:
	var materials: Array[ORMMaterial3D] = []
	for index: int in MATERIALS:
		var material := ORMMaterial3D.new()
		material.albedo_texture = _load_map(index, "colour")
		material.normal_enabled = true
		material.normal_texture = _load_map(index, "normal")
		material.orm_texture = _load_map(index, "orm")
		materials.append(material)
	return materials


# In `compare` the same file must give two textures, so the cache is left out.
func _load_map(index: int, map: String) -> Texture2D:
	var path := "%s/m%d_%s.ctex" % [TextureFolder, index, map]
	return load(path) if _streamer != null or _options.mode == "full" else ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE)


# One texture repeat covers 10 m: at 540 lines this asks for the full 4K close to a wall, as about
# 1100 texels per metre would at 1440 lines.
func _add_panel(a: Vector3, b: Vector3, up: Vector3, index: int, material: Material) -> void:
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
	instance.material_override = material
	add_child(instance)
	_panels.append({corners = corners, index = index, node = instance})


func _place(distance: float) -> void:
	_camera.position = Vector3(0.35 * sin(distance * 0.4), 1.7, 3.0 - distance)
	_camera.rotation = Vector3(-0.05, 0.25 * sin(distance * 0.23), 0)
	# force_draw does not send moved nodes to the renderer by itself: it would draw the previous pose.
	_camera.force_update_transform()
	_lamp.force_update_transform()


## Need of every texture from the current camera pose: path -> Vector2(level, pixels).
func _needs(prefetch: bool) -> Dictionary:
	var focal := get_viewport().get_visible_rect().size.y / (2.0 * tan(deg_to_rad(_camera.fov) / 2.0))
	var result := {}
	for panel: Dictionary in _panels:
		var seen := SimpleNeed.visible_panel(panel.corners, _camera, focal)
		if seen.y <= 0.0:
			continue
		for map: String in MAPS:
			var path := "%s/m%d_%s.ctex" % [TextureFolder, panel.index, map]
			var level := SimpleNeed.level_for(MAPS[map], 1.0 / SEGMENT, seen.x, focal)
			var old: Vector2 = result.get(path, Vector2(INF, 0))
			result[path] = Vector2(minf(old.x, level), old.y + (0.0 if prefetch else seen.y))
	return result


func _advance(distance: float, speed: float, phase: String) -> void:
	var now := _frame * FRAME
	var row := {phase = phase, debt = 0, worst = 0, step = 0, need = 0}
	if _streamer != null:
		var start := Time.get_ticks_usec()
		var needs := {}
		if speed > 0.0 and float(_options.lead) > 0.0:
			_place(distance + speed * float(_options.lead))
			needs = _needs(true)
		_place(distance)
		var current := _needs(false)
		for path: String in current:
			var early: Vector2 = needs.get(path, Vector2(INF, 0))
			needs[path] = Vector2(minf(early.x, current[path].x), current[path].y)
		_streamer.submit(needs)
		row.need = Time.get_ticks_usec() - start
		_streamer.wait_for_loads()
		_streamer.step(now)
		var stats := _streamer.stats()
		row.step = stats.last_step_usec
		row.swaps = stats.last_swaps
		row.alive = stats.alive_bytes
		# Debt is judged on what the eye sees now, not on the prefetch.
		for path: String in current:
			var gap := _streamer.level_of(path) - maxi(floori(current[path].x), 0)
			if gap > 0:
				row.debt += 1
				row.worst = maxi(row.worst, gap)
		row.swap = stats.last_swap_usec
		if row.swaps > 0:
			_draw_until = _frame + 3
		if _options.has("trace"):
			var open: Array[String] = []
			for path: String in current:
				if _streamer.level_of(path) > maxi(floori(current[path].x), 0):
					open.append("%s %d/%.2f" % [path.get_file(), _streamer.level_of(path), current[path].x])
			if not open.is_empty():
				print(_frame, " bias ", _streamer.policy.bias, " alive ", int(stats.alive_bytes) >> 20, " ", open)
		row.uploaded = stats.last_uploaded_bytes
	else:
		_place(distance)
	var near_swap := _frame <= _draw_until
	if _options.mode == "compare" and (row.swaps > 0 or row.debt > 0 or _frame % int(_options.every) == 0):
		_compare(row)
	elif near_swap and _options.mode == "stream":
		RenderingServer.force_draw(false)
	else:
		await get_tree().process_frame
	row.merge(_memory())
	_rows.append(row)
	if _frame % 60 == 0:
		print("frame %d, %d s" % [_frame, Time.get_ticks_msec() / 1000])
	_frame += 1


## Draws the frame streamed and full. The picture that differs most is kept, with the full one.
func _compare(row: Dictionary) -> void:
	var streamed := _photo(_materials)
	var full := _photo(_full_materials)
	var metrics := streamed.compute_image_metrics(full, false)
	row.max_difference = roundi(metrics.max)
	row.mean_difference = metrics.mean
	if metrics.mean > _worst_mean:
		_worst_mean = metrics.mean
		streamed.save_png(_options.out + "/worst_streamed.png")
		full.save_png(_options.out + "/worst_full.png")
	if _frame == int(_options.get("keep", "-1")):
		streamed.save_png(_options.out + "/kept_streamed.png")
		full.save_png(_options.out + "/kept_full.png")


func _photo(materials: Array[ORMMaterial3D]) -> Image:
	for panel: Dictionary in _panels:
		panel.node.material_override = materials[panel.index]
	RenderingServer.force_draw(false)
	return get_viewport().get_texture().get_image()


func _settle() -> void:
	if _streamer != null:
		for i: int in 600:
			_streamer.submit(_needs(false))
			_streamer.wait_for_loads()
			_streamer.step(-1000.0 + i)
			if _streamer.is_idle() and i > 30:
				break
		RenderingServer.force_draw(false)
		_streamer._worker.disk_free_at = -INF
	else:
		for i: int in 5:
			await RenderingServer.frame_post_draw


func _memory() -> Dictionary:
	var device := RenderingServer.get_rendering_device()
	return {
		textures = device.get_memory_usage(RenderingDevice.MEMORY_TEXTURES),
		total = device.get_memory_usage(RenderingDevice.MEMORY_TOTAL),
		info = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED),
	}


func _report(base: Dictionary, load_msec: float) -> void:
	var result := {options = _options, load_msec = load_msec, frames = _rows.size()}
	for key: String in ["textures", "total", "info"]:
		var sum := 0.0
		var peak := 0
		for row: Dictionary in _rows:
			sum += row[key]
			peak = maxi(peak, row[key])
		result[key + "_mean_mb"] = snappedf((sum / _rows.size() - base[key]) / 1048576.0, 0.1)
		result[key + "_peak_mb"] = snappedf((peak - base[key]) / 1048576.0, 0.1)
	for phase: String in ["walk", "teleport"]:
		var rows := _rows.filter(func(row: Dictionary) -> bool: return row.phase == phase)
		var late := rows.filter(func(row: Dictionary) -> bool: return row.debt > 0)
		var worst := 0
		for row: Dictionary in late:
			worst = maxi(worst, row.worst)
		result[phase + "_frames"] = rows.size()
		result[phase + "_debt_frames"] = late.size()
		result[phase + "_worst_levels"] = worst
	if _streamer != null:
		var stats := _streamer.stats()
		stats.erase("not_streamed")
		var swapping := _rows.filter(func(row: Dictionary) -> bool: return row.swaps > 0)
		var swaps := _column(swapping, "swap")
		var steps := _column(_rows, "step")
		result.merge({
			step_median_us = steps[steps.size() / 2], step_p99_us = steps[steps.size() * 99 / 100], step_max_us = steps[-1],
			swap_frames = swapping.size(), swap_median_us = swaps[swaps.size() / 2], swap_max_us = swaps[-1],
			most_swaps = _column(swapping, "swaps")[-1], need_median_us = _column(_rows, "need")[_rows.size() / 2],
			alive_peak_mb = _column(_rows, "alive")[-1] / 1048576.0,
			most_uploaded_mb = _column(swapping, "uploaded")[-1] / 1048576.0, stats = stats,
		})
	if _options.mode == "compare":
		var seen := _rows.filter(func(row: Dictionary) -> bool: return row.has("mean_difference"))
		for late: bool in [false, true]:
			var part := seen.filter(func(row: Dictionary) -> bool: return (row.debt > 0) == late)
			if part.is_empty():
				continue
			result["compared_late" if late else "compared_on_time"] = {
				frames = part.size(),
				different = part.filter(func(row: Dictionary) -> bool: return row.max_difference > 0).size(),
				max_difference = _column(part, "max_difference")[-1], mean_difference = _column(part, "mean_difference")[-1],
			}
	result.peak_ram_mb = _peak_ram()
	var file := FileAccess.open(_options.out + "/result.json", FileAccess.WRITE)
	file.store_string(JSON.stringify({result = result, rows = _rows}))
	print("RESULT ", JSON.stringify(result))


func _column(rows: Array, key: String) -> Array:
	var values := rows.map(func(row: Dictionary) -> Variant: return row[key])
	values.sort()
	return values


func _peak_ram() -> int:
	var output: Array = []
	OS.execute("cat", ["/proc/%d/status" % OS.get_process_id()], output)
	for line: String in String(output[0]).split("\n"):
		if line.begins_with("VmHWM"):
			return line.to_int() / 1024
	return 0
