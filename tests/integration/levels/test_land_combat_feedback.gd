extends GdUnitTestSuite
## Every land gives blows their hit-stop and shake: a land without
## CombatFeedback (or with two) fails here. The same goes for the HUD, which
## holds the sling crosshair, the prompts and the hints.

const LEVELS := "res://src/levels"


func _lands() -> Array[String]:
	var lands: Array[String] = []
	for folder in DirAccess.get_directories_at(LEVELS):
		for file in DirAccess.get_files_at("%s/%s" % [LEVELS, folder]):
			if file.ends_with("_world.tscn"):
				lands.append("%s/%s/%s" % [LEVELS, folder, file])
	return lands


func test_every_land_has_one_combat_feedback_on_the_players_camera() -> void:
	var lands := _lands()
	assert_int(lands.size()).is_greater_equal(3)
	for path in lands:
		var land: Node = (load(path) as PackedScene).instantiate()
		land.set("with_player", true)
		add_child(land)
		await get_tree().process_frame
		var found := land.find_children("*", "", true, false).filter(
			func(node: Node) -> bool: return node is CombatFeedback
		)
		assert_array(found).override_failure_message("%s: CombatFeedback" % path).has_size(1)
		if not found.is_empty():
			var feedback := found[0] as CombatFeedback
			var player: Node = land.get("player")
			assert_object(feedback.camera).is_same(player.get_node("CameraRig/MainCamera"))
		land.free()


func test_every_land_has_one_hud_that_follows_the_player() -> void:
	for path in _lands():
		var land: Node = (load(path) as PackedScene).instantiate()
		land.set("with_player", true)
		add_child(land)
		await get_tree().process_frame
		var huds := land.find_children("*", "Hud", true, false)
		assert_array(huds).override_failure_message("%s: Hud" % path).has_size(1)
		if not huds.is_empty():
			assert_object((huds[0] as Hud).player).is_same(land.get("player"))
		land.free()
