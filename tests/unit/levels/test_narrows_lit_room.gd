extends GdUnitTestSuite

const ROOMS: Array[String] = [
	"res://src/levels/narrows_porto/casa_pescatori.tscn",
	"res://src/levels/narrows_porto/rimessa_interno.tscn",
	"res://src/levels/narrows_porto/loggia_interno.tscn",
	"res://src/levels/narrows_porto/locanda_interno.tscn",
]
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


func test_the_sway_of_the_shadows_dies_away_with_distance() -> void:
	assert_float(RoomFire.sway_seen_from(0.0)).is_equal(1.0)
	assert_float(RoomFire.sway_seen_from(RoomFire.SWAY_SEEN.x)).is_equal(1.0)
	assert_float(RoomFire.sway_seen_from(RoomFire.SWAY_SEEN.y)).is_equal(0.0)


func test_how_far_the_eye_is_from_a_room() -> void:
	var room := AABB(Vector3.ZERO, Vector3(6.0, 3.0, 7.0))
	assert_float(LitRoom.distance_to(room, Vector3(3.0, 1.6, 3.0))).is_equal(0.0)
	assert_float(LitRoom.distance_to(room, Vector3(3.0, 1.6, 16.0))).is_equal(9.0)
	assert_float(LitRoom.distance_to(room, Vector3(-4.0, 1.6, 9.0))).is_equal(4.0)


func test_the_sun_draws_the_shapes_of_a_room_only_from_near() -> void:
	var near := LitRoom.layers_seen_from(LitRoom.NEAR * 0.9)
	var farther := LitRoom.layers_seen_from(LitRoom.SUN_NEAR * 0.9)
	var far := LitRoom.layers_seen_from(LitRoom.SUN_NEAR * 1.1)
	assert_int(near & LitRoom.NEAR_LAYER).is_not_equal(0)
	assert_int(near & LitRoom.SUN_LAYER).is_not_equal(0)
	assert_int(farther & LitRoom.NEAR_LAYER).is_equal(0)
	assert_int(farther & LitRoom.SUN_LAYER).is_not_equal(0)
	# The fire of the room goes on throwing them from anywhere.
	assert_int(far).is_equal(LitRoom.SHAPE_LAYER)
	# In the shade of the cliff the sun leaves them out, and the open sky from near does not.
	assert_int(LitRoom.layers_in_shade(farther)).is_equal(LitRoom.SHAPE_LAYER)
	assert_int(LitRoom.layers_in_shade(near)).is_equal(
		LitRoom.SHAPE_LAYER | LitRoom.NEAR_IN_SHADE_LAYER
	)


func test_the_room_takes_the_place_of_pieces_that_exist() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	var names: Dictionary[String, bool] = {}
	for piece: Dictionary in data["pezzi"]:
		names[piece["nome"]] = true
	for scene in ROOMS:
		for title in _room(scene).replaces:
			assert_bool(names.has(title)).override_failure_message(title).is_true()


func test_every_material_of_the_room_has_its_look() -> void:
	for scene in ROOMS:
		var room := _room(scene)
		var built: Node = auto_free((load(room.model) as PackedScene).instantiate())
		for drawn: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
			for i in drawn.mesh.get_surface_count():
				var worn := drawn.mesh.surface_get_material(i).resource_name
				assert_bool(room.looks.has(worn)).override_failure_message(scene + worn).is_true()
		for look: RoomLook in room.looks.values():
			if not look.texture.is_empty():
				var file := TEXTURES % [look.texture, "colore"]
				assert_bool(ResourceLoader.exists(file)).override_failure_message(file).is_true()


func test_the_bounced_light_has_a_layer_for_each_source() -> void:
	for scene in ROOMS:
		var layers := load(_room(scene).layers) as TextureLayered
		assert_int(layers.get_layers()).is_equal(2 + LitRoom.SUN_HOURS.size())


func test_the_shader_looks_at_every_opening_of_the_room() -> void:
	for scene in ROOMS:
		var room := _room(scene)
		assert_int(room.opening_at.size()).is_equal(room.opening_half.size())
		assert_int(room.opening_at.size()).is_between(1, LitRoom.OPENINGS)


func test_each_candle_has_its_flame_on_the_wick() -> void:
	var candles: CandleFlames = auto_free(CandleFlames.new())
	candles.wicks = [Vector3(1, 2, 3), Vector3(4, 5, 6)]
	add_child(candles)
	assert_int(candles.multimesh.instance_count).is_equal(2)
	var flame := CandleFlames.on_the_wick(candles.wicks[1], 1)
	assert_float(flame.origin.x).is_equal(4.0)
	assert_float(flame.origin.y).is_between(5.0, 5.0 + CandleFlames.SIZE.y)


func _room(scene: String) -> LitRoom:
	return auto_free((load(scene) as PackedScene).instantiate())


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
