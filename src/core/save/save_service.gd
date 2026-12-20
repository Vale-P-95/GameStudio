## Writes and reads versioned JSON save files.
##
## Pure logic plus a thin file layer, so tests can exercise `encode()`,
## `decode()` and `migrate()` without touching disk. Writes are atomic:
## the payload goes to `<file>.tmp` first and is renamed over the target,
## so a crash mid-write never leaves a half-written save.
class_name SaveService
extends RefCounted

## Bump when the save layout changes, and add a step to `migrate()`.
const CURRENT_VERSION := 1
const KEY_VERSION := "version"
const KEY_DATA := "data"

## Folder that holds the slots. Injected so tests can point elsewhere.
var save_dir: String


func _init(dir: String = "user://saves") -> void:
	save_dir = dir


## Returns the path of a slot file.
func slot_path(slot: int) -> String:
	return save_dir.path_join("slot_%d.json" % slot)


## Wraps `data` with the current version and returns JSON text.
func encode(data: Dictionary) -> String:
	return JSON.stringify({KEY_VERSION: CURRENT_VERSION, KEY_DATA: data}, "\t")


## Parses JSON text, migrates it to the current version and returns the data.
## Returns an empty Dictionary if the text is not a valid save.
func decode(text: String) -> Dictionary:
	var parsed: Variant = JSON.parse_string(text)
	if typeof(parsed) != TYPE_DICTIONARY:
		return {}
	var envelope: Dictionary = parsed
	if not envelope.has(KEY_VERSION) or not envelope.has(KEY_DATA):
		return {}
	if typeof(envelope[KEY_DATA]) != TYPE_DICTIONARY:
		return {}
	return migrate(int(envelope[KEY_VERSION]), envelope[KEY_DATA])


## Upgrades `data` saved with `from_version` to `CURRENT_VERSION`.
## Returns an empty Dictionary for versions newer than this build knows.
func migrate(from_version: int, data: Dictionary) -> Dictionary:
	if from_version > CURRENT_VERSION:
		return {}
	var result := data.duplicate(true)
	# Future steps go here, one per version:
	# if from_version < 2: result = _migrate_1_to_2(result)
	return result


## Writes `data` to a slot. Returns OK or the file error.
func save_slot(slot: int, data: Dictionary) -> Error:
	var err := DirAccess.make_dir_recursive_absolute(save_dir)
	if err != OK:
		return err
	var path := slot_path(slot)
	var tmp_path := path + ".tmp"
	var file := FileAccess.open(tmp_path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(encode(data))
	file.close()
	return DirAccess.rename_absolute(tmp_path, path)


## Reads a slot. Returns an empty Dictionary if it is missing or invalid.
func load_slot(slot: int) -> Dictionary:
	var path := slot_path(slot)
	if not FileAccess.file_exists(path):
		return {}
	return decode(FileAccess.get_file_as_string(path))


## True if a slot file exists.
func has_slot(slot: int) -> bool:
	return FileAccess.file_exists(slot_path(slot))
