# PROTOTYPE - NOT FOR PRODUCTION
## Tries the streaming of the texture levels on a real land with Wren.
##
## Arguments: <mode> <land> <out> [views, comma separated] [budget MB]
##  - list: writes every texture of the land and of Wren, with format and bytes;
##  - shots: every view with streaming, then the same frozen frames with everything at full size:
##    pictures, texture memory of both, and the noise of the drawing itself (full size twice);
##  - walk: the camera walks through the views at 5 m/s, with a simulated clock and disk.
extends Node

const MB := 1048576.0
const GROUND: Array[String] = ["res://assets/art/environments/terrain/*"]
const SPEED := 5.0
const TICK := 1.0 / 60.0

var mode := "shots"
var streamer: TextureStreamer
var need := SceneNeed.new()
var camera := Camera3D.new()
var world: StillmereWorld
var report := {}


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	mode = args[0]
	if mode == "list":
		return
	streamer = TextureStreamer.new()
	streamer.always_full = GROUND
	streamer.budget_bytes = int(args[4] if args.size() > 4 else "1024") << 20
	streamer.upload_bytes_per_frame = 16 << 20
	streamer.install()
	add_child(streamer)


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var land := args[1]
	var out := args[2]
	DirAccess.make_dir_recursive_absolute(out)
	process_mode = Node.PROCESS_MODE_ALWAYS
	await _open(land)
	var views: Dictionary = (load("res://tools/godot/%s_shots.gd" % land) as GDScript).get_script_constant_map().VIEWS
	var wanted: Array = Array(args[3].split(",")) if args.size() > 3 and args[3] != "" else views.keys()
	if mode == "list":
		_list(out)
	elif mode == "walk":
		await _walk(views, wanted)
	else:
		await _shots(views, wanted, out)
	report.land = land
	report.window = str(get_window().size)
	var file := FileAccess.open("%s/%s_%s.json" % [out, land, mode], FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "  "))
	file.close()
	OS.kill(OS.get_process_id())  # the teardown of a land takes minutes on software drawing


func _open(land: String) -> void:
	var started := Time.get_ticks_msec()
	add_child(camera)
	world = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
	world.show_poi_labels = false
	add_child(world)
	camera.far = 4000.0
	camera.current = true
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	var warmup := get_node_or_null("/root/PipelineWarmup")
	if warmup != null:
		warmup.queue_free()
	var ground := world.terrain.material.shader_override
	if ground != null:  # lavapipe is unstable with anisotropy on the ground arrays
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	for hud in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(hud as CanvasLayer).visible = false
	get_tree().paused = false
	await _frames(8)
	camera.current = true
	report.loaded_ms = Time.get_ticks_msec() - started
	report.memory_loaded_mb = _texture_mb()
	print("land open in %d ms, textures %.0f MB" % [report.loaded_ms, report.memory_loaded_mb])
	if streamer == null:
		return
	started = Time.get_ticks_msec()
	need.refresh(get_tree().root)
	streamer.cover(need.paths())
	var seen := {}
	for node in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		for material in _materials_of(node):
			if not seen.has(material):
				seen[material] = true
				streamer.link_material(material)
	report.materials = seen.size()
	report.refresh_ms = Time.get_ticks_msec() - started
	report.objects = str(need.size())
	report.unresolved = need.unresolved
	report.triplanar = need.triplanar.keys()
	print("need: %s, %d materials, %d ms, %d unresolved" % [need.size(), seen.size(), report.refresh_ms, need.unresolved.size()])


func _materials_of(node: GeometryInstance3D) -> Array[Material]:
	var found: Array[Material] = []
	if node.material_override != null:
		found.append(node.material_override)
	if node.material_overlay != null:
		found.append(node.material_overlay)
	var mesh: Mesh = null
	if node is MeshInstance3D:
		mesh = (node as MeshInstance3D).mesh
	elif node is MultiMeshInstance3D and (node as MultiMeshInstance3D).multimesh != null:
		mesh = (node as MultiMeshInstance3D).multimesh.mesh
	if mesh != null:
		for surface in mesh.get_surface_count():
			var material: Material = mesh.surface_get_material(surface)
			if node is MeshInstance3D:
				material = (node as MeshInstance3D).get_active_material(surface)
			if material != null:
				found.append(material)
	return found


func _list(out: String) -> void:
	var lens = load("res://tools/godot/memory_lens/memory_lens.gd").new()
	lens.walk(get_tree().root, self)
	lens.walk_cache()
	var rows := PackedStringArray()
	for entry: Dictionary in lens.textures.values():
		rows.append(JSON.stringify(entry))
	var file := FileAccess.open(out + "/textures.jsonl", FileAccess.WRITE)
	file.store_string("\n".join(rows))
	file.close()
	print("%d textures listed" % rows.size())


