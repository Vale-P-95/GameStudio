extends GdUnitTestSuite

const ROOM := "res://src/levels/narrows_porto/casa_pescatori.tscn"
const LAYOUT := "res://src/levels/narrows_porto/data/porto_grigio.json"
const TEXTURES := "res://assets/art/environments/narrows_porto/%s_%s.webp"
const SECONDS := 60.0
const STEP := 0.05


func test_layers_of_the_sun_meet_without_a_jump() -> void:
	assert_vector(LitRoom.layers_of(5.0)).is_equal(Vector3(0, 1, 0))
	assert_vector(LitRoom.layers_of(23.0)).is_equal(Vector3(5, 5, 0))
	var before := LitRoom.layers_of(LitRoom.SUN_HOURS[2] - 0.0001)
	var after := LitRoom.layers_of(LitRoom.SUN_HOURS[2])
	assert_float(before.y).is_equal(after.x)
	assert_float(before.z).is_equal_approx(1.0, 0.001)
	assert_float(after.z).is_equal_approx(0.0, 0.001)


func test_the_sun_enters_only_while_it_faces_the_openings() -> void:
	assert_float(LitRoom.enters(LitRoom.SUN_ENTERS.x)).is_equal(0.0)
	assert_float(LitRoom.enters(12.0)).is_equal(1.0)
	assert_float(LitRoom.enters(LitRoom.SUN_ENTERS.y)).is_equal(0.0)


func test_the_fire_breathes_within_bounds_and_always_the_same_way() -> void:
	var low := INF
	var high := -INF
	var jump := 0.0
	var last := RoomFire.level_at(0.0, 3, 0.46)
	for i in int(SECONDS / STEP):
		var now := RoomFire.level_at(i * STEP, 3, 0.46)
		assert_float(now).is_equal(RoomFire.level_at(i * STEP, 3, 0.46))
		low = minf(low, now)
		high = maxf(high, now)
		jump = maxf(jump, absf(now - last))
		last = now
	assert_float(low).is_greater_equal(0.62)
	assert_float(high).is_less_equal(1.25)
	assert_float(high - low).is_greater(0.2)
	assert_float(jump).is_less(0.2)


func test_the_room_takes_the_place_of_pieces_that_exist() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	var names: Dictionary[String, bool] = {}
	for piece: Dictionary in data["pezzi"]:
		names[piece["nome"]] = true
	var room: LitRoom = auto_free((load(ROOM) as PackedScene).instantiate())
	for title in room.replaces:
		assert_bool(names.has(title)).override_failure_message(title).is_true()


func test_every_material_of_the_room_has_its_look() -> void:
	var room: LitRoom = auto_free((load(ROOM) as PackedScene).instantiate())
	var built: Node = auto_free(room.model.instantiate())
	for drawn: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.mesh.surface_get_material(i).resource_name
			assert_bool(room.looks.has(worn)).override_failure_message(worn).is_true()
	for look: RoomLook in room.looks.values():
		if not look.texture.is_empty():
			assert_bool(ResourceLoader.exists(TEXTURES % [look.texture, "colore"])).is_true()


func test_the_bounced_light_has_a_layer_for_each_source() -> void:
	var room: LitRoom = auto_free((load(ROOM) as PackedScene).instantiate())
	assert_int(room.layers.get_layers()).is_equal(2 + LitRoom.SUN_HOURS.size())


func test_wren_leaves_the_shade_of_the_open_air_at_the_door() -> void:
	var room := AABB(Vector3.ZERO, Vector3(6.0, 3.0, 6.0))
	assert_float(LitRoom.outdoors_at(room, Vector3(3.0, 1.0, 7.0))).is_equal(1.0)
	assert_float(LitRoom.outdoors_at(room, Vector3(3.0, 5.0, 3.0))).is_equal(1.0)
	assert_float(LitRoom.outdoors_at(room, Vector3(3.0, 1.0, 3.0))).is_equal(LitRoom.SHELTER)
	assert_float(LitRoom.outdoors_at(room, Vector3(3.0, 1.0, 5.5))).is_between(
		LitRoom.SHELTER + 0.01, 0.99
	)


func test_wren_keeps_more_of_the_moon_than_of_the_sunset() -> void:
	assert_float(LitRoom.shelter_at(18.4)).is_equal(LitRoom.SHELTER)
	assert_float(LitRoom.shelter_at(21.5)).is_equal(LitRoom.SHELTER_AT_NIGHT)
	assert_float(LitRoom.shelter_at(2.0)).is_equal(LitRoom.SHELTER_AT_NIGHT)
