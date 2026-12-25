# PROTOTYPE - NOT FOR PRODUCTION
class_name TextureStreamer
extends Node
## Keeps in video memory only the mip levels that are needed, for any material, without shader changes.
##
## Call it from the main thread only. One worker thread reads the files and creates the textures.
## Usage, in the `_init` of the first autoload (what is loaded before `install` is never streamed):
##     streamer = TextureStreamer.new()
##     streamer.budget_bytes = 1500 << 20
##     streamer.always_full = ["res://ui/*", "res://assets/art/environments/terrain/*"]
##     streamer.install()
##     add_child(streamer)
## When the scene is ready, `link_material(material)` for each material. Every frame:
##     streamer.cover(need.paths())                 # when that list changes: who is measured by someone
##     streamer.submit({"res://rock.png": 1.3})      # path -> level, from anywhere
##     streamer.step()
## At the end `uninstall()`, or just free the node: both bring the living textures back to full size.
##
## `get_image()` of a streamed texture gives the small copy while `get_width()` says the full size. Whatever
## copies pixels out of textures (Terrain3D and its Texture2DArray, atlases, a heightmap read by a script)
## must have its files in `always_full`.

const Loader := preload("streamed_texture_loader.gd")

class Slot:
	var chain: CtexChain
	var texture: WeakRef
	var source: String

class LoadTask:
	var id: int
	var level: int
	var chain: CtexChain
	var asked_at: float
	# Filled in by the worker.
	var rid: RID
	var usec: int
	var ready_at := 0.0

## The thread and what it shares with the main one. Apart from the node: a node whose method runs on
## another thread is locked, and `free()` fails.
class Worker:
	extends RefCounted
	var simulated_disk := 0.0
	var disk_free_at := -INF
	var semaphore := Semaphore.new()
	var mutex := Mutex.new()  # guards the four below
	var incoming: Array[Slot] = []
	var queue: Array[LoadTask] = []
	var done: Array[LoadTask] = []
	var quit := false

	# Any thread: the engine loads scenes on workers too.
	func receive(chain: CtexChain, texture: Texture2D, source: String) -> void:
		var slot := Slot.new()
		slot.chain = chain
		slot.texture = weakref(texture)
		slot.source = source
		mutex.lock()
		incoming.append(slot)
		mutex.unlock()

	# Worker thread. One thread only: each parallel upload would make the engine keep one more staging buffer.
	func run() -> void:
		while true:
			mutex.lock()
			var stop := quit
			var task: LoadTask = null if queue.is_empty() else queue.pop_front()
			mutex.unlock()
			if stop:
				return
			if task == null:
				semaphore.wait()
				continue
			var start := Time.get_ticks_usec()
			var image := task.chain.read_tail(task.level)
			if image != null:
				task.rid = RenderingServer.texture_2d_create(image)
			task.usec = Time.get_ticks_usec() - start
			if simulated_disk > 0.0:
				var seconds := 0.001 + task.chain.bytes_from(task.level) * (1.0 / simulated_disk + 1e-9)
				disk_free_at = maxf(disk_free_at, task.asked_at) + seconds
				task.ready_at = disk_free_at
			mutex.lock()
			done.append(task)
			mutex.unlock()


## Files never streamed, as paths or patterns with `*`: read by `install`. `exclude` adds to them later.
var always_full: Array[String] = []
## Limit in bytes for the streamed textures: resident, arriving and not yet freed by the GPU.
## When the needs do not fit, every level gets coarser by the same amount (`stats().bias`).
var budget_bytes: int:
	get: return policy.budget_bytes
	set(value): policy.budget_bytes = value
## Average bytes sent to the card per frame. One larger texture passes whole and the next ones wait.
var upload_bytes_per_frame: int:
	get: return policy.upload_bytes_per_frame
	set(value): policy.upload_bytes_per_frame = value
## Loads this fraction of a level finer than asked, against late arrivals.
var margin: float:
	get: return policy.margin
	set(value): policy.margin = value
## Seconds after which what nobody needs is dropped. 0 = only when the budget is full.
var drop_after: float:
	get: return policy.drop_after
	set(value): policy.drop_after = value
## Seconds after which a texture that no request and no `cover` ever named goes back to full size.
var uncovered_after: float:
	get: return policy.uncovered_after
	set(value): policy.uncovered_after = value
## Longest side, in pixels, of what is always resident. Set it before `install`.
var tail_side: int:
	get: return loader.tail_side
	set(value): loader.tail_side = value
