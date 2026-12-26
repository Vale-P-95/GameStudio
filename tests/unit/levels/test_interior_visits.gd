## Doors between the open level and the furnished rooms (InteriorVisits).
extends GdUnitTestSuite

const OBJECTS := "res://src/levels/hollow_plains/data/hollow_plains_objects.json"


func test_every_door_with_a_room_leads_to_one_that_opens_outside() -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	var kinds := ObjectPlacer.load_kinds(OBJECTS)
	var found := 0
	for kind: String in kinds:
		for door: Dictionary in kinds[kind].get("doors", []) + kinds[kind].get("ways", []):
			if not door.has("room"):
				continue
			found += 1
			assert_bool(rooms.has(door["room"])).is_true()
			var ways: Array = rooms[door["room"]]["exits"].map(
				func(exit: Dictionary) -> String: return exit["to"]
			)
			assert_array(ways).contains([String(door.get("way", InteriorRoom.OUTSIDE))])
	assert_int(found).is_greater_equal(16)


## Doors of the mill, of the round granaries and of the paper makers, each with its own room.
func test_the_mill_the_granaries_and_the_bindery_open_on_their_rooms(
	path: String,
	kind: String,
	room: String,
	_test_parameters := [
		[OBJECTS, "windmill_stone", "windmill_base"],
		[OBJECTS, "windmill_stone", "windmill_top"],
		[OBJECTS, "windmill_wood", "hp_post_mill"],
		[OBJECTS, "row_house_4x1_a", "hp_row_parlour"],
		[OBJECTS, "row_house_4x1_b", "hp_row_workroom"],
		[
			"res://src/levels/hollow_plains/data/zones/granai.json",
			"granary_round_a",
			"granary_room"
		],
		[
			"res://src/levels/scrivenhold/data/scrivenhold_objects.json",
			"hold_paper_bindery",
			"paper_shop"
		],
		[
			"res://src/levels/scrivenhold/data/scrivenhold_objects.json",
			"hold_mill_house",
			"sh_lock_keeper"
		],
	]
) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var entry: Dictionary = data["kinds"][kind]
	var doors: Array = (entry.get("doors", []) + entry.get("ways", [])).filter(
		func(d: Dictionary) -> bool: return d.get("room", "") == room
	)
	assert_array(doors).has_size(1)
	var exits: Array = InteriorRoom.load_data()["rooms"][room]["exits"]
	var name_out: String = doors[0].get("way", "outside")
	(
		assert_bool(exits.any(func(e: Dictionary) -> bool: return e["to"] == name_out))
		. override_failure_message("%s has no way %s" % [room, name_out])
		. is_true()
	)


func test_the_doorstep_is_in_front_of_the_middle_of_the_leaf() -> void:
	var door := {"at": [1.0, 0.5, 2.0], "yaw": 90.0, "width": 1.0}
	var step := InteriorVisits.doorstep(door)
	assert_vector(step.origin).is_equal_approx(
		Vector3(1.0 + InteriorVisits.STEP_OUT, 0.5, 1.5), Vector3.ONE * 0.001
	)


func test_a_door_above_some_stairs_has_its_step_on_the_ground() -> void:
	var door := {"at": [0.0, 0.5, 2.0], "yaw": 0.0, "width": 1.0, "step": 1.7, "drop": 0.5}
	assert_vector(InteriorVisits.doorstep(door).origin).is_equal_approx(
		Vector3(0.5, 0.0, 3.7), Vector3.ONE * 0.001
	)


func test_nothing_is_offered_away_from_the_doors() -> void:
	var player: CharacterBody3D = auto_free(CharacterBody3D.new())
	add_child(player)
	var visits: InteriorVisits = auto_free(InteriorVisits.new())
	visits.setup(player, null, [])
	add_child(visits)
	assert_str(String(visits.offered())).is_empty()
	assert_str(String(visits.current_room)).is_equal("outside")


func test_in_and_out_brings_back_to_the_same_door() -> void:
	var player: CharacterBody3D = auto_free(CharacterBody3D.new())
	player.collision_layer = 2
	var collider := CollisionShape3D.new()
	collider.shape = SphereShape3D.new()
	player.add_child(collider)
	add_child(player)
	var building: Node3D = auto_free(Node3D.new())
	add_child(building)
	var visits: InteriorVisits = auto_free(InteriorVisits.new())
	visits.fade_time = 0.0
	visits.setup(player, null, [building])
	add_child(visits)
	var door := {"at": [0, 0, 3], "yaw": 0.0, "width": 1.0, "room": "bakery"}
	visits.add_building(building, [door])
	player.position = InteriorVisits.doorstep(door).origin
	await _settle()
	assert_str(String(visits.offered())).is_equal("bakery")
	await visits.use_door()
	assert_str(String(visits.current_room)).is_equal("bakery")
	assert_bool((visits.get("_door_close") as AudioStreamPlayer).playing).is_true()
	assert_float(player.position.y).is_less(-300.0)
	assert_bool(building.visible).is_false()
	var way := visits.find_child("Exit_outside", true, false) as Area3D
	player.global_position = way.global_position
	await _settle()
	await visits.use_door()
	assert_str(String(visits.current_room)).is_equal("outside")
	assert_bool(building.visible).is_true()
	var back := InteriorVisits.doorstep(door).origin
	assert_float(player.position.distance_to(back)).is_less(0.2)


