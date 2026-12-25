# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Joins the pieces: wanted pages in, page file reads on worker threads, uploads within a budget, tables.
## It does not know where the wanted pages come from (VtPageTree or VtFeedback).
## Main thread only; the reads run on the worker pool.
## Example, once per frame:
##   streamer.request(keys)   # PackedInt64Array of VtLayout.key()
##   streamer.advance()

const VtLayout := preload("res://vt_layout.gd")
const VtPageFile := preload("res://vt_page_file.gd")
const VtPool := preload("res://vt_pool.gd")
const VtLru := preload("res://vt_lru.gd")
const VtIndirection := preload("res://vt_indirection.gd")

var uploads_per_frame := 16
var reads_in_flight := 48
var minimum_read_frames := 0  ## Test only: pretends that the disk takes this many frames.
var fade_ticks := 9  ## Sixtieths of a second in which a new page goes from soft to sharp; 0 = at once.
var refused := 0  ## Pages with no slot in the last frame: the cache is too small for the view.
var lod_bias := 0.0  ## Give it to VtPageTree.View: grows when the view needs more pages than the cache has.
var later_bias := 0.0  ## The same for the pages of `later`: they give up detail first.
var last_uploads := 0
var last_upload_usec := 0
var last_table_usec := 0
var last_request_usec := 0

var pool: VtPool
var lru: VtLru
var tables: Array[VtIndirection] = []
var table_textures: Array[Texture2DRD] = []
var _files: Array[VtPageFile] = []
var _table_rids: Array[RID] = []
var _frame := 1
var _early: Dictionary[int, bool] = {}  # Missing pages asked only by `later`.
var _fading: Array[Array] = []  # Key, tick of arrival; oldest first.
var _wanted := PackedInt64Array()
var _reading: Dictionary[int, int] = {}  # Page key -> frame of the request.
var _batches: Array[Dictionary] = []
var _ready: Array[Dictionary] = []
var _rd := RenderingServer.get_rendering_device()


func _init(pool_: VtPool) -> void:
	pool = pool_
	lru = VtLru.new(pool.slots)


## Registers a page file, loads and pins its coarsest page. Returns the id used in the keys.
func add(file: VtPageFile) -> int:
	var id := _files.size()
	_files.append(file)
	tables.append(VtIndirection.new(file.levels))
	var description := RDTextureFormat.new()
	description.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
	description.width = VtLayout.pages_per_side(file.levels, 0)
	description.height = description.width
	description.mipmaps = file.levels
	description.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	)
	_table_rids.append(_rd.texture_create(description, RDTextureView.new()))
	var texture := Texture2DRD.new()
	texture.texture_rd_rid = _table_rids[id]
	table_textures.append(texture)
	var top := file.levels - 1
	_place(VtLayout.key(id, top, 0, 0), file.read_page(top, 0, 0), false)
	lru.pin(tables[id].slot_of(top, 0, 0))
	_flush_tables()
	return id


## Pages the view needs now. Resident ones become recent; the others are read, coarse ones first.
## `later`: pages that may be needed soon. They only get what the present leaves of the upload budget and
## of the slots, and they never keep a visible page out: their mark is one frame old, so they can go.
func request(keys: PackedInt64Array, later := PackedInt64Array()) -> void:
	var start := Time.get_ticks_usec()
	_early.clear()
	var soon := PackedInt64Array()
	var soon_slots := PackedInt32Array()
	for key in later:  # Before the present, so a page in both lists gets the fresher mark.
		var slot := _slot_of(key)
		if slot != VtLru.NONE:
			lru.touch(slot, _frame - 1)
			soon_slots.append(slot)
		else:
			_early[key] = true
	_wanted.clear()
	for key in keys:
		var slot := _slot_of(key)
		if slot != VtLru.NONE:
			lru.touch(slot, _frame)
			continue
		_early.erase(key)
		if not _reading.has(key):
			_wanted.append(key)
	_wanted.sort()
	var total := keys.size() + _early.size()
	for slot in soon_slots:
		total += 1 if lru.last_frame[slot] < _frame else 0
	# Free slots are the ones that nobody asked for, now or soon; one per texture is pinned.
	var free := lru.capacity - tables.size() - (total - _early.size())
	var room := mini(uploads_per_frame - _reading.size() - _wanted.size(), free)
	if room > 0 and not _early.is_empty():
		for key in _early:
			if not _reading.has(key):
				soon.append(key)
		soon.sort()
		soon = soon.slice(maxi(0, soon.size() - room))
		soon.append_array(_wanted)  # The end of the list is served first.
		_wanted = soon
	lod_bias = _adjust(lod_bias, float(keys.size()) / lru.capacity)
	later_bias = maxf(lod_bias, _adjust(later_bias, float(total) / lru.capacity))
	last_request_usec = Time.get_ticks_usec() - start


