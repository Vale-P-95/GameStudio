# PROTOTYPE - NOT FOR PRODUCTION
extends Node
## Measures. Arguments after `--`: upload | full | 4k | one | two | fade | motion | qhd (default: all).
## Motion can be cut to: walk | run | turn | teleport; only_feedback skips the trees. Pictures go to /tmp/vt/out.

const TestScene := preload("res://test_scene.gd")
const VtLayout := preload("res://vt_layout.gd")
const VtStreamer := preload("res://vt_streamer.gd")
const VtFeedback := preload("res://vt_feedback.gd")
const VtPageTree := preload("res://vt_page_tree.gd")
const OUT := "/tmp/vt/out/"
const SLOTS := 1024
# Name, eye, target.
const VIEWS: Array[Array] = [
	["general", Vector3(-3.5, 1.7, 5.0), Vector3(1.0, 1.2, -3.0)],
	["ground_grazing", Vector3(-7.5, 0.25, 7.5), Vector3(3.0, 0.0, -4.0)],
	["wall_grazing", Vector3(-7.8, 1.6, -7.7), Vector3(6.0, 1.5, -8.0)],
	["wall_near", Vector3(-2.0, 1.6, -7.2), Vector3(-1.9, 1.5, -8.0)],
	["ball", Vector3(2.0, 1.6, 0.6), Vector3(3.0, 1.3, -2.0)],
]

var scene: TestScene
var screen: Vector2i


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	screen = get_window().size
	scene = TestScene.new()
	add_child(scene)
	print("screen %s, trees built in %d ms, %d KiB" % [screen, scene.build_msec, _tree_bytes() / 1024])
	var words := OS.get_cmdline_user_args()
	if words.is_empty() or words.has("upload"):
		await _measure_upload()
	for part: Array in [["full", _shoot_full], ["4k", _shoot_4k], ["one", _shoot_one], ["two", _shoot_two]]:
		if words.is_empty() or words.has(part[0]):
			await part[1].call()
	if words.is_empty() or words.has("fade"):
		await _measure_fade()
	if words.is_empty() or words.has("motion"):
		await _measure_motion(SLOTS, ["tree", "ahead", "ahead x32", "feedback"])
	if words.is_empty() or words.has("qhd"):  # The screen of the project; only page numbers are drawn.
		screen = Vector2i(2560, 1440)
		await _measure_motion(2048, ["tree", "ahead x32", "feedback"])
	get_tree().quit()


func _tree_bytes() -> int:
	var total := 0
	for tree in scene.trees:
		total += tree.memory_bytes()
	return total


func _look(eye: Vector3, target: Vector3) -> Transform3D:
	return Transform3D(Basis.IDENTITY, eye).looking_at(target)


func _capture() -> Image:
	for i in 3:
		await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


func _settle(streamer: VtStreamer) -> int:
	var keys := scene.wanted(screen, 0.0, scene.camera.global_transform)
	var hidden := get_viewport().disable_3d
	get_viewport().disable_3d = true  # Nothing to look at yet.
	for i in 400:
		streamer.request(keys)
		streamer.advance()
		if streamer.is_idle():
			break
		await get_tree().process_frame
	get_viewport().disable_3d = hidden
	return keys.size()


# --- Images -------------------------------------------------------------------------------------------


