extends GdUnitTestSuite

## The three small folk who stay in one place (S-PP2..4).


func _wren_at(at: Vector3) -> Node3D:
	var wren := auto_free(Node3D.new()) as Node3D
	add_child(wren)
	wren.global_position = at
	return wren


func test_each_of_the_small_folk_has_a_body_and_its_clips() -> void:
	for creature: String in ["domovoj", "donna_muschio", "klabautermann"]:
		var dweller := auto_free(LittleDweller.create(creature, Vector3.ZERO, 0.0)) as LittleDweller
		add_child(dweller)
		var clips: AnimationPlayer = dweller.find_children("*", "AnimationPlayer", true, false)[0]
		for clip: StringName in [LittleDweller.IDLE, LittleDweller.TALK, LittleDweller.BOW]:
			assert_bool(clips.has_animation(clip)).is_true()


func test_a_missing_model_leaves_the_spot_empty_and_the_land_goes_on() -> void:
	var nobody: Array[LittleDweller] = []
	await (
		assert_error(
			func() -> void: nobody.append(LittleDweller.create("nobody", Vector3.ZERO, 0.0))
		)
		. is_push_error(
			(
				"Creature missing, the land goes on without it: %s"
				% (LittleDweller.MODEL % ["nobody", "nobody"])
			)
		)
	)
	assert_int(nobody.size()).is_equal(1)
	add_child(auto_free(nobody[0]) as LittleDweller)
	nobody[0].advance(0.1, null, 12.0)
	assert_bool(nobody[0].shows()).is_false()


func test_the_caulker_spirit_is_out_at_night_and_gone_when_looked_at_closely() -> void:
	var spirit := (
		auto_free(LittleDweller.create("klabautermann", Vector3.ZERO, 0.0)) as LittleDweller
	)
	spirit.night_only = true
	spirit.shy_radius = 7.0
	add_child(spirit)
	spirit.advance(0.1, _wren_at(Vector3(0.0, 0.0, 20.0)), 12.0)
	assert_bool(spirit.shows()).is_false()
	spirit.advance(0.1, _wren_at(Vector3(0.0, 0.0, 20.0)), 23.0)
	assert_bool(spirit.shows()).is_true()
	spirit.advance(0.1, _wren_at(Vector3(0.0, 0.0, 3.0)), 23.0)
	assert_bool(spirit.shows()).is_false()


func test_each_keeps_its_things_by_its_side() -> void:
	for creature: String in LittleDweller.THINGS:
		var dweller := auto_free(LittleDweller.create(creature, Vector3.ZERO, 0.0)) as LittleDweller
		add_child(dweller)
		assert_object(dweller.get_node_or_null(LittleDweller.THINGS[creature])).is_not_null()


func test_their_chosen_sounds_are_in_the_game() -> void:
	for format: String in LittleDweller.VOICES.values() + [LittleDweller.KNOCK]:
		assert_object(Sfx.takes(format)).is_not_null()
