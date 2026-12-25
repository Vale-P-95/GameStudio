# PROTOTYPE - NOT FOR PRODUCTION
extends ResourceFormatLoader
## Loads only the small levels of a `.ctex` and hands the texture to the streamer.
##
## `TextureStreamer.install` puts it in front of the engine loaders, once: the engine walks its list of
## loaders without a lock, so taking one out while threads load makes some loads fail. `turn_off` leaves it
## there and makes it decline everything. It has no `class_name` on purpose:
## the engine registers named loaders at the back of the list, where they never run.
## `_load` runs on any thread. For what it does not stream it returns an error code: the engine then asks
## the next loader, that is its own. The result is always a real CompressedTexture2D: with an ImageTexture
## every `@export var x: CompressedTexture2D` would silently become null.

## Longest side of what is loaded at once and never dropped.
var tail_side := 256
## Folder for the reduced `.ctex` copies (about 90 KB each, written the first time).
var tail_folder := "user://mip_tails"
## Called as `on_loaded(chain, texture, source_path)`, on the thread that loads, never after `turn_off`.
var on_loaded: Callable

var _mutex := Mutex.new()
var _excluded: Dictionary[String, bool] = {}
var _refused: Dictionary[String, String] = {}
var _on := false
var _registered := false

static var _spare: Array[ResourceFormatLoader] = []


## A loader left behind by a freed streamer, still in the list of the engine, or a new one.
static func take() -> ResourceFormatLoader:
	return _spare.pop_back() if not _spare.is_empty() else new()


## Hands it over to the next streamer.
func give_back() -> void:
	turn_off()
	if _registered:
		_mutex.lock()
		tail_side = 256
		tail_folder = "user://mip_tails"
		_excluded.clear()
		_refused.clear()
		_mutex.unlock()
		_spare.append(self)


func turn_on() -> void:
	_mutex.lock()
	_on = true
	_mutex.unlock()
	if not _registered:
		_registered = true
		ResourceLoader.add_resource_format_loader(self, true)


## When it returns, `on_loaded` has been called for every small texture that will ever get out: a load
## still under way goes back to the engine loader and comes out full.
func turn_off() -> void:
	_mutex.lock()
	_on = false
	on_loaded = Callable()
	_mutex.unlock()


## Only while the engine shuts down, when no thread loads any more.
func leave() -> void:
	turn_off()
	if _registered:
		_registered = false
		ResourceLoader.remove_resource_format_loader(self)


func _is_on() -> bool:
	_mutex.lock()
	var on := _on
	_mutex.unlock()
	return on


## Loads this path in full from now on. A path with `*` is a pattern (`res://ui/*`).
func exclude(path: String) -> void:
	_mutex.lock()
	_excluded[path] = true
	_mutex.unlock()


func include(path: String) -> void:
	_mutex.lock()
	_excluded.erase(path)
	_mutex.unlock()


func is_excluded(path: String) -> bool:
	_mutex.lock()
	var found := _excluded.has(path)
	if not found:
		for pattern: String in _excluded:
			if pattern.contains("*") and path.match(pattern):
				found = true
				break
	_mutex.unlock()
	return found


## Paths left to the engine -> reason.
func refused() -> Dictionary[String, String]:
	_mutex.lock()
	var copy := _refused.duplicate()
	_mutex.unlock()
	return copy


func _get_recognized_extensions() -> PackedStringArray:
	return ["ctex"]


func _recognize_path(path: String, _type: StringName) -> bool:
	return path.ends_with(".ctex")


func _handles_type(type: StringName) -> bool:
	return type == &"Texture2D" or type == &"CompressedTexture2D"


func _get_resource_type(path: String) -> String:
	return "CompressedTexture2D" if path.ends_with(".ctex") else ""


func _load(path: String, original_path: String, _use_sub_threads: bool, _cache_mode: int) -> Variant:
	if not _is_on():
		return ERR_SKIP
	var source := path if original_path.is_empty() else original_path
	if is_excluded(path) or is_excluded(source):
		return _refuse(source, "excluded")
	var chain := CtexChain.open(path)
	if chain == null:
		return _refuse(source, "not a block compressed chain with mipmaps")
	var level := chain.level_for_side(tail_side)
	if level == 0:
		return _refuse(source, "already small")
	var texture := _tail_texture(chain, level)
	if texture == null:
		return _refuse(source, "reduced copy not writable or not readable")
	# In one go with the switch: a small texture gets out only if the streamer has it on its list.
	_mutex.lock()
	var on := _on
	if on:
		_refused.erase(source)
		if on_loaded.is_valid():
			on_loaded.call(chain, texture, source)
	_mutex.unlock()
	return texture if on else ERR_SKIP


func _refuse(source: String, reason: String) -> Error:
	_mutex.lock()
	_refused[source] = reason
	_mutex.unlock()
	return ERR_SKIP


func _tail_texture(chain: CtexChain, level: int) -> CompressedTexture2D:
	var image := chain.read_tail(level)
	if image == null:
		return null
	# The name holds the content, not the date: inside an exported pack every date is 0.
	var data := image.get_data()
	var name := "%s|%d|%d|%d|%d" % [chain.path, level, chain.width, chain.height, hash(data)]
	var file_path := tail_folder.path_join(name.md5_text() + ".ctex")
	var bytes := chain.tail_file(level, data)
	# All of it is compared: a crash or a bad disk can leave a file of the right length with wrong bytes.
	if FileAccess.get_file_as_bytes(file_path) != bytes and not _write_tail(bytes, file_path):
		return null
	var texture := CompressedTexture2D.new()
	return texture if texture.load(file_path) == OK else null


# Written under a private name and then renamed, so another thread never sees half a file.
func _write_tail(bytes: PackedByteArray, file_path: String) -> bool:
	DirAccess.make_dir_recursive_absolute(tail_folder)
	var temporary := "%s.%d" % [file_path, OS.get_thread_caller_id()]
	if not CtexChain._store(temporary, bytes):
		DirAccess.remove_absolute(temporary)
		return false
	return DirAccess.rename_absolute(temporary, file_path) == OK


## True when a shader depends on the real size of a texture or on absolute level numbers.
static func shader_needs_full_size(code: String) -> bool:
	return not size_dependent_names(code).is_empty()


## The names given as first argument to the calls that read real sizes or absolute levels (`textureSize`,
## `texelFetch`, `textureLod`...). An argument that is not a plain name comes back as "*": it may be any.
static func size_dependent_names(code: String) -> PackedStringArray:
	var calls := RegEx.create_from_string("\\b(?:textureSize|texelFetch|texelFetchOffset|textureLod|textureProjLod|textureQueryLod|textureQueryLevels|textureGather)\\s*\\(\\s*(?:([A-Za-z_]\\w*)\\s*(?=[,)]))?")
	var names := PackedStringArray()
	for call: RegExMatch in calls.search_all(code):
		var called := call.get_string(1)
		if called.is_empty():
			called = "*"
		if not names.has(called):
			names.append(called)
	return names