## The finest pages of a still view arrive all at once: how much does the picture jump, frame by frame?
func _measure_fade() -> void:
	scene.camera.global_transform = _look(Vector3(-2.0, 1.6, -7.7), Vector3(-1.95, 1.55, -8.0))
	for ticks: int in [0, 9]:
		var streamer := scene.make_streamer(VtLayout.new(128, 8, 2), SLOTS)
		scene.use_pages(streamer, false, true)
		streamer.fade_ticks = 0
		streamer.uploads_per_frame = 512
		var fine := PackedInt64Array()
		var coarse := PackedInt64Array()
		var keys := scene.wanted(screen, 0.0, scene.camera.global_transform)
		for key in keys:
			(fine if VtLayout.key_level(key) == 0 else coarse).append(key)
		for i in 20:
			streamer.request(coarse)
			streamer.advance()
			await get_tree().process_frame
		var before := await _capture()
		var first := before
		first.save_png(OUT + "fade_coarse.png")
		# The clock of the streamer is stopped and moved by hand: software frames last far too long.
		streamer.fade_ticks = 1 << 30 if ticks > 0 else 0
		while streamer._slot_of(fine[-1]) < 0 or not (streamer._reading.is_empty() and streamer._wanted.is_empty()):
			streamer.request(fine)
			streamer.advance()
			await get_tree().process_frame
		var born := {}
		for entry: Array in streamer._fading:
			var page := VtLayout.key_page(entry[0])
			streamer.tables[0].insert(0, page.x, page.y, streamer._slot_of(entry[0]), 1)
			born[1] = born.get(1, 0) + 1
		streamer._flush_tables()
		var jumps := PackedFloat64Array()
		for tick in ticks + 2:
			RenderingServer.global_shader_parameter_set("vt_now", 1.0 + minf(tick, ticks))
			var after := await _capture()
			after.save_png("%sfade_%d_%d.png" % [OUT, ticks, tick])
			jumps.append(before.compute_image_metrics(after, false)["mean_squared"])
			before = after
		var line := PackedStringArray()
		for jump in jumps:
			line.append("%.2f" % sqrt(jump))
		var whole: float = sqrt(first.compute_image_metrics(before, false)["mean_squared"])
		print("fade %d ticks, %d pages: rms jump per frame %s, first to last %.2f" % [
			ticks, fine.size(), " ".join(line), whole])
		streamer.free_all()


## Saves the pictures; compare.py turns them into numbers.
func _shoot_full() -> void:
	for look: Array in [["full", ""], ["full_grad", "EXPLICIT_GRAD"], ["full_probes", "VT_SHADER_PROBES"]]:
		scene.use_full_textures(look[1])
		await _shoot(look[0], null)
	scene.free_full()


## The same stones at 4K: the 16K texture without its two finest levels.
func _shoot_4k() -> void:
	scene.use_full_textures("VT_SHADER_PROBES", 2)
	await _shoot("full4k_probes", null)
	scene.free_full()


func _shoot_one() -> void:
	var one := scene.make_streamer(VtLayout.new(128, 8, 2), SLOTS)
	scene.use_pages(one)
	await _shoot("one", one)
	scene.use_pages(one, false, true)
	await _shoot("one_probes", one)
	# Resize with pages inside: the picture must not change.
	var before := await _capture()
	one.grow(1536)
	var after := await _capture()
	print("resize 1024 -> 1536 slots: worst difference %s" % before.compute_image_metrics(after, false)["max"])
	one.free_all()


func _shoot_two() -> void:
	var two := scene.make_streamer(VtLayout.new(128, 4, 1), SLOTS)
	scene.use_pages(two, true, true)
	await _shoot("two_probes", two)
	# Only the pinned pages: soft, not wrong.
	var empty := scene.make_streamer(VtLayout.new(128, 8, 2), 64)
	scene.use_pages(empty)
	(await _capture()).save_png(OUT + "ball_pinned.png")
	two.free_all()
	empty.free_all()


func _shoot(tag: String, streamer: VtStreamer) -> void:
	if streamer != null:
		print("%s: cache %.1f MiB, tables %.1f KiB, whole textures %.1f MiB" % [
			tag, streamer.pool.memory_bytes() / 1048576.0, streamer.table_bytes() / 1024.0,
			scene.full_bytes() / 1048576.0])
	for view in VIEWS:
		scene.camera.global_transform = _look(view[1], view[2])
		if streamer != null:
			await _settle(streamer)
		(await _capture()).save_png("%s%s_%s.png" % [OUT, view[0], tag])
		if tag != "one":
			continue
		for mode: int in [1, 2]:
			scene.set_view_mode(mode)
			(await _capture()).save_png("%s%s_%s_%s.png" % [OUT, view[0], tag, ["", "edges", "missing"][mode]])
		scene.set_view_mode(0)


# --- Motion -------------------------------------------------------------------------------------------


