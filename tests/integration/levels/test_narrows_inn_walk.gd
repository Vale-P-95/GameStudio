extends GdUnitTestSuite
## Wren goes up to the beds of the inn and comes down, with her real controller.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")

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


## Up the stairs of the inn to the beds and down again: she gets there, and none of the timbers of
## the roof stands in the way of her body (Valerio hit a slanting brace at the top of the stairs).
func test_no_timber_stands_in_her_way_to_the_beds_of_the_inn() -> void:
	# From afar the inn is only its pictures: here the real room is needed.
	get_tree().call_group(NearTextures.GROUP, &"fetch_now")
	var beams := _level.find_child("LocandaTetto*", true, false) as MeshInstance3D
	assert_object(beams).is_not_null()
	var timber := beams.mesh.generate_triangle_mesh()
	var back := beams.global_transform.affine_inverse()
	var hall := Vector3(20.6, 23.0, -62.7)
	var landing := Vector3(14.2, 26.52, -62.7)
	var beds := Vector3(14.2, 26.52, -57.0)
	var wren := _wren_at(hall)
	await PhysicsTicks.run(self, 20)
	var hits: PackedStringArray = []
	for goal: Vector3 in [landing, beds, landing, hall]:
		for i in 300:
			var way := (goal - wren.global_position) * Vector3(1.0, 0.0, 1.0)
			if way.length() < 0.3:
				break
			wren.camera_rig.yaw = MovementMath.yaw_of(way)
			wren.input.move = Vector2(0.0, -minf(1.0, way.length()))
			await get_tree().physics_frame
			var side := way.normalized().cross(Vector3.UP) * 0.25
			for shift: Vector3 in [Vector3.ZERO, side, -side]:
				var foot := wren.global_position + shift + Vector3.UP * 0.3
				var head := foot + Vector3.UP * 1.3
				if not timber.intersect_segment(back * foot, back * head).is_empty():
					hits.append("%s" % wren.global_position)
		wren.input.move = Vector2.ZERO
		(
			assert_float(wren.global_position.distance_to(goal))
			. override_failure_message("lei in %s invece di %s" % [wren.global_position, goal])
			. is_less(0.9)
		)
	wren.free()
	assert_str("\n".join(hits)).is_empty()
