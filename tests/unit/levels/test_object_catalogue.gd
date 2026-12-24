extends GdUnitTestSuite
## The catalogue of objects can be split: one file for each theme beside the shared one.

const DIR := "user://test_catalogue"


func before_test() -> void:
	DirAccess.make_dir_recursive_absolute(DIR + "/land_objects")


func after_test() -> void:
	for file in [
		"land_objects/pier.json", "land_objects/notes.txt", "land_objects", "land_objects.json"
	]:
		DirAccess.remove_absolute(DIR.path_join(file))
	DirAccess.remove_absolute(DIR)


func test_the_files_of_the_folder_join_the_catalogue() -> void:
	_write("land_objects.json", '{"kinds": {"barn": {"kit": "barn"}}}')
	_write("land_objects/pier.json", '{"kinds": {"pier": {"kit": "pier"}, "barn": {"kit": "x"}}}')
	_write("land_objects/notes.txt", "not a catalogue")

	var kinds := ObjectPlacer.load_kinds(DIR + "/land_objects.json")

	assert_array(kinds.keys()).contains_exactly_in_any_order(["barn", "pier"])
	assert_str(kinds["barn"]["kit"]).is_equal("barn")


func test_a_catalogue_without_a_folder_reads_as_before() -> void:
	_write("alone.json", '{"kinds": {"barn": {"kit": "barn"}}}')

	assert_array(ObjectPlacer.load_kinds(DIR + "/alone.json").keys()).is_equal(["barn"])

	DirAccess.remove_absolute(DIR + "/alone.json")


func _write(file: String, text: String) -> void:
	var out := FileAccess.open(DIR.path_join(file), FileAccess.WRITE)
	out.store_string(text)
	out.close()