# --- The same frame, streamed and full -----------------------------------------------------------


func _shots(views: Dictionary, wanted: Array, out: String) -> void:
	report.views = {}
	var kinds := ["stream", "full", "again"]
	for kind: String in kinds:
		if kind == "full":
			streamer.uninstall()
			await _frames(5)
		for view_name: String in wanted:
			await _go(views[view_name])
			var row: Dictionary = report.views.get_or_add(view_name, {})
			if kind == "stream":
				row.settle_frames = await _settle()
				var stats := streamer.stats()
				for key: String in ["textures", "resident_bytes", "full_bytes", "in_debt", "bias", "uncovered"]:
					row[key] = stats[key]
				report.uncovered_paths = stats.uncovered_paths
			await _frames(3)
			row[kind + "_mb"] = _texture_mb()
			row[kind + "_total_mb"] = Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / MB
			get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [out, view_name, kind])
			print("%s %s: textures %.0f MB, all %.0f MB" % [view_name, kind, row[kind + "_mb"], row[kind + "_total_mb"]])


## Everything that moves is stopped, so that two visits draw the same picture.
func _go(view: Array) -> void:
	get_tree().paused = false
	Engine.time_scale = 1.0
	if view[3].is_valid_float():
		world.apply_preset("cedar_noon")
	else:
		world.apply_preset(view[3])
	var player: Node3D = world.player
	var eye := _above(view[0])
	var aim := _above(view[1])
	camera.fov = view[2]
	camera.global_position = eye
	camera.look_at(aim)
	if view.size() > 4:  # where Wren stands, metres right of the eye and in front of it
		var place := eye + camera.global_basis * Vector3(view[4].x, 0.0, -view[4].y)
		player.global_position = _above(Vector3(place.x, 0.02, place.z))
	get_tree().paused = true
	Engine.time_scale = 0.0
	await _frames(3)
	for ring in world.ground.grass:
		ring.finish()
	await _frames(2)


func _settle() -> int:
	var frames := 0
	var quiet := 0
	while quiet < 3 and frames < 400:
		need.height = get_window().size.y * get_viewport().scaling_3d_scale
		need.begin(need.poses(camera))
		need.step(0)
		streamer.cover(need.paths())
		streamer.submit(need.levels)
		streamer.step()
		streamer.wait_for_loads()
		quiet = quiet + 1 if streamer.is_idle() else 0
		frames += 1
		if frames % 20 == 0:
			await get_tree().process_frame
	return frames


# --- Walking ----------------------------------------------------------------------------------------


func _walk(views: Dictionary, wanted: Array) -> void:
	streamer.simulated_disk = 500e6
	need.height = 1440.0
	await _go(views[wanted[0]])
	await _settle()
	var clock := 0.0
	var debt_frames := 0
	var frames := 0
	var peak := 0.0
	var worst := 0
	var steps := PackedInt64Array()
	for leg in wanted.size() - 1:
		var from := _above(views[wanted[leg]][0])
		var to := _above(views[wanted[leg + 1]][0])
		var count := int(from.distance_to(to) / SPEED / TICK)
		var heading := from.direction_to(to)
		var velocity := heading * SPEED
		for frame in count:
			camera.global_position = _above(from.lerp(to, float(frame) / count) * Vector3(1, 0, 1) + Vector3.UP * 1.7)
			var aim := Quaternion(camera.global_basis).slerp(
				Quaternion(Basis.looking_at(heading * Vector3(1, 0, 1))), 0.06
			)
			camera.global_basis = Basis(aim)
			if frame == 0:
				need.begin(need.poses(camera, velocity, Vector3.ZERO, 0.5))
			var start := Time.get_ticks_usec()
			if need.step(500):
				streamer.submit(need.levels)
				need.begin(need.poses(camera, velocity, Vector3.ZERO, 0.5))
			clock += TICK
			streamer.step(clock)
			steps.append(Time.get_ticks_usec() - start)
			frames += 1
			var stats := streamer.stats()
			debt_frames += int(stats.in_debt > 0)
			worst = maxi(worst, stats.worst_debt)
			peak = maxf(peak, stats.resident_bytes / MB)
			if frame % 10 == 0:
				await get_tree().process_frame
	steps.sort()
	report.merge({
		frames = frames, debt_frames = debt_frames, worst_debt = worst, peak_mb = peak,
		step_usec_median = steps[steps.size() / 2], step_usec_99 = steps[int(steps.size() * 0.99)],
		step_usec_max = steps[-1], stats = streamer.stats()
	})
	print(report)


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


func _texture_mb() -> float:
	return RenderingServer.get_rendering_device().get_memory_usage(RenderingDevice.MEMORY_TEXTURES) / MB


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame
