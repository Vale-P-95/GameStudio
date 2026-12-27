## Writes and reads versioned JSON save files.
##
## Pure logic plus a thin file layer, so tests can exercise `encode()`,
## `decode()` and `migrate()` without touching disk. Writes are atomic:
## the payload goes to `<file>.tmp` first and is renamed over the target,
## so a crash mid-write never leaves a half-written save. The previous good
## save is kept as `<file>.bak` and read when the main file is invalid.
class_name SaveService
extends RefCounted

const SaveRead := preload("res://src/core/save/save_read.gd")
## Bump when the save layout changes, and add a step to `migrate()`.
const CURRENT_VERSION := 1
const KEY_VERSION := "version"
const KEY_DATA := "data"
const KEY_SAVED_AT := "saved_at"
## Number of slots the menus offer.
const SLOTS := 3

## Folder that holds the slots. Injected so tests can point elsewhere.
var save_dir: String
## Unix time source. Replace in tests to control the order of saves.
var clock: Callable = Time.get_unix_time_from_system


func _init(dir: String = "user://saves") -> void:
	save_dir = dir


## Returns the path of a slot file.
func slot_path(slot: int) -> String:
	return save_dir.path_join("slot_%d.json" % slot)


## Wraps `data` with the current version and the time, and returns JSON text.
func encode(data: Dictionary) -> String:
	var envelope := {KEY_VERSION: CURRENT_VERSION, KEY_SAVED_AT: clock.call(), KEY_DATA: data}
	return JSON.stringify(envelope, "\t")


## Parses JSON text, migrates it to the current version and returns the data.
## Returns an empty Dictionary if the text is not a valid save.
func decode(text: String) -> Dictionary:
	var envelope := _parse(text)
	if envelope.is_empty():
		return {}
	return migrate(int(envelope[KEY_VERSION]), envelope[KEY_DATA])


## Upgrades `data` saved with `from_version` to `CURRENT_VERSION`.
## Returns an empty Dictionary for versions below 1 or newer than this build knows.
func migrate(from_version: int, data: Dictionary) -> Dictionary:
	if from_version < 1 or from_version > CURRENT_VERSION:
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
	file.flush()
	err = file.get_error()
	file.close()
	if err == OK and _is_worth_keeping(path):
		err = DirAccess.copy_absolute(path, _backup_path(slot))
	if err == OK:
		err = DirAccess.rename_absolute(tmp_path, path)
	if err != OK:
		DirAccess.remove_absolute(tmp_path)
	return err


## Reads a slot. Returns an empty Dictionary if it is missing or invalid.
func load_slot(slot: int) -> Dictionary:
	var envelope := _parse_file(_readable_path(slot))
	if envelope.is_empty():
		return {}
	return migrate(int(envelope[KEY_VERSION]), envelope[KEY_DATA])


## True if a slot file (or its backup) exists.
func has_slot(slot: int) -> bool:
	return FileAccess.file_exists(slot_path(slot)) or FileAccess.file_exists(_backup_path(slot))


## Summary of a slot for the menus, or an empty Dictionary if there is no file.
## Keys: "ok" (bool), "land" (scene path), "saved_at" (unix time), "pages" (int).
func peek(slot: int) -> Dictionary:
	if not has_slot(slot):
		return {}
	var path := _readable_path(slot)
	var envelope := _parse_file(path)
	var data := {}
	if not envelope.is_empty():
		data = migrate(int(envelope[KEY_VERSION]), envelope[KEY_DATA])
	var journey := SaveRead.as_dict(data.get("journey"))
	return {
		"ok": not data.is_empty(),
		"land": SaveRead.as_text(journey.get("land")),
		"saved_at": int(_saved_at(path, envelope)),
		"pages": _count_pages(data),
	}


## Removes a slot with its backup and any unfinished write.
func delete_slot(slot: int) -> void:
	for path: String in [slot_path(slot), _backup_path(slot), slot_path(slot) + ".tmp"]:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)


## The most recently saved readable slot, or -1 if none.
func latest_slot() -> int:
	var latest := -1
	var latest_time := -INF
	for slot in SLOTS:
		var path := _readable_path(slot)
		var envelope := _parse_file(path)
		if envelope.is_empty():
			continue
		if migrate(int(envelope[KEY_VERSION]), envelope[KEY_DATA]).is_empty():
			continue
		var time := _saved_at(path, envelope)
		if time > latest_time:
			latest = slot
			latest_time = time
	return latest


func _backup_path(slot: int) -> String:
	return slot_path(slot) + ".bak"


## The main file, or the backup when the main one is missing or damaged. A save
## from a newer version is not damaged: it is never replaced by an older backup.
func _readable_path(slot: int) -> String:
	var path := slot_path(slot)
	if _is_worth_keeping(path) or _parse_file(_backup_path(slot)).is_empty():
		return path
	return _backup_path(slot)


## True if the file holds a save of this or of a newer version.
func _is_worth_keeping(path: String) -> bool:
	var envelope := _parse_file(path)
	return not envelope.is_empty() and int(envelope[KEY_VERSION]) >= 1


func _parse_file(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	return _parse(FileAccess.get_file_as_string(path))


## The envelope in `text`, or an empty Dictionary if it is not a save.
func _parse(text: String) -> Dictionary:
	var json := JSON.new()
	if json.parse(text) != OK or not json.data is Dictionary:
		return {}
	var envelope: Dictionary = json.data
	var version: Variant = envelope.get(KEY_VERSION)
	if not (version is int or version is float) or not envelope.get(KEY_DATA) is Dictionary:
		return {}
	return envelope


## Time of the save; saves made before it was stored use the file's own time.
func _saved_at(path: String, envelope: Dictionary) -> float:
	var stored := SaveRead.as_float(envelope.get(KEY_SAVED_AT), -1.0)
	return stored if stored >= 0.0 else float(FileAccess.get_modified_time(path))


func _count_pages(data: Dictionary) -> int:
	var entries := SaveRead.as_dict(SaveRead.as_dict(data.get("bestiary")).get("entries"))
	var count := 0
	for entry: Variant in entries.values():
		var state := SaveRead.as_int(SaveRead.as_dict(entry).get(Bestiary.KEY_STATE))
		if state >= Bestiary.State.CATALOGUED:
			count += 1
	return count
