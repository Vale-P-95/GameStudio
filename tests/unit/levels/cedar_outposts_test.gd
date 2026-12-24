extends GdUnitTestSuite


func test_merge_adds_lists_paint_paths_and_kinds() -> void:
	var data := {"objects": [{"k": "a"}], "paths": {"road": {}}, "yard_paint": {"earth": []}}
	(
		CedarOutposts
		. merge(
			data,
			{
				"objects": [{"k": "b"}],
				"earth": [[0, 0, 1, 1]],
				"paths": {"spur": {}, "road": {"kind": "trail"}},
				"kinds": {"b": {}},
			}
		)
	)
	assert_int(data["objects"].size()).is_equal(2)
	assert_int(data["yard_paint"]["earth"].size()).is_equal(1)
	assert_array(data["paths"].keys()).contains_exactly_in_any_order(["road", "spur"])
	assert_dict(data["paths"]["road"]).is_empty()
	assert_dict(data[CedarOutposts.KINDS_KEY]).contains_keys(["b"])


func test_every_outpost_file_is_a_json_object() -> void:
	for file: String in DirAccess.get_files_at(CedarOutposts.DIR):
		if file.get_extension() != "json":
			continue
		var text := FileAccess.get_file_as_string(CedarOutposts.DIR + file)
		assert_bool(JSON.parse_string(text) is Dictionary).is_true()
