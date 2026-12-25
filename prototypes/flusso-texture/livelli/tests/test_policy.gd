# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Headless tests: `godot --headless --path livelli -s tests/test_policy.gd`. Exit code 1 on failure.

const Loader := preload("../streamed_texture_loader.gd")
const MB := 1 << 20

var _failed := 0


func _init() -> void:
	for test: Callable in [
		_offsets_match_engine, _chain_round_trip, _finer_level_is_loaded, _priority_is_blur_times_pixels,
		_no_flicker_inside_hysteresis, _idle_surplus_stays_without_pressure, _oldest_surplus_goes_first,
		_large_load_makes_next_frames_wait, _failed_load_keeps_level, _budget_holds_on_random_walk,
		_impossible_budget_settles, _drop_after_works, _group_starts_together, _bad_file_is_given_up, _shader_scan,
		_uncovered_goes_full, _uncovered_takes_only_spare_room, _covered_stays_small,
	]:
		var before := _failed
		test.call()
		print("%s %s" % ["ok  " if _failed == before else "FAIL", test.get_method()])
	print("failed checks: %d" % _failed)
	quit(1 if _failed > 0 else 0)


func _check(condition: bool, text: String) -> void:
	if not condition:
		_failed += 1
		printerr("  ", text)


func _sizes(side := 4096) -> PackedInt64Array:
	var levels := int(log(side) / log(2)) + 1
	var offsets := CtexChain.chain_offsets(side, side, 16, levels)
	var result := PackedInt64Array()
	for level: int in levels:
		result.append(offsets[levels] - offsets[level])
	return result


func _policy(count: int, budget: int) -> StreamPolicy:
	var policy := StreamPolicy.new()
	policy.budget_bytes = budget
	for id: int in count:
		policy.add(id, _sizes(), 4)
	return policy


## Runs `plans` frames in which every load ends on the next frame.
func _run(policy: StreamPolicy, plans: int, start := 0.0) -> int:
	var jobs_seen := 0
	for i: int in plans:
		for job: StreamPolicy.Job in policy.plan(start + i / 60.0):
			jobs_seen += 1
			policy.complete(job.id, true)
	return jobs_seen


func _offsets_match_engine() -> void:
	for size: Vector2i in [Vector2i(256, 256), Vector2i(1024, 256), Vector2i(1500, 1000), Vector2i(300, 212)]:
		var image := Image.create_empty(size.x, size.y, true, Image.FORMAT_BPTC_RGBA)
		var levels := image.get_mipmap_count() + 1
		var offsets := CtexChain.chain_offsets(size.x, size.y, 16, levels)
		_check(offsets[levels] == image.get_data_size(), "total of %s" % size)
		for level: int in levels:
			_check(offsets[level] == image.get_mipmap_offset(level), "level %d of %s" % [level, size])


func _chain_round_trip() -> void:
	var side := 64
	var levels := 7
	var total := CtexChain.chain_offsets(side, side, 16, levels)[levels]
	var data := PackedByteArray()
	data.resize(total)
	for i: int in total:
		data[i] = (i * 31) & 255
	var path := "user://round_trip.ctex"
	_check(CtexChain.write(path, side, side, Image.FORMAT_BPTC_RGBA, levels, data), "written")
	var chain := CtexChain.open(path)
	_check(chain != null, "chain opens")
	for level: int in levels:
		var image := chain.read_tail(level)
		_check(image != null and image.get_width() == side >> level, "size of level %d" % level)
		_check(image.get_data() == data.slice(chain.offsets[level]), "bytes of level %d" % level)
	_check(chain.write_tail(path, 2, data.slice(chain.offsets[2])), "reduced copy written")
	var small := CompressedTexture2D.new()
	_check(small.load(path) == OK and small.get_width() == side, "reduced copy opens and declares the full size")
	DirAccess.remove_absolute(path)


func _finer_level_is_loaded() -> void:
	var policy := _policy(1, 256 * MB)
	policy.request(0, 0.7, 100.0)
	var first := policy.plan(0.0)
	_check(first.size() == 1 and first[0].level == 2, "intermediate level first")
	policy.complete(0, true)
	_run(policy, 10)
	_check(policy.entries[0].resident == 0, "then the target")


func _priority_is_blur_times_pixels() -> void:
	var policy := _policy(3, 256 * MB)
	policy.max_jobs = 1
	policy.request(0, 2.6, 1000.0)
	policy.request(1, 0.6, 900.0)
	policy.request(2, 0.0, 0.0)
	_check(policy.plan(0.0)[0].id == 1, "blurrier and almost as large goes first")


