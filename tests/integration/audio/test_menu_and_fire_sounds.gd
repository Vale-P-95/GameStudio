extends GdUnitTestSuite
## Sounds of the menus (W-15), of the dialogue pages and of the fires.


## Earlier suites leave their own menu sounds playing on the root of the tree.
func before_test() -> void:
	await await_idle_frame()
	await await_idle_frame()
	for player in get_tree().get_nodes_in_group(&"ui_sound"):
		player.free()


func test_a_menu_button_plays_the_confirm_on_the_ui_bus() -> void:
	var button: Button = auto_free(Button.new())
	add_child(button)
	UiSounds.click(button)
	button.pressed.emit()
	await await_idle_frame()
	await await_idle_frame()
	var players := get_tree().get_nodes_in_group(&"ui_sound")
	assert_int(players.size()).is_equal(1)
	var player := players[0] as AudioStreamPlayer
	assert_str(player.get_meta(&"sound")).is_equal("ui_confirm")
	assert_str(player.bus).is_equal("UI")
	assert_bool(player.playing).is_true()
	player.free()


func test_a_missing_sound_adds_no_player() -> void:
	var node: Node = auto_free(Node.new())
	add_child(node)
	UiSounds.play(node, "no_such_sound")
	await await_idle_frame()
	assert_int(get_tree().get_nodes_in_group(&"ui_sound").size()).is_equal(0)


func test_a_fire_crackles_in_a_loop_nearby_only() -> void:
	var holder: Node3D = auto_free(Node3D.new())
	add_child(holder)
	var spot := LandSpot.add_fire(holder, Vector3(1.0, 0.5, 0.0), 1)
	assert_bool(spot.playing).is_true()
	assert_bool((spot.stream as AudioStreamOggVorbis).loop).is_true()
	assert_float(spot.max_distance).is_less(25.0)
	assert_str(spot.bus).is_equal("Ambience")
