# PROTOTYPE - NOT FOR PRODUCTION
class_name StreamPolicy
extends RefCounted
## Decides which mip level of which texture to load or drop. Pure logic: no files, no rendering.
##
## Not thread-safe: use it from one thread. Time comes from the caller, so runs are repeatable.
## Usage:
##     policy.add(7, [bytes from level 0, from level 1, ...], tail_level)
##     policy.request(7, 1.3, 20000.0)
##     for job in policy.plan(now): start(job)
##     policy.complete(job.id, true)

class Entry:
	var bytes_from: PackedInt64Array
	var tail: int
	var resident: int
	var pending := -1
	## Level the screen needs now; INF = nobody asked.
	var wanted := INF
	## Covered pixels; 0 = near but not visible, load only with spare room.
	var pixels := 0.0
	var last_needed := -INF
	## Textures of one material: loaded together, so the streamer can swap them together. -1 = alone.
	var group := -1
	## Loads failed in a row; at MAX_FAILURES the texture keeps the level it has.
	var failures := 0
	## False until somebody asks for it once, or says that he measures it: see `uncovered_after`.
	var covered := false
	## Clock of the first `plan` that saw it.
	var seen_at := INF
	## Set by `plan`: level to load, and level finer than which the resident one is surplus.
	var goal: int
	var keep: int

class Job:
	var id: int
	var level: int
	var bytes: int

const MAX_FAILURES := 3

## Limit for everything alive: resident, being loaded, and freed but still held by the GPU.
var budget_bytes := 256 << 20
## Started loads pay from this; one larger than a frame's share makes the next frames wait.
var upload_bytes_per_frame := 8 << 20
var margin := 0.5
## A level is surplus only when the need is this much beyond the point where it was loaded.
var hysteresis := 0.35
## Seconds after which surplus is dropped even without pressure. 0 = only under pressure.
var drop_after := 0.0
var max_jobs := 2
## A jump larger than this first loads an intermediate level, 16 times smaller.
var coarse_step := 2
## Plans during which a replaced texture still counts (frames in flight).
var retire_plans := 3
## Seconds after which a texture that nobody has ever asked for nor covered goes up to full size: whoever
## works out the needs cannot see it (a decal, the sky...). It only takes room that the others leave.
var uncovered_after := 2.0

var entries: Dictionary[int, Entry] = {}
## Levels added to every need so that the sum fits: 0 = no pressure.
var bias := 0.0

var _members: Dictionary[int, PackedInt64Array] = {}  # group -> texture ids
var _credit := 0
var _tick := 0
var _drop_copy := 0  # largest texture one level down
var _retiring: Array[Vector2i] = []  # (tick, bytes)
var _now := 0.0
var _uncovered: Array[Entry] = []  # filled by _assign_goals
var _largest := 0
var _settled := 0  # sum of the levels chosen by _assign_goals


func add(id: int, bytes_from: PackedInt64Array, tail: int) -> void:
	var entry := Entry.new()
	entry.bytes_from = bytes_from
	entry.tail = tail
	entry.resident = tail
	entries[id] = entry


func remove(id: int) -> void:
	var entry := entries[id]
	_retiring.append(Vector2i(_tick, entry.bytes_from[entry.resident]))
	set_group(id, -1)
	entries.erase(id)


## Puts a texture in a group, or takes it out with -1.
func set_group(id: int, group: int) -> void:
	var entry := entries[id]
	if entry.group >= 0:
		var left := _members[entry.group]
		left.erase(id)
		_members[entry.group] = left
		if left.is_empty():
			_members.erase(entry.group)
	entry.group = group
	if group >= 0:
		var ids: PackedInt64Array = _members.get(group, PackedInt64Array())
		ids.append(id)
		_members[group] = ids


## The other textures of the same group.
func mates(id: int) -> PackedInt64Array:
	var ids: PackedInt64Array = _members.get(entries[id].group, PackedInt64Array())
	ids = ids.duplicate()  # a packed array read from a dictionary is the same one, not a copy
	ids.erase(id)
	return ids