func test_the_camera_is_kept_out_of_the_door_only_where_there_is_space() -> void:
	var player: CharacterBody3D = auto_free(CharacterBody3D.new())
	add_child(player)
	var visits: InteriorVisits = auto_free(InteriorVisits.new())
	visits.setup(player, null, [])
	add_child(visits)
	for inside: float in [1.3, 2.0]:
		var room: InteriorRoom = auto_free(InteriorRoom.new())
		visits.add_child(room)
		var way := {"to": "outside", "at": [0.0, 0.0, 2.7], "arrive": [0.0, 0.0, inside]}
		visits.call("_close_perimeter", room, {"size": [6.0, 6.0, 3.0], "exits": [way]})
		var board := room.find_child("DoorCurtain", true, false) as Node3D
		assert_bool(board != null).is_equal(inside < 2.0)
		if board != null:
			var face := board.position.z - InteriorVisits.WALL * 0.5
			assert_float(face).is_equal_approx(2.7 - InteriorVisits.DOOR_GAP, 0.001)


func test_waking_up_at_the_spawn_point_leaves_the_room() -> void:
	var player: CharacterBody3D = auto_free(CharacterBody3D.new())
	player.collision_layer = 2
	var collider := CollisionShape3D.new()
	collider.shape = SphereShape3D.new()
	player.add_child(collider)
	add_child(player)
	var building: Node3D = auto_free(Node3D.new())
	add_child(building)
	var visits: InteriorVisits = auto_free(InteriorVisits.new())
	visits.fade_time = 0.0
	visits.setup(player, null, [building])
	add_child(visits)
	var door := {"at": [0, 0, 3], "yaw": 0.0, "width": 1.0, "room": "bakery"}
	visits.add_building(building, [door])
	player.position = InteriorVisits.doorstep(door).origin
	await _settle()
	await visits.use_door()
	assert_bool(building.visible).is_false()
	player.global_position = Vector3(50.0, 0.0, 50.0)
	await get_tree().process_frame
	await get_tree().process_frame
	assert_str(String(visits.current_room)).is_equal("outside")
	assert_bool(building.visible).is_true()


func test_between_two_doors_of_a_corner_the_nearest_one_answers() -> void:
	var player: CharacterBody3D = auto_free(CharacterBody3D.new())
	player.collision_layer = 2
	var collider := CollisionShape3D.new()
	collider.shape = SphereShape3D.new()
	player.add_child(collider)
	add_child(player)
	var building: Node3D = auto_free(Node3D.new())
	add_child(building)
	var visits: InteriorVisits = auto_free(InteriorVisits.new())
	visits.setup(player, null, [building])
	add_child(visits)
	var one := {"at": [0, 0, 0], "yaw": 0.0, "width": 1.0, "room": "bakery"}
	var other := one.merged({"at": [0.9, 0, 0], "room": "herbalist"}, true)
	visits.add_building(building, [one, other])
	for door: Dictionary in [one, other]:
		player.position = InteriorVisits.doorstep(door).origin
		await _settle()
		assert_str(String(visits.offered())).is_equal(door["room"])


func _settle() -> void:
	for i in 4:
		await get_tree().physics_frame


func test_the_second_street_door_leads_back_to_its_own_step() -> void:
	var player: CharacterBody3D = auto_free(CharacterBody3D.new())
	player.collision_layer = 2
	var collider := CollisionShape3D.new()
	collider.shape = SphereShape3D.new()
	player.add_child(collider)
	add_child(player)
	var building: Node3D = auto_free(Node3D.new())
	add_child(building)
	var visits: InteriorVisits = auto_free(InteriorVisits.new())
	visits.fade_time = 0.0
	visits.setup(player, null, [building])
	add_child(visits)
	var front := {"at": [0, 0, 3], "yaw": 0.0, "width": 1.0, "room": "ev_corner_shop"}
	var side := front.merged({"at": [4, 0, 0], "yaw": 90.0, "way": "outside_side"}, true)
	visits.add_building(building, [front, side])
	player.position = InteriorVisits.doorstep(side).origin
	await _settle()
	await visits.use_door()
	var way := visits.find_child("Exit_outside_side", true, false) as Area3D
	var near := player.global_position.distance_to(way.global_position)
	assert_float(near).is_less(2.5)
	player.global_position = way.global_position
	await _settle()
	await visits.use_door()
	assert_str(String(visits.current_room)).is_equal("outside")
	var back := InteriorVisits.doorstep(side).origin
	assert_float(player.position.distance_to(back)).is_less(0.2)


