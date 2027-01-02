extends GdUnitTestSuite
## The textures of a place are held in full only with the eye near it.

const FOLDER := "res://assets/art/environments/narrows_porto/interni/"
const STONE := FOLDER + "pietra_scalpellata_colore.webp"
## Already small: it has no copy for far away.
const SALT := FOLDER + "sale_grosso_colore.webp"
const PLACE := AABB(Vector3.ZERO, Vector3(4, 3, 4))

var _eye: Camera3D
var _near: NearTextures
var _wall: ShaderMaterial


func before_test() -> void:
	_eye = auto_free(Camera3D.new())
	add_child(_eye)
	_eye.make_current()
	_eye.position = Vector3(2, 1, 100)
	_near = auto_free(NearTextures.new())
	_near.box = PLACE
	_wall = ShaderMaterial.new()
	_near.wear(_wall, &"albedo_map", STONE)
	add_child(_near)


func test_from_afar_the_small_copy_is_worn() -> void:
	await _wait(3)
	assert_str(_worn().resource_path).is_equal(NearTextures.far_path(STONE))
	assert_vector(_near.held()).is_equal(Vector2i(0, 1))


func test_coming_near_brings_the_full_one_and_going_away_frees_it() -> void:
	_eye.position = Vector3(2, 1, 10)
	await _wait_for(1)
	assert_str(_worn().resource_path).is_equal(STONE)
	_eye.position = Vector3(2, 1, 100)
	await _wait_for(0)
	assert_str(_worn().resource_path).is_equal(NearTextures.far_path(STONE))
	await _wait(2)
	assert_bool(ResourceLoader.has_cached(STONE)).is_false()


func test_turning_back_while_it_is_read_leaves_the_small_copy() -> void:
	_eye.position = Vector3(2, 1, 10)
	await _wait(1)
	_eye.position = Vector3(2, 1, 100)
	await _wait(120)
	assert_vector(_near.held()).is_equal(Vector2i(0, 1))
	assert_bool(ResourceLoader.has_cached(STONE)).is_false()


func test_two_places_can_ask_for_the_same_texture() -> void:
	var other: NearTextures = auto_free(NearTextures.new())
	other.box = PLACE
	var wall := ShaderMaterial.new()
	other.wear(wall, &"albedo_map", STONE)
	add_child(other)
	_eye.position = Vector3(2, 1, 10)
	await _wait_for(1)
	while other.held().x < 1:
		await get_tree().process_frame
	assert_object(wall.get_shader_parameter(&"albedo_map")).is_same(_worn())


func test_a_place_can_leave_while_its_texture_is_read() -> void:
	_eye.position = Vector3(2, 1, 10)
	await _wait(1)
	remove_child(_near)
	await _wait(3)
	assert_object(_near._asked).is_null()


func test_a_texture_without_a_small_copy_is_always_full() -> void:
	_near.wear(_wall, &"orm_map", SALT)
	assert_str((_wall.get_shader_parameter(&"orm_map") as Texture2D).resource_path).is_equal(SALT)
	assert_int(_near.held().y).is_equal(1)


func test_it_is_asked_for_in_time_and_let_go_farther_away() -> void:
	var asked := NearTextures.SEEN + 6.0 * NearTextures.LEAD
	assert_bool(NearTextures.wants(asked - 0.1, 6.0, false)).is_true()
	assert_bool(NearTextures.wants(asked + 0.1, 6.0, false)).is_false()
	assert_bool(NearTextures.wants(asked + 0.1, 6.0, true)).is_true()
	assert_bool(NearTextures.wants(asked + NearTextures.MARGIN + 0.1, 6.0, true)).is_false()
	assert_float(NearTextures.distance_to(PLACE, Vector3(2, 1, 2))).is_equal(0.0)
	assert_float(NearTextures.distance_to(PLACE, Vector3(2, 1, 14))).is_equal(10.0)


func test_every_large_texture_of_the_rooms_has_its_small_copy() -> void:
	for file in ResourceLoader.list_directory(FOLDER):
		if file.get_extension() != "webp" or file.contains("_altezza"):
			continue
		if file.begins_with("muro_conci") or file.begins_with("vimini"):
			continue  # no room wears them
		var small := ResourceLoader.exists(NearTextures.far_path(FOLDER + file))
		var message := file + ": tools/pipelines/copie_lontane.py"
		if not file.begins_with("sale_grosso"):
			assert_bool(small).override_failure_message(message).is_true()


func _worn() -> Texture2D:
	return _wall.get_shader_parameter(&"albedo_map")


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


## Waits until `full` textures are held in full, or fails.
func _wait_for(full: int) -> void:
	for i in 600:
		if _near.held().x == full:
			return
		await get_tree().process_frame
	fail("the textures did not change")
