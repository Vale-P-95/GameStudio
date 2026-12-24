## Draw and stow sounds of the weapon families, timed on the change of hands.
extends GdUnitTestSuite


func test_every_carry_sound_has_takes_for_both_moves() -> void:
	for family: StringName in PlayerSounds.CARRY_SOUNDS:
		var stem: String = PlayerSounds.CARRY_SOUNDS[family][0]
		for move: String in ["draw", "stow"]:
			var format := PlayerSounds.WEAPON_DIR % ("%s_%s" % [stem, move])
			assert_object(Sfx.takes(format)).override_failure_message(format).is_not_null()


func test_delay_puts_the_peak_on_the_change_of_hands() -> void:
	assert_float(PlayerSounds.carry_delay(&"blade", true, 0.5)).is_equal_approx(0.36, 0.001)
	assert_float(PlayerSounds.carry_delay(&"flail", false, 0.5)).is_equal(0.0)
	assert_float(PlayerSounds.carry_delay(&"blade", true, 0.0)).is_equal(0.0)
