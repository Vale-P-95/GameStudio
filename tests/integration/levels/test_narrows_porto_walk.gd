extends GdUnitTestSuite
## Wren walks every route of the new harbour of The Narrows (the greybox) with her real
## controller, there and back: stairs, doors, narrow passages and the rope bridge must let her
## through on foot, without a jump, a vault or a fall. One Wren per route, all at once.

## The beach is not a floor: its sand rises and falls by this much around the layout (m).
const BUMPS := 0.05
const LEVEL := preload("res://src/levels/narrows_porto/narrows_porto.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
## A corner of a route is taken within this distance (m).
const REACHED := 0.35
## With no step forward for so many ticks she is stuck.
const STUCK_TICKS := 90
## Height she may be from where the route ends (m): one ends halfway up a stair, on the slope.
const HEIGHT_SLACK := 0.4
## The first step of the stairs around the tower is higher than this (m).
const FIRST_WINDING_STEP := 5.7
## The stairs bear on the wall on the walking line and this far out from it, close to the edge (m).
const STEP_BEARING := 0.35
## On the open stairs of the tower the camera keeps at least this far from her (m).
const CLOSEST_CAMERA := 2.0
## Up to here she turns on the small landing of the door, between its walls (m).
const DOOR_LANDING := 6.5


## A Wren on her route.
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
		var at := "a (%.1f; %.1f; %.1f)" % [corners[next].x, corners[next].y, corners[next].z]
		if still > STUCK_TICKS:
			fault = "ferma in %s, andando %s" % [wren.global_position, at]
		elif wren.state != Player.State.MOVE:
			fault = "mossa %s in %s" % [Player.State.keys()[wren.state], wren.global_position]
		if fault != "":
			wren.input.move = Vector2.ZERO
			return
		wren.camera_rig.yaw = MovementMath.yaw_of(way)
		wren.input.move = Vector2(0.0, -1.0)


var _level: NarrowsPorto


func before() -> void:
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)


func after() -> void:
	_level.free()


func _walk_of(title: String, corners: Array) -> Walk:
	var walk := Walk.new()
	walk.title = title
	for corner: Array in corners:
		walk.corners.append(NarrowsPorto.point_of(corner))
	return walk


func _walk_all(back: bool) -> void:
	var walks: Array[Walk] = []
	for title: String in _level.data["percorsi"]:
		var route: Dictionary = _level.data["percorsi"][title]
		var walk := _walk_of(title, route["punti"])
		walk.corners[-1].y = route["arrivo"]
		if back:
			walk.corners.reverse()
		walk.wren = PLAYER.instantiate()
		walk.wren.read_device_input = false
		walk.wren.position = walk.corners[0] + Vector3.UP * 0.1
		_level.add_child(walk.wren)
		NarrowsPorto.welcome(walk.wren)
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
		if (
			walk.fault == ""
			and absf(walk.wren.global_position.y - walk.corners[-1].y) > HEIGHT_SLACK
		):
			walk.fault = (
				"arriva a quota %.2f invece di %.2f"
				% [walk.wren.global_position.y, walk.corners[-1].y]
			)
		if walk.fault != "":
			faults.append("%s: %s" % [walk.title, walk.fault])
		walk.wren.free()
	assert_int(walks.size()).is_greater(10)
	assert_str("\n".join(faults)).is_empty()


func test_every_route_there() -> void:
	await _walk_all(false)


func test_every_route_back() -> void:
	await _walk_all(true)


## The stone stairs that wind around the light tower, broken stretch included: up and down on foot,
## with the camera of the game behind her and never pushed against her back.
func test_the_winding_stairs_of_the_tower_up_and_down() -> void:
	for title: String in _level.data["salite"]:
		for back: bool in [false, true]:
			var walk := _walk_of(title, _level.data["salite"][title])
			if back:
				walk.corners.reverse()
			walk.wren = PLAYER.instantiate()
			walk.wren.read_device_input = false
			walk.wren.position = walk.corners[0] + Vector3.UP * 0.1
			_level.add_child(walk.wren)
			NarrowsPorto.welcome(walk.wren)
			await PhysicsTicks.run(self, 20)
			var closest := INF
			while not walk.is_over():
				walk.step()
				await get_tree().physics_frame
				var eye: Vector3 = walk.wren.camera_rig.pcam.global_position
				if walk.wren.global_position.y > DOOR_LANDING:
					var waist := walk.wren.global_position + Vector3.UP
					closest = minf(closest, eye.distance_to(waist))
			var end := walk.wren.global_position
			walk.wren.free()
			assert_str(walk.fault).is_empty()
			assert_float(end.y).is_equal_approx(walk.corners[-1].y, HEIGHT_SLACK)
			assert_float(closest).is_greater(CLOSEST_CAMERA)


## The winding stairs do not hang in the air: under every step, from the door to the pier beside the
## tide board, there is wall all the way down to the sea bed. The wall leans with the tower and the
## last slabs jut past it, so the probe goes down under the half of the step nearer the tower.
func test_the_winding_stairs_stand_on_masonry() -> void:
	var space := _level.get_world_3d().direct_space_state
	var climb: Array = _level.data["salite"]["Scala a giro della torre"]
	var axis := Vector2(-5.0, -4.0)
	var steps := 0
	for corner: Array in climb:
		var at := NarrowsPorto.point_of(corner)
		var turn := fposmod(rad_to_deg(atan2(-(at.z - axis.y), at.x - axis.x)), 360.0)
		if at.y < FIRST_WINDING_STEP or turn < 16.0 or turn > 325.0:
			continue
		steps += 1
		for out: float in [0.0, STEP_BEARING]:
			var under := Vector2(at.x, at.z).move_toward(axis, -out)
			var depth := at.y - 0.5
			while depth > 0.0:
				var probe := PhysicsPointQueryParameters3D.new()
				probe.position = Vector3(under.x, depth, under.y)
				(
					assert_array(space.intersect_point(probe, 1))
					. override_failure_message(
						"vuoto sotto il gradino a %.1f m, quota %.1f" % [at.y, depth]
					)
					. is_not_empty()
				)
				depth -= 0.5
	assert_int(steps).is_greater(27)


func test_every_place_has_ground_and_room() -> void:
	var space := _level.get_world_3d().direct_space_state
	for title: String in _level.data["luoghi"]:
		var at := NarrowsPorto.point_of(_level.data["luoghi"][title]["punto"])
		var under := PhysicsRayQueryParameters3D.create(at + Vector3.UP, at + Vector3.DOWN)
		var hit := space.intersect_ray(under)
		assert_bool(hit.is_empty()).override_failure_message(title + ": nel vuoto").is_false()
		(
			assert_float((hit["position"] as Vector3).y)
			. override_failure_message(title)
			. is_equal_approx(at.y, BUMPS)
		)
		(
			assert_bool(TraversalProbe.fits(space, at, 0.35, 1.8, 1))
			. override_failure_message(title)
			. is_true()
		)
