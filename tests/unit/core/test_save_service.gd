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