## A new group of swaps is not begun in a frame that already has this many.
var max_swaps_per_frame := 4
## False = `link` does nothing: more material updates, but never more than one texture at a time to send
## (three maps of a 4K material weigh 48 MB). Set it before linking.
var swap_together := true
## Test only: a load arrives, on the clock given to `step`, after the time of a disk this fast (bytes/s,
## 0 = off) plus 1 ms and a copy at 1 GB/s. The real time is useless on a software renderer.
var simulated_disk: float:
	get: return _worker.simulated_disk
	set(value): _worker.simulated_disk = value

var policy := StreamPolicy.new()
var loader: Loader = Loader.take()

var _installed := false
var _slots: Dictionary[int, Slot] = {}
var _ids_by_path: Dictionary[String, PackedInt64Array] = {}
var _group_by_path: Dictionary[String, int] = {}
var _next_id := 1
var _next_group := 0
var _loading: Dictionary[int, bool] = {}  # texture ids given to the worker and not swapped yet

var _thread: Thread
var _worker := Worker.new()
var _covered_paths: Dictionary[String, bool] = {}
var _root_id := 0  # of the window that holds the node

var _last := {uploaded_bytes = 0, swaps = 0, swap_usec = 0, step_usec = 0, unknown_paths = 0}
var _total := {uploaded_bytes = 0, upgrades = 0, drops = 0, failures = 0, max_swap_usec = 0, max_step_usec = 0}


## Starts to stream the textures loaded from now on.
func install() -> void:
	if _installed:
		return
	_installed = true
	_worker.quit = false
	for path: String in always_full:
		loader.exclude(path)
	_thread = Thread.new()
	_thread.start(_worker.run)
	loader.on_loaded = _worker.receive
	loader.turn_on()


## Stops, frees the thread and forgets everything. With `restore_full` the living textures are first
## brought to full size: it blocks for the time of the reads. Without it they stay as they are. Threads may
## be loading meanwhile: what arrives later is full.
func uninstall(restore_full := true) -> void:
	if not _installed:
		return
	_installed = false
	loader.turn_off()
	_worker.mutex.lock()
	_worker.quit = true
	_worker.queue.clear()
	_worker.mutex.unlock()
	_worker.semaphore.post()
	_thread.wait_to_finish()
	_thread = null
	for task: LoadTask in _worker.done:
		if task.rid.is_valid():
			RenderingServer.free_rid(task.rid)
	_worker.done.clear()
	_loading.clear()
	_adopt()
	_forget_freed()
	for id: int in _slots:
		if restore_full:
			_restore(id)
		policy.remove(id)
	_slots.clear()
	_ids_by_path.clear()
	_group_by_path.clear()
	_covered_paths.clear()


func _notification(what: int) -> void:
	if what == NOTIFICATION_ENTER_TREE:
		_root_id = get_tree().root.get_instance_id()
	elif what == NOTIFICATION_PREDELETE:
		# When the game closes, reading everything again would only make the player wait.
		var closing := _is_closing()
		uninstall(not closing)
		if closing:
			loader.leave()
		else:
			loader.give_back()


## True while the engine deletes the whole tree: the root window is still above, but is out of the tree.
func _is_closing() -> bool:
	if is_inside_tree() or get_parent() == null:
		return false
	var top := get_parent()
	while top.get_parent() != null:
		top = top.get_parent()
	return top.get_instance_id() == _root_id


## Never streams this path, or this pattern with `*`. Living textures go to full size at once (it blocks).
func exclude(path: String) -> void:
	loader.exclude(path)
	_adopt()
	for id: int in _slots.keys():
		if loader.is_excluded(_slots[id].source) or loader.is_excluded(_slots[id].chain.path):
			if _loading.has(id):
				_finish_load(id)
			_restore(id)
			_forget(id)


## Undoes `exclude` for the textures loaded from now on.
func include(path: String) -> void:
	loader.include(path)


## Loads and swaps these textures together, so their material is rebuilt once. A texture stays in the
## first group it was put in.
func link(paths: PackedStringArray) -> void:
	if not swap_together:
		return
	_adopt()
	var group := _next_group
	_next_group += 1
	for path: String in paths:
		if _group_by_path.has(path):
			continue
		_group_by_path[path] = group
		for id: int in _ids_by_path.get(path, PackedInt64Array()):
			policy.set_group(id, group)