## Forgets the needs of the previous frame. Then call `request` for each texture.
func begin_requests() -> void:
	for entry: Entry in entries.values():
		entry.wanted = INF
		entry.pixels = 0.0


## The finest of several requests wins and the pixels add up.
func request(id: int, level: float, pixels: float) -> void:
	var entry := entries[id]
	entry.wanted = minf(entry.wanted, level)
	entry.pixels += pixels
	entry.covered = true


## Somebody measures this texture: without requests it is not needed, instead of unknown.
func cover(id: int) -> void:
	entries[id].covered = true


## Resident bytes of the textures that nobody has ever asked for.
func uncovered_bytes() -> int:
	var total := 0
	for entry: Entry in entries.values():
		if not entry.covered:
			total += entry.bytes_from[entry.resident]
	return total


func resident_bytes() -> int:
	var total := 0
	for entry: Entry in entries.values():
		total += entry.bytes_from[entry.resident]
	return total


## Everything alive now, the double copies of the swaps included.
func committed_bytes() -> int:
	var total := resident_bytes()
	for entry: Entry in entries.values():
		if entry.pending >= 0:
			total += entry.bytes_from[entry.pending]
	for item: Vector2i in _retiring:
		total += item.y
	return total


func in_debt(entry: Entry) -> bool:
	return entry.pixels > 0.0 and entry.resident > clampi(floori(entry.wanted), 0, entry.tail)


func plan(now: float) -> Array[Job]:
	_now = now
	_tick += 1
	while not _retiring.is_empty() and _tick - _retiring[0].x > retire_plans:
		_retiring.pop_front()
	_credit = mini(_credit + upload_bytes_per_frame, upload_bytes_per_frame)
	_fit_bias()

	# One pass: this runs every frame over every texture.
	var committed := 0
	var settled := 0  # bytes resident once the swaps under way are over
	var running := 0
	var upgrades: Array[Array] = []
	var surplus: Array[int] = []
	for item: Vector2i in _retiring:
		committed += item.y
	for id: int in entries:
		var entry := entries[id]
		var resident := entry.resident
		var bytes := entry.bytes_from[resident]
		committed += bytes
		if entry.keep <= resident:
			entry.last_needed = now
		if entry.pending >= 0:
			running += 1
			bytes = entry.bytes_from[entry.pending]
			committed += bytes
		elif entry.goal < resident and entry.failures < MAX_FAILURES:
			var blur := maxf(resident - maxf(entry.wanted, 0.0), 0.01)
			upgrades.append([maxf(entry.pixels, 0.001) * blur, id])
		elif entry.keep > resident:
			surplus.append(id)
		settled += bytes

	var jobs: Array[Job] = []
	# Always leave room for the small copy that a drop needs, or a full budget could not shrink.
	var ceiling := budget_bytes - _drop_copy
	var missing := 0
	var full := false
	upgrades.sort_custom(_more_urgent)
	for item: Array in upgrades:
		if running >= max_jobs or _credit <= 0:
			break
		if entries[item[1]].pending >= 0:
			continue  # already started with its group
		var together := PackedInt64Array([item[1]])
		together.append_array(mates(item[1]))
		for id: int in together:
			var entry := entries[id]
			if entry.pending >= 0 or entry.goal >= entry.resident or entry.failures >= MAX_FAILURES:
				continue
			var level := entry.goal
			if entry.resident - level > coarse_step:
				level += coarse_step
			var bytes := entry.bytes_from[level]
			if committed + bytes > ceiling:
				# Bytes about to be freed by swaps under way are not missing.
				missing = maxi(settled + bytes - ceiling, 0)
				full = true
				break
			committed += bytes
			settled += bytes - entry.bytes_from[entry.resident]
			running += 1
			jobs.append(_start(id, level))
		if full:
			break  # a smaller, less urgent texture must not take the room of this one

	if missing <= 0 and drop_after <= 0.0:
		return jobs
	surplus.sort_custom(_older)
	for id: int in surplus:
		var entry := entries[id]
		if missing <= 0 and (drop_after <= 0.0 or now - entry.last_needed < drop_after):
			break
		if running >= max_jobs + 1 or _credit <= 0:
			break
		var bytes := entry.bytes_from[entry.keep]
		# With nothing under way a drop goes ahead without room too, or all would stop.
		if committed + bytes > budget_bytes and (running > 0 or not _retiring.is_empty()):
			break
		missing -= entry.bytes_from[entry.resident] - bytes
		committed += bytes
		running += 1
		jobs.append(_start(id, entry.keep))
	return jobs


