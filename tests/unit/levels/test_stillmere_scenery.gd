extends GdUnitTestSuite
## Every piece placed in Stillmere has its models, and the small scenery stays out of the way.

const LEVELS := "res://src/levels/stillmere/data/stillmere_levels.json"


func test_every_placed_piece_has_its_models() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LEVELS))
	for entry: Dictionary in data["pieces"]:
		var piece := String(entry["piece"])
		if piece == StillmereLevels.ALDER_PIECE:
			continue
		(
			assert_bool(ResourceLoader.exists("%s%s/%s.glb" % [StillmereLevels.DIR, piece, piece]))
			. override_failure_message("missing model for %s" % piece)
			. is_true()
		)


func test_scenery_clears_and_fades_name_placed_pieces() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LEVELS))
	var placed := {}
	for entry: Dictionary in data["pieces"]:
		placed[String(entry["piece"])] = true
	for piece: String in StillmereLevels.SEEN_UNTIL:
		(
			assert_bool(placed.has(piece))
			. override_failure_message("%s is not placed" % piece)
			. is_true()
		)