## Starts reads, uploads what is ready within the budget, refreshes the tables.
func advance() -> void:
	_collect_batches()
	var start := Time.get_ticks_usec()
	last_uploads = 0
	refused = 0
	_settle_pages()
	while last_uploads < uploads_per_frame and not _ready.is_empty():
		var page: Dictionary = _ready.pop_front()
		_reading.erase(page.key)
		if _place(page.key, page.record, fade_ticks > 0):
			last_uploads += 1
		else:
			refused += 1
	last_upload_usec = Time.get_ticks_usec() - start
	start = Time.get_ticks_usec()
	_flush_tables()
	last_table_usec = Time.get_ticks_usec() - start
	RenderingServer.global_shader_parameter_set("vt_now", float(_stamp(_tick())))
	_start_batch()
	_frame += 1


## True when nothing is being read, waiting for upload or still fading in.
func is_idle() -> bool:
	return _reading.is_empty() and _wanted.is_empty() and _fading.is_empty()


func grow(slots: int) -> void:
	pool.resize(slots)
	lru.grow(pool.slots)


## Bytes of video memory: cache plus tables.
func table_bytes() -> int:
	var total := 0
	for table in tables:
		total += VtLayout.level_offset(table.levels, table.levels) * 4
	return total


func free_all() -> void:
	for batch in _batches:
		WorkerThreadPool.wait_for_task_completion(batch.task)
	for index in _table_rids.size():
		table_textures[index].texture_rd_rid = RID()
		_rd.free_rid(_table_rids[index])
	pool.free_all()


func _slot_of(key: int) -> int:
	var page := VtLayout.key_page(key)
	return tables[VtLayout.key_vt(key)].slot_of(VtLayout.key_level(key), page.x, page.y)


static func _adjust(bias: float, pressure: float) -> float:
	if pressure > 0.95:
		return minf(bias + 0.1, 4.0)
	return maxf(bias - 0.02, 0.0) if pressure < 0.7 else bias


static func _tick() -> int:
	return Time.get_ticks_msec() * 60 / 1000


## The clock in 8 bits; 0 is kept for "arrived long ago".
static func _stamp(tick: int) -> int:
	return 1 + tick % 255


func _settle_pages() -> void:
	var done := 0
	var now := _tick()
	while done < _fading.size() and now - _fading[done][1] >= fade_ticks:
		var key: int = _fading[done][0]
		var page := VtLayout.key_page(key)
		var table := tables[VtLayout.key_vt(key)]
		# A page that left and came back has a newer stamp: its own turn comes later.
		if table.stamp_of(VtLayout.key_level(key), page.x, page.y) == _stamp(_fading[done][1]):
			table.settle(VtLayout.key_level(key), page.x, page.y)
		done += 1
	_fading = _fading.slice(done)


func _place(key: int, record: PackedByteArray, fades: bool) -> bool:
	# A page of `later` may only take a slot that nobody wants, now or soon.
	var early := _early.has(key)
	var slot := lru.victim(_frame - 1 if early else _frame)
	if slot == VtLru.NONE:
		return false
	var old := lru.page_of[slot]
	if old != VtLru.NONE:
		var old_page := VtLayout.key_page(old)
		tables[VtLayout.key_vt(old)].remove(VtLayout.key_level(old), old_page.x, old_page.y)
	pool.write(slot, record)
	lru.assign(slot, key, _frame - 1 if early else _frame)
	var page := VtLayout.key_page(key)
	tables[VtLayout.key_vt(key)].insert(VtLayout.key_level(key), page.x, page.y, slot, _stamp(_tick()) if fades else 0)
	if fades:
		_fading.append([key, _tick()])
	return true


func _start_batch() -> void:
	var count := mini(_wanted.size(), reads_in_flight - _reading.size())
	if count <= 0:
		return
	var keys := _wanted.slice(_wanted.size() - count)
	_wanted.resize(_wanted.size() - count)
	var records: Array[PackedByteArray] = []
	records.resize(count)
	for key in keys:
		_reading[key] = _frame
	var read := func() -> void:
		for index in keys.size():
			var page := VtLayout.key_page(keys[index])
			records[index] = _files[VtLayout.key_vt(keys[index])].read_page(
				VtLayout.key_level(keys[index]), page.x, page.y
			)
	_batches.append(
		{task = WorkerThreadPool.add_task(read), keys = keys, records = records, frame = _frame}
	)


func _collect_batches() -> void:
	while not _batches.is_empty():
		var batch := _batches[0]
		if _frame - batch.frame < minimum_read_frames:
			return
		if not WorkerThreadPool.is_task_completed(batch.task):
			return
		WorkerThreadPool.wait_for_task_completion(batch.task)
		_batches.pop_front()
		for index in range(batch.keys.size() - 1, -1, -1):  # The end was the most urgent.
			_ready.append({key = batch.keys[index], record = batch.records[index]})


func _flush_tables() -> void:
	for index in tables.size():
		if tables[index].dirty:
			_rd.texture_update(_table_rids[index], 0, tables[index].data())
			tables[index].dirty = false