## Camera for a frame of a scenario at 60 frames per second.
func _path(scenario: String, frame: int) -> Transform3D:
	var time := frame / 60.0
	match scenario:
		"walk":  # 1.8 m/s towards the wall and the ball.
			return _look(Vector3(-4 + 0.6 * time, 1.7, 6 - 1.7 * time), Vector3(1 + 0.6 * time, 1.2, -4 - 1.7 * time))
		"run":  # 6 m/s along the wall.
			return _look(Vector3(-7 + 6 * time, 1.7, -5.5), Vector3(-4 + 6 * time, 1.4, -8))
		"turn":  # Half a turn in half a second, then still.
			var angle := PI * minf(time / 0.5, 1.0)
			return _look(Vector3(0, 1.7, -4), Vector3(sin(angle) * 5, 0.6, -4 + cos(angle) * 5))
		_:  # Teleport at frame 5.
			if frame < 5:
				return _look(VIEWS[1][1], VIEWS[1][2])
			return _look(VIEWS[3][1] + Vector3(5, 0, 0.6), VIEWS[3][2] + Vector3(5, 0, 0))


func _measure_motion(slots: int, methods: Array[String]) -> void:
	_measure_page_counts()
	get_viewport().disable_3d = true  # Only the pictures of page numbers are drawn.
	var truth := scene.add_feedback(2, screen)
	var small := scene.add_feedback(8, screen)
	for index in scene.items.size():
		var side := VtLayout.pages_per_side(VtLayout.new().level_count(scene.sources[scene.item_vt[index]][1]), 0)
		truth.follow(scene.items[index], scene.item_vt[index], side)
		small.follow(scene.items[index], scene.item_vt[index], side)
	if screen.y == 1440:
		await _count_seen()
	var words := OS.get_cmdline_user_args()
	if words.has("only_feedback"):
		methods = ["feedback"]
	var only := words.has("walk") or words.has("run") or words.has("turn") or words.has("teleport")
	for scenario: Array in [["walk", 120], ["run", 90], ["turn", 60], ["teleport", 30]]:
		if only and not words.has(scenario[0]):
			continue
		for method in methods:
			await _run_motion(scenario[0], scenario[1], method, slots, truth, small)
	truth.queue_free()
	small.queue_free()
	get_viewport().disable_3d = false


## Pages that really cover pixels in a 2560 x 1440 picture.
func _count_seen() -> void:
	var truth := scene.add_feedback(2, Vector2i(2560, 1440))
	for index in scene.items.size():
		truth.follow(scene.items[index], scene.item_vt[index], [128, 128, 32][index])
	var line := "pages seen at 2560 x 1440:"
	var asked: Dictionary[float, String] = {0.0: "", 0.25: "", 0.5: ""}
	for view in VIEWS:
		scene.camera.global_transform = _look(view[1], view[2])
		truth.sync()
		await RenderingServer.frame_post_draw
		var seen := truth.take_now()
		line += "  %s %d" % [view[0], seen.size()]
		for bias in asked:
			var keys: Dictionary[int, bool] = {}
			for key in scene.wanted(Vector2(2560, 1440), bias, scene.camera.global_transform):
				keys[key] = true
			var pixels := 0
			var left_out := 0
			for key in seen:
				pixels += seen[key]
				left_out += 0 if keys.has(key) else seen[key]
			asked[bias] += "  %d (%.2f%% px left out)" % [keys.size(), 100.0 * left_out / pixels]
	print(line)
	for bias in asked:
		print("  asked with bias %.2f:%s" % [bias, asked[bias]])
	truth.queue_free()