## Links the textures of a material. Those whose size or absolute levels the shader reads (textureSize,
## texelFetch, textureLod...) are excluded instead: only them, or all if it cannot be told which.
## Returns the paths found.
func link_material(material: Material) -> PackedStringArray:
	var paths := PackedStringArray()
	var fixed := PackedStringArray()
	if material is BaseMaterial3D:
		var plain: BaseMaterial3D = material
		for slot: int in BaseMaterial3D.TEXTURE_MAX:
			_add_path(plain.get_texture(slot), paths)
	elif material is ShaderMaterial and (material as ShaderMaterial).shader != null:
		var custom: ShaderMaterial = material
		var read_by_size := Loader.size_dependent_names(
			_whole_code(custom.shader.code, custom.shader.resource_path, 8)
		)
		var uniforms := custom.shader.get_shader_uniform_list()
		var known := {}
		for uniform: Dictionary in uniforms:
			known[String(uniform.name)] = true
		# A name that is not a uniform may be the parameter of a function: it can stand for any texture.
		var any := false
		for called: String in read_by_size:
			any = any or not (known.has(called) or _declared_sampler(custom.shader, called))
		for uniform: Dictionary in uniforms:
			var value: Variant = custom.get_shader_parameter(uniform.name)  # may be a number or an array
			if value is Texture2D:
				_add_path(value, fixed if any or read_by_size.has(String(uniform.name)) else paths)
	for path: String in fixed:
		exclude(path)
	if not paths.is_empty():
		link(paths)
	paths.append_array(fixed)
	if material != null and material.next_pass != null:
		paths.append_array(link_material(material.next_pass))
	return paths


## True for a sampler that the shader declares but does not list among the material's own parameters
## (global and built-in textures such as the screen or the depth).
func _declared_sampler(shader: Shader, called: String) -> bool:
	var pattern := RegEx.create_from_string("\\buniform\\s+(?:\\w+\\s+)*sampler\\w+\\s+%s\\b" % called)
	return pattern.search(_whole_code(shader.code, shader.resource_path, 8)) != null


## Needs of this frame: path (source or `.ctex`) -> level, 0 = full size, or -> Vector2(level, covered
## pixels). More pixels go first; 0 pixels = prefetch, not in the picture yet. A missing path = not needed.
func submit(requests: Dictionary) -> void:
	_adopt()
	policy.begin_requests()
	var unknown := 0
	for path: String in requests:
		var value: Variant = requests[path]
		var level: float = value.x if value is Vector2 else value
		var pixels: float = value.y if value is Vector2 else 1.0
		# A broken number must never leave a texture blurred.
		level = 0.0 if is_nan(level) else clampf(level, 0.0, 32.0)
		if not _ids_by_path.has(path):
			unknown += 1
			continue
		for id: int in _ids_by_path[path]:
			policy.request(id, level, pixels)
	_last.unknown_paths = unknown


## The paths that somebody measures, all of them, seen or not: the ones missing from `submit` are then "not
## needed" instead of "unknown". Unknown ones go to full size after `uncovered_after`, with the room the
## others leave. A new list replaces the old one.
func cover(paths: Array[String]) -> void:
	_adopt()
	_covered_paths.clear()
	for path: String in paths:
		_covered_paths[path] = true
		for id: int in _ids_by_path.get(path, PackedInt64Array()):
			policy.cover(id)


## Swaps what has arrived and starts the next loads. `now` in seconds; leave it out for the real clock.
func step(now := -INF) -> void:
	var start := Time.get_ticks_usec()
	if now == -INF:
		now = start / 1e6
	_last.uploaded_bytes = 0
	_last.swaps = 0
	_last.swap_usec = 0
	if not _installed:
		return
	_adopt()
	_swap_finished(now)
	_forget_freed()
	var jobs := policy.plan(now)
	if not jobs.is_empty():
		_worker.mutex.lock()
		for job: StreamPolicy.Job in jobs:
			var task := LoadTask.new()
			task.id = job.id
			task.level = job.level
			task.chain = _slots[job.id].chain
			task.asked_at = now
			_worker.queue.append(task)
			_loading[job.id] = true
		_worker.mutex.unlock()
		_worker.semaphore.post()
	_last.step_usec = Time.get_ticks_usec() - start
	_total.max_step_usec = maxi(_total.max_step_usec, _last.step_usec)


## Blocks until the worker has nothing to do. For loading screens and repeatable measures.
func wait_for_loads() -> void:
	while true:
		_worker.mutex.lock()
		var finished := _worker.done.size() == _loading.size()
		_worker.mutex.unlock()
		if finished or _thread == null:
			return
		OS.delay_usec(100)


