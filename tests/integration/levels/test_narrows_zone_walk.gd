extends GdUnitTestSuite
## Wren goes round the three new places of The Narrows (the greybox) with her real controller:
## every new route there and back on foot, the hoist and the raft with her on board, and the gate of
## the slide that opens from the quarry only.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const HARBOUR := "res://src/levels/narrows_porto/data/porto_grigio.json"
const REACHED := 0.35
const STUCK_TICKS := 90
const HEIGHT_SLACK := 0.4
const TRIP_TICKS := 1500


class Walk:
	extends RefCounted
	var title := ""
	var wren: Player
	var corners: Array[Vector3] = []
	var next := 1
	var nearest := INF
	var still := 0
	var fault := ""

	func is_over() -> bool:
		return fault != "" or next >= corners.size()

	func step() -> void:
		var way := (corners[next] - wren.global_position) * Vector3(1.0, 0.0, 1.0)
		if way.length() < REACHED:
			next += 1
			nearest = INF
			wren.input.move = Vector2.ZERO
			return
		still = 0 if way.length() < nearest - 0.02 else still + 1
		nearest = minf(nearest, way.length())
		if still > STUCK_TICKS:
			fault = "ferma in %s, andando a %s" % [wren.global_position, corners[next]]
		elif wren.state != Player.State.MOVE:
			fault = "mossa %s in %s" % [Player.State.keys()[wren.state], wren.global_position]
		if fault != "":
			wren.input.move = Vector2.ZERO
			return
		wren.camera_rig.yaw = MovementMath.yaw_of(way)
		wren.input.move = Vector2(0.0, -1.0)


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


func _walk_all(back: bool) -> void:
	var harbour: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HARBOUR))
	var walks: Array[Walk] = []
	for title: String in _level.data["percorsi"]:
		if harbour["percorsi"].has(title):
			continue
		var route: Dictionary = _level.data["percorsi"][title]
		var walk := Walk.new()
		walk.title = title
		for corner: Array in route["punti"]:
			walk.corners.append(NarrowsPorto.point_of(corner))
		walk.corners[-1].y = route["arrivo"]
		if back:
			walk.corners.reverse()
		walk.wren = _wren_at(walk.corners[0])
		for other in walks:
			walk.wren.add_collision_exception_with(other.wren)
			other.wren.add_collision_exception_with(walk.wren)
		walks.append(walk)
	await PhysicsTicks.run(self, 20)
	while walks.any(func(walk: Walk) -> bool: return not walk.is_over()):
		for walk in walks:
			if not walk.is_over():
				walk.step()
		await get_tree().physics_frame
	var faults: PackedStringArray = []
	for walk in walks:
		var off := absf(walk.wren.global_position.y - walk.corners[-1].y)
		if walk.fault == "" and off > HEIGHT_SLACK:
			walk.fault = "arriva a quota %.2f" % walk.wren.global_position.y
		if walk.fault != "":
			faults.append("%s: %s" % [walk.title, walk.fault])
		walk.wren.free()
	assert_int(walks.size()).is_greater(8)
	assert_str("\n".join(faults)).is_empty()


## The gate must still be shut here: this test comes first.
func test_gate_stops_who_comes_from_the_harbour() -> void:
	var gate := _level.gates[0]
	assert_bool(gate.is_open).is_false()
	await PhysicsTicks.run(self, 3)
	var space := _level.get_world_3d().direct_space_state
	var ray := PhysicsRayQueryParameters3D.create(Vector3(38, 4.5, -7), Vector3(42, 4.5, -7))
	assert_object(space.intersect_ray(ray).get("collider")).is_same(gate)


func test_every_new_route_there() -> void:
	await _walk_all(false)
	assert_bool(_level.gates[0].is_open).is_true()


func test_every_new_route_back() -> void:
	await _walk_all(true)


func test_every_place_has_ground_and_room() -> void:
	await PhysicsTicks.run(self, 3)
	var space := _level.get_world_3d().direct_space_state
	for title: String in _level.data["luoghi"]:
		var at := NarrowsPorto.point_of(_level.data["luoghi"][title]["punto"])
		var under := PhysicsRayQueryParameters3D.create(at + Vector3.UP, at + Vector3.DOWN)
		var hit := space.intersect_ray(under)
		assert_bool(hit.is_empty()).override_failure_message(title + ": nel vuoto").is_false()
		if hit.is_empty():
			continue
		(
			assert_float((hit["position"] as Vector3).y)
			. override_failure_message("%s: a terra %s" % [title, hit["position"]])
			. is_equal_approx(at.y, 0.05)
		)
		(
			assert_bool(TraversalProbe.fits(space, at, 0.35, 1.8, 1))
			. override_failure_message(title + ": non ci sta")
			. is_true()
		)


func test_platforms_carry_her_there_and_back() -> void:
	for carrier in _level.carriers:
		var wren := _wren_at(carrier.near)
		for goal: Vector3 in [carrier.far, carrier.near]:
			for i in TRIP_TICKS:
				await get_tree().physics_frame
				if not carrier.is_moving() and wren.global_position.distance_to(goal) < 0.4:
					break
			(
				assert_float(wren.global_position.distance_to(goal))
				. override_failure_message("%s: lei in %s" % [carrier.name, wren.global_position])
				. is_less(0.4)
			)
			# She steps off, or the platform would wait for her.
			wren.global_position = goal + Vector3(0.0, 0.1, 6.0)
			await PhysicsTicks.run(self, 3)
			wren.global_position = goal + Vector3.UP * 0.1
			wren.velocity = Vector3.ZERO
		wren.free()


func test_the_way_out_of_the_hoist_is_open_when_she_arrives() -> void:
	var hoist: ZoneCarrier = _level.carriers[0]
	var wren := _wren_at(hoist.near)
	for i in TRIP_TICKS:
		await get_tree().physics_frame
		if not hoist.is_moving() and wren.global_position.distance_to(hoist.far) < 0.4:
			break
	assert_float(wren.global_position.distance_to(hoist.far)).is_less(0.4)
	await PhysicsTicks.run(self, 3)
	var way_out: Array = _level.data["trasporti"][0]["chiama_a"]
	var step := Vector3(way_out[0], 0.0, way_out[1])
	(
		assert_bool(wren.test_move(wren.global_transform.translated(Vector3.UP * 0.05), step))
		. is_false()
	)
	wren.free()
