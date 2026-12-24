extends GdUnitTestSuite
## Wren goes about with free hands; the player decides when the weapon comes out.


func test_holding_the_switch_button_draws_and_a_tap_switches() -> void:
	var input := PlayerInput.new()
	input.update_switch_button(true, 0.1)
	input.update_switch_button(false, 0.1)
	assert_bool(input.switch_weapon_pressed).is_true()
	assert_bool(input.weapon_toggle_pressed).is_false()

	input.update_switch_button(true, PlayerInput.STOW_HOLD)
	assert_bool(input.weapon_toggle_pressed).is_true()
	input.weapon_toggle_pressed = false
	input.update_switch_button(false, 0.1)
	assert_bool(input.switch_weapon_pressed).is_false()


func test_the_weapon_starts_stowed_and_announces_each_change() -> void:
	var player: Player = auto_free(Player.new())
	# Made with the player and only added to the tree by _ready, which never runs here.
	auto_free(player.get("_veil"))
	var seen: Array[bool] = []
	player.weapon_drawn_changed.connect(func(drawn: bool) -> void: seen.append(drawn))
	assert_bool(player.weapon_drawn).is_false()
	player.weapon_drawn = true
	player.weapon_drawn = true
	player.weapon_drawn = false
	assert_array(seen).is_equal([true, false])