## Resident level of a path; 0 for what is not streamed.
func level_of(path: String) -> int:
	var ids: PackedInt64Array = _ids_by_path.get(path, PackedInt64Array())
	return policy.entries[ids[0]].resident if not ids.is_empty() else 0


## True when nothing is being read or waiting for its swap.
func is_idle() -> bool:
	return _loading.is_empty()


## Numbers for a debug panel. It walks over all the textures: not for every frame with thousands.
## `resident_bytes` what is on the card; `alive_bytes` with double copies too, never above the budget
## unless the budget is below the tails; `full_bytes` what it would cost without streaming; `in_debt` and
## `worst_debt` visible textures coarser than asked and by how many levels; `bias` levels given up to stay
## in the budget; `uncovered` bytes on the card of the textures that nobody has ever asked for nor covered,
## `uncovered_paths` which ones; `not_streamed` path -> reason; `last_*` the last frame; the others since the start.
func stats() -> Dictionary:
	var full := 0
	var in_debt := 0
	var worst := 0
	var unknown: Array[String] = []
	for id: int in policy.entries:
		var entry := policy.entries[id]
		if not entry.covered and _slots.has(id):
			unknown.append(_slots[id].source)
		full += entry.bytes_from[0]
		if policy.in_debt(entry):
			in_debt += 1
			worst = maxi(worst, entry.resident - floori(entry.wanted))
	return {
		textures = _slots.size(), loading = _loading.size(),
		budget_bytes = budget_bytes, resident_bytes = policy.resident_bytes(),
		alive_bytes = policy.committed_bytes(), full_bytes = full,
		in_debt = in_debt, worst_debt = worst, bias = policy.bias,
		uploaded_bytes = _total.uploaded_bytes, upgrades = _total.upgrades, drops = _total.drops,
		failures = _total.failures, max_step_usec = _total.max_step_usec, max_swap_usec = _total.max_swap_usec,
		last_uploaded_bytes = _last.uploaded_bytes, last_swaps = _last.swaps,
		last_swap_usec = _last.swap_usec, last_step_usec = _last.step_usec,
		uncovered = policy.uncovered_bytes(), uncovered_paths = unknown,
		unknown_paths = _last.unknown_paths, not_streamed = loader.refused(),
	}


func _adopt() -> void:
	_worker.mutex.lock()
	var fresh := _worker.incoming
	_worker.incoming = []
	_worker.mutex.unlock()
	for slot: Slot in fresh:
		var id := _next_id
		_next_id += 1
		_slots[id] = slot
		var sizes := PackedInt64Array()
		for level: int in slot.chain.level_count:
			sizes.append(slot.chain.bytes_from(level))
		policy.add(id, sizes, slot.chain.level_for_side(loader.tail_side))
		for path: String in {slot.source: 0, slot.chain.path: 0}:
			var ids: PackedInt64Array = _ids_by_path.get(path, PackedInt64Array())
			ids.append(id)
			_ids_by_path[path] = ids
			if _covered_paths.has(path):
				policy.cover(id)
			if _group_by_path.has(path) and policy.entries[id].group < 0:
				policy.set_group(id, _group_by_path[path])


func _forget_freed() -> void:
	for id: int in _slots.keys():
		if _slots[id].texture.get_ref() != null or _loading.has(id):
			continue
		var source := _slots[id].source
		_forget(id)
		# CACHE_MODE_REPLACE copies a new, small texture into the living one and then frees it.
		for other: int in _ids_by_path.get(source, PackedInt64Array()):
			_resync(other)


func _forget(id: int) -> void:
	var slot := _slots[id]
	for path: String in {slot.source: 0, slot.chain.path: 0}:
		var ids := _ids_by_path[path]
		ids.erase(id)
		if ids.is_empty():
			_ids_by_path.erase(path)
		else:
			_ids_by_path[path] = ids
	policy.remove(id)
	_slots.erase(id)


## Reads the level that is really on the video card, in case the engine reloaded the texture by itself.
func _resync(id: int) -> void:
	var texture: Texture2D = _slots[id].texture.get_ref()
	if texture == null:
		return
	var width := 0
	var device := RenderingServer.get_rendering_device()
	if device != null:
		width = device.texture_get_format(RenderingServer.texture_get_rd_texture(texture.get_rid())).width
	else:
		# Compatibility renderer, or no renderer at all.
		var image := texture.get_image()
		width = image.get_width() if image != null else 0
	var level := 0
	while level < policy.entries[id].tail and _slots[id].chain.width >> level > width:
		level += 1
	policy.entries[id].resident = level


