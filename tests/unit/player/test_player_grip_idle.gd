extends GdUnitTestSuite
## Which standing clip each weapon family uses.


func test_every_catalog_family_has_a_grip_idle() -> void:
	for family: String in ["blade", "twin", "maul", "flail", "hook", "sling", "crossbow"]:
		var clip := PlayerAnimator.idle_clip(StringName(family), &"Idle")
		assert_str(String(clip)).override_failure_message(family).is_not_equal("Idle")


func test_the_pole_idles_with_a_free_arm() -> void:
	# The two-handed library idle left the left hand open in the air and laid the haft
	# through the coat: HaftCarry holds the pole over the plain idle instead.
	assert_str(String(PlayerAnimator.idle_clip(&"pole", &"Idle"))).is_equal("Idle")


func test_unknown_family_keeps_the_plain_idle() -> void:
	assert_str(String(PlayerAnimator.idle_clip(&"lute", &"Idle"))).is_equal("Idle")
