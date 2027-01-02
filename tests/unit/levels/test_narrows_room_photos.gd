extends GdUnitTestSuite
## From afar a room is its pictures laid on its shadow shape; near it is the real one, and only
## then its model and its light are in memory.

const ROOMS: Array[String] = [
	"res://src/levels/narrows_porto/casa_pescatori.tscn",
	"res://src/levels/narrows_porto/locanda_interno.tscn",
]
const HOUSE := ROOMS[0]
const FAR := Vector3(17.3, 12.0, 60.0)
const NEAR := Vector3(17.3, 12.0, -12.0)
const INSIDE := Vector3(17.3, 12.0, -29.0)

var _eye: Camera3D


func before_test() -> void:
	_eye = auto_free(Camera3D.new())
	add_child(_eye)
	_eye.make_current()
	_eye.position = FAR


func test_the_pictures_have_a_layer_for_each_place_they_are_taken_from() -> void:
	for scene in ROOMS:
		var photo := _built(scene).photo
		var count := photo.fronts.size() + photo.eyes.size() * RoomPhoto.FACES
		assert_int(photo.fronts.size()).is_between(1, RoomPhoto.MAX_FRONTS)
		assert_int(photo.eyes.size()).is_between(1, RoomPhoto.MAX_EYES)
		assert_int((load(photo.paint) as TextureLayered).get_layers()).is_equal(count)
		assert_int((load(photo.light) as TextureLayered).get_layers()).is_equal(
			count * RoomPhoto.LIGHTS
		)


func test_a_face_of_the_cube_is_square_to_itself() -> void:
	for which in RoomPhoto.FACES:
		var face := RoomPhoto.face(which)
		assert_vector(face.x.cross(face.y)).is_equal_approx(-face.z, Vector3.ONE * 0.001)


func test_from_afar_only_the_pictures_are_in_memory() -> void:
	var room := _built(HOUSE)
	add_child(room)
	await _wait(5)
	assert_bool(room.is_real()).is_false()
	assert_bool(_pictures(room).all(func(one: Node3D) -> bool: return one.visible)).is_true()
	assert_bool(ResourceLoader.has_cached(room.model)).is_false()


func test_coming_near_brings_the_real_room_and_going_away_frees_it() -> void:
	var room := _built(HOUSE)
	add_child(room)
	_eye.position = NEAR
	await _wait_for(room, true)
	assert_bool(_pictures(room).any(func(one: Node3D) -> bool: return one.visible)).is_false()
	for drawn: MeshInstance3D in _real_meshes(room):
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.get_surface_override_material(i) as ShaderMaterial
			# As a bool: an object that is asserted stays in the hands of gdUnit.
			assert_bool(worn.get_shader_parameter(&"layers") != null).is_true()
	var held := _held(room)
	_eye.position = FAR
	await _wait_for(room, false)
	await _wait(3)
	for one in held:
		assert_object(one.get_ref()).is_null()
	_eye.position = NEAR
	await _wait_for(room, true)


func test_there_is_never_a_frame_without_a_room() -> void:
	var room := _built(HOUSE)
	add_child(room)
	for at: Vector3 in [NEAR, FAR]:
		_eye.position = at
		for i in 200:
			await get_tree().process_frame
			assert_bool(_pictures(room)[0].visible).is_not_equal(room.is_real())


## Waiting for the disk took up to 146 ms in one frame, on the PC.
func test_an_eye_that_jumps_inside_does_not_stop_the_game() -> void:
	var room := _built(HOUSE)
	add_child(room)
	await _wait(2)
	_eye.position = INSIDE
	await _wait(2)
	assert_bool(room.is_real()).is_false()
	assert_bool(_pictures(room)[0].visible).is_true()
	await _wait_for(room, true)


func test_a_jump_of_wren_next_to_the_room_is_covered_until_it_is_real() -> void:
	var wren: Node3D = auto_free(Node3D.new())
	wren.add_to_group(&"player")
	add_child(wren)
	wren.position = FAR
	var room := _built(HOUSE)
	add_child(room)
	await _wait(2)
	assert_bool(PaintWarmup.is_missing_something(get_tree())).is_false()
	wren.position = INSIDE
	_eye.position = INSIDE
	assert_bool(PaintWarmup.is_missing_something(get_tree())).is_true()
	await PaintWarmup.over(self)
	assert_bool(room.is_real()).is_true()


func test_turning_back_while_it_is_read_leaves_the_pictures() -> void:
	var room := _built(HOUSE)
	add_child(room)
	_eye.position = NEAR
	await _wait(2)
	_eye.position = FAR
	await _wait(200)
	assert_bool(room.is_real()).is_false()
	assert_bool(ResourceLoader.has_cached(room.model)).is_false()


func test_a_tool_that_wants_it_all_gets_the_real_room_with_its_full_textures() -> void:
	var room := _built(HOUSE)
	add_child(room)
	await _wait(2)
	get_tree().call_group(NearTextures.GROUP, &"fetch_now")
	assert_bool(room.is_real()).is_true()
	var near: NearTextures = room.find_children("*", "NearTextures", false, false)[0]
	assert_int(near.held().x).is_equal(near.held().y)


func _built(scene: String) -> LitRoom:
	return auto_free((load(scene) as PackedScene).instantiate())


func _pictures(room: LitRoom) -> Array:
	return room.find_children("*", "MeshInstance3D", false, false).filter(
		func(one: MeshInstance3D) -> bool: return one.material_override != null
	)


func _real_meshes(room: LitRoom) -> Array:
	return room.find_children("*", "MeshInstance3D", true, false).filter(
		func(one: MeshInstance3D) -> bool:
			return one.layers == LitRoom.ROOM_LAYER and one.material_override == null
	)


## In a function of its own: here nothing keeps them alive but the room.
func _held(room: LitRoom) -> Array[WeakRef]:
	var held: Array[WeakRef] = []
	for drawn: MeshInstance3D in _real_meshes(room):
		held.append(weakref(drawn.mesh))
		var worn := drawn.get_surface_override_material(0) as ShaderMaterial
		held.append(weakref(worn.get_shader_parameter(&"layers")))
		held.append(weakref(worn))
		var small: Variant = worn.get_shader_parameter(&"albedo_map")
		if small != null:
			held.append(weakref(small))
	return held


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


func _wait_for(room: LitRoom, real: bool) -> void:
	for i in 2000:
		if room.is_real() == real:
			return
		await get_tree().process_frame
	fail("the room did not change")
