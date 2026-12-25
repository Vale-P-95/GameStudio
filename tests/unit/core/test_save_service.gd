extends GdUnitTestSuite

const TEST_DIR := "user://test_saves"

var _service: SaveService


func before_test() -> void:
	_service = SaveService.new(TEST_DIR)


func after_test() -> void:
	if not DirAccess.dir_exists_absolute(TEST_DIR):
		return
	for file in DirAccess.get_files_at(TEST_DIR):
		DirAccess.remove_absolute(TEST_DIR.path_join(file))
	DirAccess.remove_absolute(TEST_DIR)


func test_encode_decode_round_trip() -> void:
	# JSON has one number type: integers come back as floats, so store floats.
	var data := {"bestiary": {"hodag": {"catalogued": true}}, "count": 3.0}
	var decoded := _service.decode(_service.encode(data))
	assert_dict(decoded).is_equal(data)


func test_decode_rejects_invalid_json() -> void:
	assert_dict(_service.decode("not json")).is_empty()


func test_decode_rejects_missing_envelope() -> void:
	assert_dict(_service.decode(JSON.stringify({"bestiary": {}}))).is_empty()


func test_decode_rejects_future_version() -> void:
	var text := JSON.stringify(
		{SaveService.KEY_VERSION: SaveService.CURRENT_VERSION + 1, SaveService.KEY_DATA: {}}
	)
	assert_dict(_service.decode(text)).is_empty()


func test_save_and_load_slot() -> void:
	var data := {"player": {"health": 42.0}}
	assert_int(_service.save_slot(2, data)).is_equal(OK)
	assert_bool(_service.has_slot(2)).is_true()
	assert_dict(_service.load_slot(2)).is_equal(data)


func test_save_leaves_no_temp_file() -> void:
	_service.save_slot(0, {"a": 1})
	assert_bool(FileAccess.file_exists(_service.slot_path(0) + ".tmp")).is_false()


func test_load_missing_slot_is_empty() -> void:
	assert_dict(_service.load_slot(9)).is_empty()


func _write(path: String, text: String) -> void:
	DirAccess.make_dir_recursive_absolute(TEST_DIR)
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()


func _sample(land: String) -> Dictionary:
	return {
		"journey": {"land": land, "spot": [1.0, 2.0, 3.0]},
		"bestiary": {"entries": {"a": {"state": 3}, "b": {"state": 1}, "c": {"state": 4}}},
	}


func test_decode_rejects_version_below_one() -> void:
	var text := JSON.stringify({SaveService.KEY_VERSION: 0, SaveService.KEY_DATA: {"a": 1}})
	assert_dict(_service.decode(text)).is_empty()


func test_peek_missing_slot_is_empty() -> void:
	assert_dict(_service.peek(1)).is_empty()


func test_peek_summarises_save() -> void:
	_service.clock = func() -> float: return 1000.0
	_service.save_slot(1, _sample("res://land.tscn"))
	assert_dict(_service.peek(1)).is_equal(
		{"ok": true, "land": "res://land.tscn", "saved_at": 1000, "pages": 2}
	)


func test_peek_old_save_uses_file_time() -> void:
	var envelope := {SaveService.KEY_VERSION: 1, SaveService.KEY_DATA: _sample("x")}
	_write(_service.slot_path(0), JSON.stringify(envelope))
	var info := _service.peek(0)
	assert_bool(info["ok"]).is_true()
	assert_int(info["saved_at"]).is_equal(FileAccess.get_modified_time(_service.slot_path(0)))


func test_peek_damaged_and_newer_are_not_ok() -> void:
	_write(_service.slot_path(0), "{ half")
	var newer := {SaveService.KEY_VERSION: 99, SaveService.KEY_DATA: {"a": 1}}
	_write(_service.slot_path(1), JSON.stringify(newer))
	assert_bool(_service.peek(0)["ok"]).is_false()
	assert_bool(_service.peek(1)["ok"]).is_false()
	assert_int(_service.latest_slot()).is_equal(-1)


func test_damaged_save_falls_back_to_backup() -> void:
	_service.save_slot(0, {"n": 1.0})
	_service.save_slot(0, {"n": 2.0})
	_write(_service.slot_path(0), "garbage")
	assert_dict(_service.load_slot(0)).is_equal({"n": 1.0})
	# Saving over a damaged file must not replace the good backup with it.
	_service.save_slot(0, {"n": 3.0})
	_write(_service.slot_path(0), "garbage")
	assert_dict(_service.load_slot(0)).is_equal({"n": 1.0})


func test_newer_save_is_not_replaced_by_backup() -> void:
	_service.save_slot(0, {"n": 1.0})
	_service.save_slot(0, {"n": 2.0})
	var newer := {SaveService.KEY_VERSION: 99, SaveService.KEY_DATA: {"n": 9}}
	_write(_service.slot_path(0), JSON.stringify(newer))
	assert_dict(_service.load_slot(0)).is_empty()


func test_latest_slot_is_the_most_recent() -> void:
	_service.clock = func() -> float: return 200.0
	_service.save_slot(2, {"a": 1})
	_service.clock = func() -> float: return 100.0
	_service.save_slot(0, {"a": 1})
	assert_int(_service.latest_slot()).is_equal(2)


func test_delete_slot_removes_save_and_backup() -> void:
	_service.save_slot(0, {"a": 1})
	_service.save_slot(0, {"a": 2})
	_service.delete_slot(0)
	assert_bool(_service.has_slot(0)).is_false()
	assert_dict(_service.peek(0)).is_empty()