func _no_flicker_inside_hysteresis() -> void:
	var policy := _policy(1, 256 * MB)
	policy.drop_after = 0.01
	policy.request(0, 1.55, 10.0)
	_run(policy, 10)
	var jobs := 0
	for i: int in 200:
		policy.begin_requests()
		policy.request(0, 1.5 + 0.3 * float(i % 2), 10.0)
		jobs += _run(policy, 1, 1.0 + i / 60.0)
	_check(jobs == 0, "%d loads for an oscillating need" % jobs)


func _idle_surplus_stays_without_pressure() -> void:
	var policy := _policy(1, 256 * MB)
	policy.request(0, 0.6, 10.0)
	_run(policy, 10)
	policy.begin_requests()
	_check(_run(policy, 600, 10.0) == 0 and policy.entries[0].resident == 0, "kept as a cache")


func _oldest_surplus_goes_first() -> void:
	var policy := _policy(3, 60 * MB)
	for id: int in 2:
		policy.begin_requests()
		policy.request(id, 0.6, 10.0)
		_run(policy, 60, id * 10.0)
	policy.begin_requests()
	policy.request(2, 0.6, 10.0)
	_run(policy, 60, 30.0)
	_check(policy.entries[2].resident == 0, "new one arrives")
	_check(policy.entries[0].resident == 4, "oldest dropped, is %d" % policy.entries[0].resident)
	_check(policy.entries[1].resident == 0, "recent one stays, is %d" % policy.entries[1].resident)


func _large_load_makes_next_frames_wait() -> void:
	var policy := _policy(3, 256 * MB)
	policy.upload_bytes_per_frame = 4 * MB
	policy.coarse_step = 9
	for id: int in 3:
		policy.request(id, 0.5, 10.0)
	var started: Array[int] = []
	for i: int in 20:
		for job: StreamPolicy.Job in policy.plan(i / 60.0):
			started.append(i)
			policy.complete(job.id, true)
	_check(started.size() == 3 and started[1] - started[0] >= 5, "22 MB pay about 5 frames of 4 MB: %s" % [started])


func _failed_load_keeps_level() -> void:
	var policy := _policy(1, 256 * MB)
	policy.request(0, 0.6, 1.0)
	policy.plan(0.0)
	policy.complete(0, false)
	_check(policy.entries[0].resident == 4 and policy.entries[0].pending == -1, "back to the old level")


## Loads take 3 frames, needs move: the bytes alive must never pass the budget and debts must end.
func _budget_holds_on_random_walk() -> void:
	for setup: Vector2i in [Vector2i(90, 0), Vector2i(160, 0), Vector2i(300, 0), Vector2i(90, 3), Vector2i(160, 3), Vector2i(300, 3)]:
		var budget := setup.x * MB
		var policy := _policy(40, budget)
		for id: int in 40 if setup.y > 0 else 0:
			policy.set_group(id, id / setup.y)
		var running: Array[Vector2i] = []
		var peak := 0
		for frame: int in 3000:
			while not running.is_empty() and running[0].x <= frame:
				policy.complete(running.pop_front().y, true)
			policy.begin_requests()
			var centre := fmod(frame * 0.02, 40.0)
			for id: int in 40:
				var distance := absf(id - centre)
				if distance < 8.0:
					policy.request(id, distance * 0.6 + 0.3 * sin(frame * 0.7 + id), 1000.0 / (1.0 + distance))
			for job: StreamPolicy.Job in policy.plan(frame / 60.0):
				running.append(Vector2i(frame + 3, job.id))
			peak = maxi(peak, policy.committed_bytes())
		_check(peak <= budget, "peak %.1f MB over %d MB" % [peak / float(MB), budget / MB])
		for i: int in 200:
			while not running.is_empty():
				policy.complete(running.pop_front().y, true)
			for job: StreamPolicy.Job in policy.plan(60.0 + i / 60.0):
				running.append(Vector2i(0, job.id))
		var open := 0
		for entry: StreamPolicy.Entry in policy.entries.values():
			if entry.resident > entry.goal:
				open += 1
		_check(open == 0, "%d textures stuck above target with %d MB" % [open, budget / MB])


## Everything visible at full size does not fit: levels must rise and then the loads must stop.
func _impossible_budget_settles() -> void:
	var policy := _policy(20, 100 * MB)
	for id: int in 20:
		policy.request(id, 0.5, 100.0)
	_run(policy, 400)
	_check(policy.bias > 0.0, "bias is on")
	_check(_run(policy, 200, 20.0) == 0, "no endless exchange")
	_check(policy.committed_bytes() <= 100 * MB, "inside the budget")


