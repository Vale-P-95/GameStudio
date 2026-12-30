extends GdUnitTestSuite
## Wren picks a thing up with her real controller: she walks to it, it is hers when the hand
## closes, and she is free again.

const PLAYER := preload("res://src/gameplay/player/player.tscn")
const GROUND := Vector3(20.0, 1.0, 20.0)

var _wren: Player
var _taken := 0


func before_test() -> void:
	var ground := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = GROUND
	shape.shape = box
	ground.add_child(shape)
	ground.position.y = -GROUND.y * 0.5
	add_child(ground)
	auto_free(ground)
	_wren = auto_free(PLAYER.instantiate())
	_wren.read_device_input = false
	add_child(_wren)
	_taken = 0
	for i in 20:
		await get_tree().physics_frame


func _take() -> void:
	_taken += 1


func test_she_walks_up_to_a_thing_and_takes_it_once() -> void:
	var at := Vector3(0.4, 0.08, -1.5)
	var done: bool = await PickUp.play(_wren, at, _take)
	assert_bool(done).is_true()
	assert_int(_taken).is_equal(1)
	assert_bool(_wren.read_device_input).is_true()
	if _wren.real_wren != null:
		var away := Vector2(_wren.position.x - at.x, _wren.position.z - at.z).length()
		assert_float(away).is_less(0.65)


func test_a_blow_before_the_hand_closes_leaves_the_thing_there() -> void:
	if _wren.real_wren == null:
		return
	get_tree().create_timer(0.4).timeout.connect(
		func() -> void: _wren._set_state(Player.State.HURT)
	)
	var done: bool = await PickUp.play(_wren, Vector3(0.0, 0.08, -0.5), _take)
	assert_bool(done).is_false()
	assert_int(_taken).is_equal(0)
	assert_bool(_wren.read_device_input).is_true()