func _run_motion(
	scenario: String, frames: int, method: String, slots: int, truth: VtFeedback, small: VtFeedback
) -> void:
	var streamer := scene.make_streamer(VtLayout.new(128, 8, 2), slots)
	streamer.minimum_read_frames = 2
	streamer.uploads_per_frame = 32 if method.ends_with("x32") else 16
	streamer.reads_in_flight = streamer.uploads_per_frame * 4
	scene.camera.global_transform = _path(scenario, 0)
	await _settle(streamer)
	var soft := PackedFloat64Array()
	var levels_lost := 0.0
	var bad_frames := 0
	var loads := 0
	var asked := 0
	var peak := 0
	var used := 0
	var unasked := 0.0
	var spent := {find = 0, request = 0, upload = 0, table = 0}
	var clear_at := -1
	var waits := 0
	for frame in frames:
		scene.camera.global_transform = _path(scenario, frame)
		truth.sync()
		small.sync()
		var start := Time.get_ticks_usec()
		var keys: PackedInt64Array
		var later := PackedInt64Array()
		if method == "feedback":
			keys = PackedInt64Array(small.take().keys())
			spent.find += small.last_parse_usec
			small.ask()
		else:
			var here := scene.camera.global_transform
			keys = scene.wanted(screen, streamer.lod_bias, here)
			if method.contains("ahead") and frame > 0:
				var soon := _ahead(_path(scenario, frame - 1), here, 9.0)
				later = scene.wanted(screen, streamer.later_bias, soon)
			spent.find += Time.get_ticks_usec() - start
		streamer.request(keys, later)
		streamer.advance()
		spent.request += streamer.last_request_usec
		spent.upload += streamer.last_upload_usec
		spent.table += streamer.last_table_usec
		loads += streamer.last_uploads
		asked += keys.size()
		peak = maxi(peak, keys.size())
		waits = maxi(waits, small.frames_waited)
		await RenderingServer.frame_post_draw
		var wanted_set: Dictionary[int, bool] = {}
		for key in keys:
			wanted_set[key] = true
		var seen := truth.take_now()
		var pixels := 0
		var bad := 0
		var lost := 0
		var outside := 0
		for key in seen:
			var page := VtLayout.key_page(key)
			var level := VtLayout.key_level(key)
			var count := seen[key]
			var gap := streamer.tables[VtLayout.key_vt(key)].lookup(level, page.x, page.y).y - level
			pixels += count
			lost += gap * count
			bad += count if gap > 0 else 0
			outside += 0 if wanted_set.has(key) else count
		used += seen.size()
		soft.append(100.0 * bad / maxi(1, pixels))
		levels_lost += float(lost) / maxi(1, bad) if bad > 0 else 0.0
		unasked += 100.0 * outside / maxi(1, pixels)
		if bad > 0:
			bad_frames += 1
			clear_at = -1
		elif clear_at < 0:
			clear_at = frame
	var ordered := soft.duplicate()
	ordered.sort()
	var mean := 0.0
	for value in soft:
		mean += value / frames
	print(
		("%-8s %-10s asked %4d (peak %4d) really seen %4d  loads %4d  soft px mean %.2f%% worst %.1f%% (%.1f levels)"
		+ " last bad frame %d  not asked %.2f%%  lod bias %.1f  us/frame: find %d request %d upload %d table %d  wait %d")
		% [scenario, method, asked / frames, peak, used / frames, loads, mean, ordered[-1], levels_lost / maxi(1, bad_frames),
		clear_at - 1 if clear_at >= 0 else frames, unasked / frames, streamer.lod_bias, spent.find / frames, spent.request / frames,
		spent.upload / frames, spent.table / frames, waits]
	)
	streamer.free_all()


## Continues the last movement for some frames.
func _ahead(before: Transform3D, now: Transform3D, frames: float) -> Transform3D:
	var turn := (now.basis * before.basis.inverse()).get_rotation_quaternion()
	var angle := minf(turn.get_angle() * frames, 1.2)
	var basis := now.basis
	if turn.get_angle() > 1e-5:
		basis = Basis(turn.get_axis().normalized(), angle) * now.basis
	return Transform3D(basis, now.origin + (now.origin - before.origin).limit_length(0.5) * frames)


## Pages asked by the trees at other screen sizes: maths only, nothing is drawn.
func _measure_page_counts() -> void:
	for size: Vector2 in [Vector2(960, 540), Vector2(1920, 1080), Vector2(2560, 1440)]:
		var line := "pages asked at %d x %d:" % [size.x, size.y]
		for view in VIEWS:
			var start := Time.get_ticks_usec()
			var keys := scene.wanted(size, 0.0, _look(view[1], view[2]))
			line += "  %s %d (%.1f ms)" % [view[0], keys.size(), (Time.get_ticks_usec() - start) / 1000.0]
		print(line)
	# The walk only reads the tree: a worker thread must give the same answer.
	var here := scene.wanted(screen, 0.0, _look(VIEWS[0][1], VIEWS[0][2]))
	var there: Array[PackedInt64Array] = [PackedInt64Array()]
	var view := VtPageTree.View.from(_look(VIEWS[0][1], VIEWS[0][2]), deg_to_rad(65.0), screen)
	var places: Array[Transform3D] = [scene.items[0].global_transform]
	var task := WorkerThreadPool.add_task(func() -> void: scene.trees[0].collect(view, places[0], 0, there[0]))
	WorkerThreadPool.wait_for_task_completion(task)
	var alone := PackedInt64Array()
	scene.trees[0].collect(view, places[0], 0, alone)
	print("worker thread gives the same pages: %s (%d of %d)" % [alone == there[0], alone.size(), here.size()])


