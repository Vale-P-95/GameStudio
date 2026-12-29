## The chewed plants: one at a time, for a while, never for good.
extends GdUnitTestSuite


func test_one_tonic_takes_the_place_of_the_other() -> void:
	var tonic := Tonic.new()
	assert_bool(tonic.take(&"tidewort")).is_true()
	assert_float(tonic.factor("stamina_regen")).is_equal(1.25)
	assert_bool(tonic.take(&"limpetwort")).is_true()
	assert_float(tonic.factor("stamina_regen")).is_equal(1.0)
	assert_float(tonic.factor("climb_grip")).is_equal(1.5)


func test_it_wears_off_and_leaves_no_trace() -> void:
	var tonic := Tonic.new()
	tonic.take(&"harbour_holly")
	assert_bool(tonic.tick(239.0)).is_false()
	assert_float(tonic.factor("damage_taken")).is_equal(0.9)
	assert_bool(tonic.tick(2.0)).is_true()
	assert_float(tonic.factor("damage_taken")).is_equal(1.0)


func test_healing_herbs_are_not_chewed() -> void:
	assert_bool(Tonic.new().take(&"herbs")).is_false()


func test_every_plant_is_a_consumable_of_the_kit() -> void:
	var catalog := ItemCatalog.new()
	for id: StringName in Tonic.EFFECTS:
		var item := catalog.get_consumable(id)
		assert_object(item).is_not_null()
		assert_int(item.kit_max).is_equal(2)