## The load ended. With `ok` false the texture stays as it was.
func complete(id: int, ok: bool) -> void:
	var entry := entries[id]
	if ok:
		_retiring.append(Vector2i(_tick, entry.bytes_from[entry.resident]))
		entry.resident = entry.pending
		entry.failures = 0
		entry.last_needed = _now
	else:
		entry.failures += 1
	entry.pending = -1


## The load ended but nobody wants the result any more: not a failure.
func cancel(id: int) -> void:
	entries[id].pending = -1


func _start(id: int, level: int) -> Job:
	var job := Job.new()
	job.id = id
	job.level = level
	job.bytes = entries[id].bytes_from[level]
	entries[id].pending = level
	_credit -= job.bytes
	return job


func _more_urgent(a: Array, b: Array) -> bool:
	return a[0] > b[0] or (a[0] == b[0] and a[1] < b[1])


func _older(a: int, b: int) -> bool:
	var first := entries[a].last_needed
	var second := entries[b].last_needed
	return first < second or (first == second and a < b)


## Finds the smallest bias that fits, leaving room for the largest swap. It goes back down only with
## 10% to spare, and tries four times a second, so it does not flicker.
func _fit_bias() -> void:
	var over := _assign_goals()
	while over > 0.0 and bias < 12.0:
		bias += 0.25
		over = _assign_goals()
	if bias > 0.0 and _tick % 15 == 0:
		while bias > 0.0:
			bias -= 0.25
			over = _assign_goals()
			if over > -0.1:
				bias += 0.25
				_assign_goals()
				break
	if not _uncovered.is_empty():
		_fill_with_uncovered()


## Sets goal and keep of every texture for the current bias. Returns how far the sum is over the room
## (0.2 = 20% over, negative = spare).
func _assign_goals() -> float:
	var total := 0
	var largest := 0
	_drop_copy = 0
	_uncovered.clear()
	for entry: Entry in entries.values():
		var goal := entry.tail
		var keep := goal
		if entry.wanted != INF:
			var level := entry.wanted - margin + (bias if entry.pixels > 0.0 else bias * 4.0)
			goal = clampi(floori(level), 0, entry.tail)
			keep = clampi(floori(level - hysteresis), 0, entry.tail)
		elif not entry.covered:
			entry.seen_at = minf(entry.seen_at, _now)
			if _now - entry.seen_at >= uncovered_after:
				_uncovered.append(entry)
		entry.goal = goal
		entry.keep = keep
		var sizes := entry.bytes_from
		largest = maxi(largest, sizes[goal])
		_drop_copy = maxi(_drop_copy, sizes[mini(1, entry.tail)])
		# What hysteresis keeps counts too. An uncovered texture counts for its tail only.
		total += sizes[clampi(entry.resident, keep, goal)]
	_settled = total
	_largest = largest
	var room := maxi(budget_bytes - _drop_copy - largest, budget_bytes / 2)
	return total / float(room) - 1.0


## Gives the room left by the needs to the textures nobody measures, first come first served, each at the
## finest level that fits. Going up asks for 10% to spare, so that it does not flicker.
func _fill_with_uncovered() -> void:
	var total := _settled
	var room := budget_bytes - _drop_copy
	for entry: Entry in _uncovered:
		var sizes := entry.bytes_from
		var level := 0
		while level < entry.tail:
			var after := total - sizes[entry.tail] + sizes[level] + maxi(_largest, sizes[level])
			if after <= (room if level >= entry.resident else room - budget_bytes / 10):
				break
			level += 1
		entry.goal = level
		entry.keep = level
		total += sizes[level] - sizes[entry.tail]