func _drop_after_works() -> void:
	var policy := _policy(1, 256 * MB)
	policy.drop_after = 1.0
	policy.request(0, 0.6, 1.0)
	_run(policy, 10)
	policy.begin_requests()
	_run(policy, 200, 5.0)
	_check(policy.entries[0].resident == 4, "dropped after a second")


func _group_starts_together() -> void:
	var policy := _policy(4, 256 * MB)
	for id: int in 3:
		policy.set_group(id, 0)
	policy.request(3, 0.5, 10.0)
	policy.request(1, 0.5, 100.0)
	policy.request(0, 0.5, 1.0)
	var ids := policy.plan(0.0).map(func(job: StreamPolicy.Job) -> int: return job.id)
	_check(ids == [1, 0], "the two needed mates, before the lonely one: %s" % [ids])
	_check(policy.mates(0) == policy.mates(0) and policy.mates(0).size() == 2, "asking for the mates changes nothing")
	policy.complete(0, true)
	policy.complete(1, true)
	policy.remove(1)
	_check(policy.mates(0) == PackedInt64Array([2]), "a removed texture leaves its group")


func _bad_file_is_given_up() -> void:
	var policy := _policy(1, 256 * MB)
	policy.request(0, 0.6, 1.0)
	var tries := 0
	for i: int in 50:
		for job: StreamPolicy.Job in policy.plan(i / 60.0):
			tries += 1
			policy.complete(0, false)
	_check(tries == StreamPolicy.MAX_FAILURES, "%d tries" % tries)


func _shader_scan() -> void:
	_check(Loader.shader_needs_full_size("vec2 s = vec2(textureSize(map, 0));"), "textureSize found")
	_check(Loader.shader_needs_full_size("textureLod (map, UV, 2.0)"), "textureLod found")
	_check(Loader.shader_needs_full_size("textureGather(map, UV)"), "textureGather found")
	_check(not Loader.shader_needs_full_size("ALBEDO = texture(map, UV).rgb; // my_textureSize"), "plain texture is fine")
	var names := Loader.size_dependent_names("texelFetch(bone_data, at, 0); texture(cloth, UV); textureSize( bone_data , 0); textureLod(maps[2], UV, 0.0);")
	_check(names == PackedStringArray(["bone_data", "*"]), "only the texture read by size: %s" % names)


func _uncovered_goes_full() -> void:
	var policy := _policy(2, 256 * MB)
	_run(policy, 10)
	_check(policy.entries[0].resident == 4, "waits for whoever measures")
	_run(policy, 60, 5.0)
	_check(policy.entries[0].resident == 0 and policy.entries[1].resident == 0, "then full size")
	_check(policy.uncovered_bytes() == policy.resident_bytes(), "counted apart")
	policy.request(0, 9.0, 1.0)
	policy.begin_requests()
	policy.drop_after = 0.1
	_run(policy, 60, 10.0)
	_check(policy.entries[0].resident == 4 and policy.entries[1].resident == 0, "one request is enough to follow the requests")


func _uncovered_takes_only_spare_room() -> void:
	var policy := _policy(12, 120 * MB)
	for id: int in 3:
		policy.request(id, 0.6, 100.0)
	var peak := 0
	var first_uncovered := -1
	for i: int in 600:
		for job: StreamPolicy.Job in policy.plan(i / 60.0):
			if job.id >= 3 and first_uncovered < 0:
				first_uncovered = i
				_check(policy.entries[2].resident == 0, "needs come first")
			policy.complete(job.id, true)
		peak = maxi(peak, policy.committed_bytes())
	_check(first_uncovered >= 0, "some room is left")
	_check(policy.bias == 0.0, "the needs do not get coarser for them, bias %.2f" % policy.bias)
	_check(peak <= policy.budget_bytes, "inside the budget")
	_check(_run(policy, 300, 20.0) == 0, "no endless exchange")
	# New needs take the room back.
	for id: int in [3, 4]:
		policy.request(id, 0.6, 100.0)
	_run(policy, 300, 30.0)
	for id: int in 5:
		_check(policy.entries[id].resident <= policy.entries[id].goal, "need %d served" % id)


func _covered_stays_small() -> void:
	var policy := _policy(1, 256 * MB)
	policy.cover(0)
	_check(_run(policy, 60, 10.0) == 0 and policy.entries[0].resident == 4, "measured and not asked: not needed")
