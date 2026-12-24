extends GdUnitTestSuite
## Which standing clip each weapon family uses.


func test_the_blade_and_the_sling_have_a_grip_idle() -> void:
	for family: String in ["blade", "sling"]:
		var clip := PlayerAnimator.idle_clip(StringName(family), &"Idle")
		assert_str(String(clip)).override_failure_message(family).is_not_equal("Idle")


func test_hafted_and_paired_weapons_idle_with_free_arms() -> void:
	# The library two-handed idles bent both wrists and crossed the coat: HaftCarry
	# holds these over the plain idle.
	for family: String in ["pole", "maul", "flail", "hook", "twin", "crossbow"]:
		var clip := PlayerAnimator.idle_clip(StringName(family), &"Idle")
		assert_str(String(clip)).override_failure_message(family).is_equal("Idle")


func test_unknown_family_keeps_the_plain_idle() -> void:
	assert_str(String(PlayerAnimator.idle_clip(&"lute", &"Idle"))).is_equal("Idle")