# --- Upload -------------------------------------------------------------------------------------------


func _measure_upload() -> void:
	var layout := VtLayout.new(128, 8, 2)
	var streamer := scene.make_streamer(layout, SLOTS)
	var file: Object = streamer._files[0]
	var records: Array[PackedByteArray] = []
	var start := Time.get_ticks_usec()
	for i in 256:
		records.append(file.read_page(0, i % 128, i / 128))
	print("read from disk (warm): %d us per page of %d KiB" % [(Time.get_ticks_usec() - start) / 256, records[0].size() / 1024])
	await get_tree().process_frame
	for lap: String in ["first lap", "second lap"]:  # The first one also makes the staging blocks.
		var spent := 0
		for i in 256:
			start = Time.get_ticks_usec()
			streamer.pool.write(i, records[i])
			spent += Time.get_ticks_usec() - start
			if i % 16 == 15:
				await RenderingServer.frame_post_draw
		print("layer update, %s: %.1f us per page (2 maps)" % [lap, spent / 256.0])
	var wrong := 0
	for i in 256:
		for map in 2:
			var bytes := layout.tile_bytes()
			if streamer.pool.read_back(map, i) != records[i].slice(map * bytes, (map + 1) * bytes):
				wrong += 1
	print("read back from the array: %d of 512 tiles differ" % wrong)
	await _measure_atlas(layout, records)
	var table := streamer.tables[0]
	start = Time.get_ticks_usec()
	for i in 256:
		table.insert(0, i % 128, i / 128, i)
	var inserted := Time.get_ticks_usec()
	for i in 256:
		table.remove(0, i % 128, i / 128)
	var removed := Time.get_ticks_usec()
	var data := table.data()
	print("table: insert %.1f us, remove %.1f us, copy %d us (%d bytes)" % [
		(inserted - start) / 256.0, (removed - inserted) / 256.0, Time.get_ticks_usec() - removed, data.size()])
	streamer.free_all()


## The other way: one large BC7 picture, each page goes through a small texture and texture_copy.
func _measure_atlas(layout: VtLayout, records: Array[PackedByteArray]) -> void:
	var rd := RenderingServer.get_rendering_device()
	var side := layout.tile_side()
	var made: Array[RID] = []
	for width: int in [side * 16, side]:
		var description := RDTextureFormat.new()
		description.format = RenderingDevice.DATA_FORMAT_BC7_UNORM_BLOCK
		description.width = width
		description.height = width
		description.mipmaps = 2
		description.usage_bits = (
			RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
			| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
		)
		made.append(rd.texture_create(description, RDTextureView.new()))
	var spent := 0
	for i in 256:
		var start := Time.get_ticks_usec()
		var record := records[i].slice(0, layout.tile_bytes())
		rd.texture_update(made[1], 0, record)
		for mip in 2:
			var to := Vector3(i % 16, i / 16, 0) * (side >> mip)
			var size := Vector3(side >> mip, side >> mip, 1)
			rd.texture_copy(made[1], made[0], Vector3.ZERO, to, size, mip, mip, 0, 0)
		spent += Time.get_ticks_usec() - start
		if i % 16 == 15:
			await RenderingServer.frame_post_draw
	var whole := rd.texture_get_data(made[0], 0)
	var wrong := 0
	for i in 256:
		for mip in 2:
			var blocks := (side >> mip) / 4
			var pitch := blocks * 16
			var start := (side * side * 256) if mip == 1 else 0
			var from := side * side if mip == 1 else 0
			for row in blocks:
				var at := start + ((i / 16) * blocks + row) * pitch * 16 + (i % 16) * pitch
				if whole.slice(at, at + pitch) != records[i].slice(from + row * pitch, from + (row + 1) * pitch):
					wrong += 1
	print("atlas with texture_copy: %.1f us per page (1 map), %d rows of blocks differ" % [spent / 256.0, wrong])
	for rid in made:
		rd.free_rid(rid)
