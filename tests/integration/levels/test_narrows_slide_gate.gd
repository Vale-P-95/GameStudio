extends GdUnitTestSuite
## The gate at the foot of the slide: two unequal leaves that open from the quarry only.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const PATIENCE := 400
const REACHED := 0.3

var _level: NarrowsZone


func before() -> void:
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)


func after() -> void:
	_level.free()


func _wren_at(at: Vector3) -> Player:
	var wren: Player = PLAYER.instantiate()
	wren.read_device_input = false
	wren.position = at + Vector3.UP * 0.1
	_level.add_child(wren)
	NarrowsPorto.welcome(wren)
	return wren


func _go(wren: Player, goal: Vector3) -> void:
	for i in PATIENCE:
		var way := (goal - wren.global_position) * Vector3(1.0, 0.0, 1.0)
		if way.length() < REACHED:
			break
		wren.camera_rig.yaw = MovementMath.yaw_of(way)
		wren.input.move = Vector2(0.0, -1.0)
		await get_tree().physics_frame
	wren.input.move = Vector2.ZERO


func _assert_near(wren: Player, goal: Vector3, what: String) -> void:
	(
		assert_float(wren.global_position.distance_to(goal))
		. override_failure_message("%s: sta in %s" % [what, wren.global_position])
		. is_less(0.7)
	)


func _stopper(from: Vector3, to: Vector3) -> Object:
	var ray := PhysicsRayQueryParameters3D.create(from, to, 1)
	return _level.get_world_3d().direct_space_state.intersect_ray(ray).get("collider")


## Who comes down the slide finds it barred from inside: it opens, the two leaves stand out of her
## way, and they are solid where they stand.
func test_gate_of_the_slide_opens_its_two_leaves_out_of_the_way() -> void:
	var gate := _level.gates[0]
	var shut: Node3D = _level.get_node("Cancello").find_child("AnteChiuse", true, false)
	var ajar: Node3D = _level.get_node("Cancello").find_child("AnteAperte", true, false)
	assert_bool(shut.visible).is_true()
	assert_bool(ajar.visible).is_false()
	gate.open()
	await PhysicsTicks.run(self, 3)
	assert_bool(shut.visible).is_false()
	assert_bool(ajar.visible).is_true()
	# The small leaf is drawn on the side of the yard, the wide one on the side of the quarry.
	var drawn: AABB = (ajar as MeshInstance3D).get_aabb()
	assert_float(drawn.position.x).is_between(38.2, 38.8)
	assert_float(drawn.end.x).is_between(43.3, 43.8)
	assert_object(_stopper(Vector3(42.0, 4.5, -6.0), Vector3(42.0, 4.7, -4.2))).is_same(gate)
	assert_object(_stopper(Vector3(39.5, 4.5, -8.8), Vector3(39.5, 4.5, -9.9))).is_same(gate)
	var corners: Array[Vector3] = [
		Vector3(42.0, 3.5, -7.4), Vector3(39.2, 3.5, -9.4), Vector3(38.0, 3.5, -5.4)
	]
	var wren := _wren_at(corners[0])
	for i in range(1, corners.size()):
		await _go(wren, corners[i])
		_assert_near(wren, corners[i], "cancello, tappa %d" % i)
	await _go(wren, Vector3(42.4, 3.5, -5.4))
	_assert_near(wren, Vector3(42.4, 3.5, -5.4), "di nuovo nella cava, accanto all'anta larga")
	wren.free()