func test_every_listed_house_opens_on_its_rooms(
	paths: Array,
	_test_parameters := [
		[[EightValesWorld.ROOMS_PATH, EightValesWorld.OBJECTS_PATH]],
		[[NarrowsWorld.ROOMS_PATH, NarrowsWorld.OBJECTS_PATH]],
		[[CedarDeepWorld.ROOMS_PATH, CedarDeepWorld.OBJECTS_PATH]],
	]
) -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(paths[0]))
	var kinds := ObjectPlacer.load_kinds(paths[1])
	for kind: String in table["kinds"]:
		var ways := HouseRooms.ways_of(table, kind + "_0", Vector2.ZERO, kinds[kind]["doors"])
		assert_array(ways).has_size((table["kinds"][kind] as Array).size())
		for way: Dictionary in ways:
			if not way.has("room"):
				continue
			var exits: Array = rooms[way["room"]]["exits"]
			var name_out: String = way.get("way", "outside")
			(
				assert_bool(exits.any(func(e: Dictionary) -> bool: return e["to"] == name_out))
				. is_true()
			)


func test_the_elders_house_is_found_by_where_it_stands() -> void:
	var table: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(EightValesWorld.ROOMS_PATH)
	)
	var door := [{"at": [0, 0, 1], "yaw": 0.0, "width": 1.0}]
	# The elders live in the red house of the upper terrace, the weaver in the one of the lane below.
	var layout: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(EightValesWorld.DATA_DIR + "eight_vales_layout.json")
	)
	var red := (layout["objects"] as Array).filter(
		func(house: Dictionary) -> bool: return house["k"] == "mountain_house_red"
	)
	assert_array(red).has_size(2)
	red.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["y"] < b["y"])
	var lane := Vector2(red[0]["x"], red[0]["z"])
	var shelf := Vector2(red[1]["x"], red[1]["z"])
	var on_shelf := HouseRooms.ways_of(table, "mountain_house_red_1", shelf, door)
	var in_lane := HouseRooms.ways_of(table, "mountain_house_red_0", lane, door)
	assert_str(on_shelf[0]["room"]).is_equal("ev_elders_house")
	assert_str(in_lane[0]["room"]).is_equal("ev_weaver_house")
	assert_array(HouseRooms.ways_of(table, "mill_0", Vector2.ZERO, door)).is_empty()


func test_the_two_round_houses_open_on_two_different_rooms() -> void:
	var table: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(CedarDeepWorld.ROOMS_PATH)
	)
	var door := [{"at": [0, 0, 1], "yaw": 0.0, "width": 1.0}]
	var east := HouseRooms.ways_of(table, "forest_great_ring_house_0", Vector2(-3.46, 377.66), door)
	var west := HouseRooms.ways_of(
		table, "forest_great_ring_house_1", Vector2(-42.35, 389.55), door
	)
	assert_str(east[0]["room"]).is_equal("cd_ring_east")
	assert_str(west[0]["room"]).is_equal("cd_ring_west")


func test_the_two_loggers_houses_open_on_two_different_rooms() -> void:
	var table: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(CedarDeepWorld.ROOMS_PATH)
	)
	var door := [{"at": [0, 0, 1], "yaw": 0.0, "width": 1.0}]
	var kind := "forest_loggers_house"
	var by_cedar := HouseRooms.ways_of(table, kind + "_0", Vector2(-40.0, 395.5), door)
	var on_edge := HouseRooms.ways_of(table, kind + "_1", Vector2(-26.6, 365.4), door)
	assert_str(by_cedar[0]["room"]).is_equal("cd_infirmary")
	assert_str(on_edge[0]["room"]).is_equal("cd_hearth_school")


func test_two_pink_houses_side_by_side_open_on_two_different_rooms() -> void:
	var table: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(NarrowsWorld.ROOMS_PATH)
	)
	var door := [{"at": [0, 0, 1], "yaw": 0.0, "width": 1.0}]
	var kind := "coast_house_pink"
	var lower := HouseRooms.ways_of(table, kind + "_0", Vector2(64.2, -8.6), door)
	var next_to_it := HouseRooms.ways_of(table, kind + "_1", Vector2(70.8, 3.6), door)
	assert_str(lower[0]["room"]).is_equal("nr_pink_house")
	assert_str(next_to_it[0]["room"]).is_equal("nr_lee_house")


func test_the_wings_of_scrivenhold_with_a_room_stand_in_the_city() -> void:
	var table: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(ScrivenholdWorld.ROOMS_PATH)
	)
	var layout: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://src/levels/scrivenhold/data/scrivenhold_layout.json")
	)
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	var door := [{"at": [0, 0, 1], "yaw": 0.0, "width": 1.0}]
	for place: Dictionary in table["places"]:
		var spot := Vector2(place["x"], place["z"])
		var found: Array = layout["objects"].filter(
			func(o: Dictionary) -> bool:
				return o["k"] == place["k"] and spot.distance_to(Vector2(o["x"], o["z"])) < 0.5
		)
		assert_int(found.size()).override_failure_message(str(place)).is_equal(1)
		var ways := HouseRooms.ways_of(table, place["k"] + "_0", spot, door)
		assert_bool(rooms.has(ways[0]["room"])).is_true()