## Swaps in order of arrival, a whole group at a time: a texture waits for the mates still being read.
func _swap_finished(now: float) -> void:
	if _loading.is_empty():
		return
	var arrived: Dictionary[int, LoadTask] = {}
	_worker.mutex.lock()
	for task: LoadTask in _worker.done:
		if task.ready_at <= now:
			arrived[task.id] = task
	_worker.mutex.unlock()
	var taken: Array[LoadTask] = []
	for id: int in arrived:
		if not taken.is_empty() and (_last.swaps >= max_swaps_per_frame or _last.uploaded_bytes >= upload_bytes_per_frame):
			break
		if taken.has(arrived[id]):
			continue
		var together := PackedInt64Array([id])
		var complete := true
		for mate: int in policy.mates(id):
			if arrived.has(mate):
				together.append(mate)
			elif _loading.has(mate):
				complete = false
		if not complete:
			continue
		for member: int in together:
			taken.append(arrived[member])
			_swap(arrived[member])
	if taken.is_empty():
		return
	_worker.mutex.lock()
	for task: LoadTask in taken:
		_worker.done.erase(task)
	_worker.mutex.unlock()


func _swap(task: LoadTask) -> void:
	var id := task.id
	_loading.erase(id)
	var texture: Texture2D = _slots[id].texture.get_ref()
	if not task.rid.is_valid():
		_total.failures += 1
		policy.complete(id, false)
		if policy.entries[id].failures == StreamPolicy.MAX_FAILURES:
			push_warning("TextureStreamer: cannot read %s, it stays at level %d" % [task.chain.path, policy.entries[id].resident])
		return
	if texture == null:
		RenderingServer.free_rid(task.rid)
		policy.cancel(id)
		return
	var start := Time.get_ticks_usec()
	_replace(id, texture, task.rid)
	var spent := Time.get_ticks_usec() - start
	if task.level < policy.entries[id].resident:
		_total.upgrades += 1
	else:
		_total.drops += 1
	var bytes := task.chain.bytes_from(task.level)
	_last.swaps += 1
	_last.swap_usec += spent
	_last.uploaded_bytes += bytes
	_total.uploaded_bytes += bytes
	_total.max_swap_usec = maxi(_total.max_swap_usec, spent)
	policy.complete(id, true)


func _replace(id: int, texture: Texture2D, fresh: RID) -> void:
	RenderingServer.texture_replace(texture.get_rid(), fresh)
	# The replacement brings its own size and loses the debug path: put both back.
	RenderingServer.texture_set_size_override(texture.get_rid(), _slots[id].chain.width, _slots[id].chain.height)
	RenderingServer.texture_set_path(texture.get_rid(), _slots[id].source)


## Full size now, on this thread.
func _restore(id: int) -> void:
	var texture: Texture2D = _slots[id].texture.get_ref()
	if texture == null or policy.entries[id].resident == 0:
		return
	var image := _slots[id].chain.read_tail(0)
	if image == null:
		push_warning("TextureStreamer: cannot read %s, it stays reduced" % _slots[id].chain.path)
		return
	_replace(id, texture, RenderingServer.texture_2d_create(image))


## Waits for the load of one texture and throws the result away.
func _finish_load(id: int) -> void:
	wait_for_loads()
	_worker.mutex.lock()
	var task: LoadTask = null
	for candidate: LoadTask in _worker.done:
		if candidate.id == id:
			task = candidate
	_worker.done.erase(task)
	_worker.mutex.unlock()
	_loading.erase(id)
	policy.cancel(id)
	if task != null and task.rid.is_valid():
		RenderingServer.free_rid(task.rid)


static func _add_path(texture: Texture2D, paths: PackedStringArray) -> void:
	if texture != null and not texture.resource_path.is_empty() and not paths.has(texture.resource_path):
		paths.append(texture.resource_path)


## Shader code with its includes, down to `depth` levels. A relative include starts from the folder of the
## file that names it, `path`.
static func _whole_code(code: String, path: String, depth: int) -> String:
	var whole := code
	if depth > 0:
		for found: RegExMatch in RegEx.create_from_string("#include\\s+\"([^\"]+)\"").search_all(code):
			var part := found.get_string(1)
			if part.is_relative_path():
				part = path.get_base_dir().path_join(part).simplify_path()
			var file := load(part) as ShaderInclude if ResourceLoader.exists(part) else null
			if file != null:
				whole += "\n" + _whole_code(file.code, part, depth - 1)
	return whole
