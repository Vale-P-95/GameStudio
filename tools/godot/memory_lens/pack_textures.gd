## Asks the import for BC7 on the pictures of the models, extracted by Godot or not, which stay
## uncompressed in video memory when nobody opens them in the editor. BC7 takes a quarter of the
## memory of RGBA8. The pictures on disk are not touched, and neither are the files in git: only
## the .import files that the import itself wrote.
##
## Usage: godot --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd -- \
##   [--write | --undo] [part of the path]...
## Without --write it only counts. After --write or --undo run the import once
## (`godot --path . --import`): it reads the changed files again. Pictures already done are
## skipped, so it can be run after every update.
extends SceneTree

const KINDS: Array[String] = ["png", "jpg", "webp"]
## Written by the import next to the pictures it takes out of a model.
const EXTRACTED := "generator_parameters={"
## Not every picture of a model has that mark, and some are loaded by the code on their own, so
## all of this folder is packed...
const MODELS := "res://assets/art/"
## ...but the pictures the game does not load,
const NOT_LOADED: Array[String] = [
	"/concept/", "/render/", "/review/", "/textures/", "/maps/", "/scripts/"
]
## the masks, that already take one byte for each pixel, and the small maps read as data.
const MASK := "Mask_"
const DATA_LIST := "res://tools/ci/texture_data_maps.txt"
const PLAIN: Dictionary[String, String] = {
	"compress/mode": "0",
	"compress/high_quality": "false",
	"compress/normal_map": "0",
}
## Normal maps keep their three channels (2: not treated as normals), as the shaders read them now.
const PACKED: Dictionary[String, String] = {
	"compress/mode": "2",
	"compress/high_quality": "true",
	"compress/normal_map": "2",
}
## Without the smaller levels a picture flickers from afar, masks included.
const NO_LEVELS: Dictionary[String, String] = {"mipmaps/generate": "false"}
const LEVELS: Dictionary[String, String] = {"mipmaps/generate": "true"}
const MODEL_KINDS: Array[String] = ["glb", "gltf"]

static var _data := PackedStringArray()


func _init() -> void:
	var parts: Array[String] = []
	var write := false
	var undo := false
	for arg in OS.get_cmdline_user_args():
		if arg == "--write":
			write = true
		elif arg == "--undo":
			undo = true
		else:
			parts.append(arg)
	var from := PACKED if undo else PLAIN
	var to := PLAIN if undo else PACKED
	var found := 0
	for path in _imports("res://assets"):
		if not _wanted(path, parts):
			continue
		var text := FileAccess.get_file_as_string(path)
		var packs := _belongs(path, text) and _has(text, from)
		var levels := not undo and _on_model(path, text) and _has(text, NO_LEVELS)
		if not packs and not levels:
			continue
		found += 1
		if packs:
			text = turned(text, from, to)
		if levels:
			text = turned(text, NO_LEVELS, LEVELS)
		if write or undo:
			_store(path, text)
	var closed := models_with_pictures_inside("res://assets")
	if write:
		for model in closed:
			# The fingerprint is not enough here: only a missing scene is imported again.
			DirAccess.remove_absolute(_scene_of(model))
			_forget(model)
	print("pack_textures: %d models hold their pictures uncompressed" % closed.size())
	print("pack_textures: %d pictures %s" % [found, "changed" if write or undo else "to pack"])
	quit(0)


## The pictures taken out of the models that are still uncompressed: the .import paths.
static func unpacked() -> Array[String]:
	var found: Array[String] = []
	for path in _imports("res://assets"):
		var text := FileAccess.get_file_as_string(path)
		if _belongs(path, text) and _has(text, PLAIN):
			found.append(path)
	return found


## `text` with the settings `from` replaced by `to`.
static func turned(
	text: String, from: Dictionary[String, String], to: Dictionary[String, String]
) -> String:
	for key: String in from:
		text = text.replace("\n%s=%s\n" % [key, from[key]], "\n%s=%s\n" % [key, to[key]])
	return text


static func _has(text: String, settings: Dictionary[String, String]) -> bool:
	for key: String in settings:
		if not text.contains("\n%s=%s\n" % [key, settings[key]]):
			return false
	return true


## True for the .import at `path`, with that `text`, of a picture seen on a model.
static func _belongs(path: String, text: String) -> bool:
	return _on_model(path, text) and (text.contains(EXTRACTED) or not path.contains(MASK))


static func _on_model(path: String, text: String) -> bool:
	if path in _data_maps():
		return false
	if text.contains(EXTRACTED):
		return true
	return (
		path.begins_with(MODELS)
		and not NOT_LOADED.any(func(part: String) -> bool: return path.contains(part))
	)


static func _data_maps() -> PackedStringArray:
	if _data.is_empty():
		for line in FileAccess.get_file_as_string(DATA_LIST).split("\n", false):
			_data.append("res://" + line.strip_edges())
	return _data


static func _wanted(path: String, parts: Array[String]) -> bool:
	if parts.is_empty():
		return true
	for part in parts:
		if path.contains(part):
			return true
	return false


func _store(path: String, text: String) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		push_error("pack_textures: cannot write %s" % path)
		return
	file.store_string(text)
	_forget(path.get_basename())


## Without its fingerprint a file is imported again whatever the cache of the editor remembers.
static func _forget(source: String) -> void:
	var mark := "%s-%s.md5" % [source.get_file(), source.md5_text()]
	DirAccess.remove_absolute("res://.godot/imported".path_join(mark))


## On a new copy some models are imported before their pictures, and Godot then closes the
## pictures uncompressed inside the scene. They have pictures beside them, "<model>_T_...", that
## the scene does not ask for.
static func models_with_pictures_inside(folder: String) -> Array[String]:
	var found: Array[String] = []
	for sub in DirAccess.get_directories_at(folder):
		found.append_array(models_with_pictures_inside(folder.path_join(sub)))
	var files := DirAccess.get_files_at(folder)
	for file in files:
		if not file.get_extension() in MODEL_KINDS:
			continue
		var start := file.get_basename() + "_T_"
		var beside := false
		for other in files:
			beside = beside or (other.begins_with(start) and other.get_extension() in KINDS)
		if beside and not _asks_for(folder.path_join(file), folder.path_join(start)):
			found.append(folder.path_join(file))
	return found


## Where the import keeps `model`, or "" if it was never imported.
static func _scene_of(model: String) -> String:
	var config := ConfigFile.new()
	if config.load(model + ".import") != OK:
		return ""
	return config.get_value("remap", "path", "")


## True if the imported `model` loads a picture whose path starts with `start`, or is not imported.
static func _asks_for(model: String, start: String) -> bool:
	var scene := _scene_of(model)
	if not FileAccess.file_exists(scene):
		return true
	for needed in ResourceLoader.get_dependencies(scene):
		if needed.contains(start):
			return true
	return false


static func _imports(folder: String) -> Array[String]:
	var found: Array[String] = []
	for sub in DirAccess.get_directories_at(folder):
		found.append_array(_imports(folder.path_join(sub)))
	for file in DirAccess.get_files_at(folder):
		if file.get_extension() == "import" and file.get_basename().get_extension() in KINDS:
			found.append(folder.path_join(file))
	return found
