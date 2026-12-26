extends GdUnitTestSuite

const ROOM_COUNT := 115


func _sample() -> Dictionary:
	return {
		"rooms":
		{
			"shop": {"exits": [{"to": "outside", "at": [0, 0, 2], "arrive": [0, 0, 1]}]},
			"cellar": {"exits": [{"to": "shop", "at": [0, 0, 0], "arrive": [1, 0, 0]}]},
			"attic": {"exits": [{"to": "nowhere", "at": [0, 0, 0]}]},
		}
	}


func test_data_file_has_every_room_and_sound_links() -> void:
	var data := InteriorRoom.load_data()
	assert_array(InteriorRoom.room_ids(data)).has_size(ROOM_COUNT)
	assert_array(InteriorRoom.validate(data)).is_empty()


func test_missing_file_returns_empty_data() -> void:
	assert_dict(InteriorRoom.load_data("res://does/not/exist.json")).is_empty()


func test_validate_reports_broken_links() -> void:
	(
		assert_array(InteriorRoom.validate(_sample()))
		. contains_exactly_in_any_order(
			[
				"cellar -> shop: no way back",
				"attic -> nowhere: cannot be reached",
				"attic -> nowhere: unknown room",
			]
		)
	)


func test_unknown_room_is_refused() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	assert_bool(room.build(&"nowhere", _sample())).is_false()


func test_arrival_looks_away_from_the_way_in() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room.with_environment = false
	assert_bool(room.build(&"bakery_loft", InteriorRoom.load_data())).is_true()
	var exit := room.get_node("Exit_bakery") as Area3D
	var spot := room.arrival(&"bakery")
	var away := spot.origin - exit.position
	assert_float(away.x * -spot.basis.z.x + away.z * -spot.basis.z.z).is_greater(0.0)


func test_cutaway_hides_and_restores_the_ceiling() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room.with_environment = false
	room.build(&"inn_landing", InteriorRoom.load_data())
	var ceiling := room.find_child("Ceiling", true, false) as Node3D
	room.set_cutaway(true)
	assert_bool(ceiling.visible).is_false()
	room.set_cutaway(false)
	assert_bool(ceiling.visible).is_true()


func test_daylight_follows_the_hour_and_keeps_the_fires() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room.build(&"inn_common", InteriorRoom.load_data())
	var beam := float(InteriorRoom.mood_of(&"inn_common").get("beam", 1.0))
	assert_dict(room._hearth_lights).is_not_empty()
	var fire: OmniLight3D = room._hearth_lights.keys()[0]
	var before := fire.light_energy
	room.set_daylight(Color.WHITE, 0.0)
	assert_bool((room.get_node("Daylight0") as SpotLight3D).visible).is_false()
	assert_bool((room.get_node("Shafts") as MeshInstance3D).visible).is_false()
	assert_float(fire.light_energy).is_equal(before)
	room.set_daylight(Color.WHITE, 0.5)
	assert_float((room.get_node("Daylight0") as SpotLight3D).light_energy).is_equal_approx(
		2.5 * beam, 0.001
	)


func test_lanterns_burn_lower_at_midday_than_at_night() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room.build(&"inn_common", InteriorRoom.load_data())
	assert_array(room._candles).is_not_empty()
	room.set_daylight(Color.WHITE, 0.0)
	var night := room._candles[0].light_energy
	room.set_daylight(Color.WHITE, 1.0)
	assert_float(room._candles[0].light_energy).is_less(night)


func test_every_room_has_its_light_in_one_land() -> void:
	var known := [
		"fire",
		"lamp_day",
		"day",
		"beam",
		"beam_color",
		"slope",
		"shade",
		"shade_level",
		"exposure",
		"lights"
	]
	var data := InteriorRoom.load_data()
	var listed: Array[String] = []
	for file in ResourceLoader.list_directory(InteriorRoom.MOOD_DIR):
		if file.get_extension() != "json":
			continue
		var land := InteriorRoom.load_data(InteriorRoom.MOOD_DIR.path_join(file))
		for key: String in land["land"]:
			assert_array(known + ["grade"]).contains([key])
		for id: String in land["rooms"]:
			assert_array(listed).not_contains([id])
			listed.append(id)
			for key: String in land["rooms"][id]:
				assert_array(known).contains([key])
			for index: String in land["rooms"][id].get("lights", {}):
				assert_int(int(index)).is_less((data["rooms"][id]["lights"] as Array).size())
	var ids: Array[String] = []
	ids.assign(InteriorRoom.room_ids(data).map(func(id: StringName) -> String: return String(id)))
	assert_array(listed).contains_exactly_in_any_order(ids)


func test_a_beam_from_a_hatch_has_width_and_a_lost_window_has_none() -> void:
	var data := {
		"rooms":
		{
			"bakery_loft":
			{
				"windows":
				[
					{"pos": [0.0, 3.0, 0.4], "dir": [0.0, -1.0, 0.0], "size": [1.0, 1.0]},
					{"pos": [0.0, 0.75, 0.01], "dir": [0.0, 0.0, 1.0], "size": [1.1, 1.32]},
				]
			}
		}
	}
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room._add_daylight(data["rooms"]["bakery_loft"]["windows"])
	assert_array(room._day_lights).has_size(1)
	assert_float(room._shafts.mesh.get_aabb().size.x).is_greater(0.5)
	assert_vector(-room._day_lights[0].basis.z).is_equal_approx(Vector3.DOWN, Vector3.ONE * 0.01)


func test_loose_objects_can_be_reached_and_say_what_they_allow() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room.with_environment = false
	room.build(&"inn_common", InteriorRoom.load_data())
	var props := room.get_node("Props")
	assert_int(props.get_child_count()).is_greater(20)
	for body: RigidBody3D in props.get_children():
		assert_bool(body.freeze).is_true()
		assert_int(body.collision_layer & InteriorRoom.PROP_LAYER).is_not_equal(0)
		assert_array([&"take", &"move", &"examine"]).contains([body.get_meta(&"action")])
		assert_bool(body.get_meta(&"action") == &"take").is_equal(body.has_meta(&"item_id"))


func test_every_room_only_uses_known_objects() -> void:
	var kinds := InteriorRoom.load_data(InteriorRoom.PROPS_PATH)
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	for id: String in rooms:
		for entry: Dictionary in rooms[id].get("props", []):
			assert_bool(kinds.has(entry["name"])).is_true()


func test_every_arrival_has_a_floor_under_it() -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	var world: Node3D = auto_free(Node3D.new())
	add_child(world)
	var bare: Array[String] = []
	for id: String in rooms:
		var path := "%s/%s/%s_collision.glb" % [InteriorRoom.ASSET_DIR, id, id]
		var walls := (load(path) as PackedScene).instantiate() as Node3D
		world.add_child(walls)
		await get_tree().physics_frame
		await get_tree().physics_frame
		for exit: Dictionary in rooms[id]["exits"]:
			var at: Array = exit["arrive"]
			var spot := Vector3(float(at[0]), float(at[1]), float(at[2]))
			var ray := PhysicsRayQueryParameters3D.create(
				spot + Vector3.UP * 0.3, spot + Vector3.DOWN * 0.5
			)
			if world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty():
				bare.append("%s <- %s" % [id, exit["to"]])
		world.remove_child(walls)
		walls.free()
	assert_array(bare).is_empty()
