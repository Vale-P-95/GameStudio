extends GdUnitTestSuite
## Wren goes round the three places that were missing from The Narrows (greybox: the old mole, the
## salt pans, the cliff with the mill) with her real controller, camera and all. The ways of the
## harbour and its zones must stay open with them in place.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_wider.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const CogHull := preload("res://tests/integration/levels/cog_hull.gd")
const Walks := preload("res://tests/integration/levels/test_narrows_zone_walk.gd")
const HEIGHT_SLACK := 0.4
## Middle of the gap in the mole, and where she jumps at it from.
const GAP := Vector3(28.0, 2.6, 55.6)
const GAP_EDGE := Vector3(30.5, 2.6, 54.2)
## The rope of the hoist, from the heath to the road of the inn.
const ROPE_TOP := Vector3(33.2, 34.0, -57.5)
const ROPE_FOOT := Vector3(33.2, 23.0, -54.4)
const BERTH := Vector2(14.0, 55.0)
## Low and high water on a spring tide (D-141), and the poses tried between two of a ship's way.
const LOW := -1.47
const HIGH := 0.67
const SAIL_STEPS := 5
## The camera may come this near to her in the narrowest turn (m).
const CAMERA_NEAR := 1.2
const EYE := 0.05

var _level: NarrowsWider
var _steps_per_frame := 0


func before() -> void:
	# The cameras move once a frame: on a loaded machine she would take up to eight steps before
	# they follow, as at 7 fps, and these tests look at the places, not at the slow frames.
	_steps_per_frame = Engine.max_physics_steps_per_frame
	Engine.max_physics_steps_per_frame = 1
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)


func after() -> void:
	Engine.max_physics_steps_per_frame = _steps_per_frame
	_level.free()


func _wren_at(at: Vector3) -> Player:
	var wren: Player = PLAYER.instantiate()
	wren.read_device_input = false
	wren.position = at + Vector3.UP * 0.1
	_level.add_child(wren)
	# Only one camera is the one on the screen, and its host moves it after PlayerCamera (300). The
	# others move by themselves, before it: a frame late, with her new place and the old length,
	# they go into walls that the player never sees from inside.
	wren.camera_rig.pcam.process_priority = 300
	NarrowsPorto.welcome(wren)
	return wren


## Every route on foot, old and new, all at once. What goes wrong, one line each.
func _walk_all(back: bool) -> PackedStringArray:
	var walks: Array = []
	for title: String in _level.data["percorsi"]:
		var route: Dictionary = _level.data["percorsi"][title]
		if route.has("mosse"):
			continue
		var walk := Walks.Walk.new()
		walk.title = title
		for corner: Array in route["punti"]:
			walk.corners.append(NarrowsPorto.point_of(corner))
		walk.corners[-1].y = route["arrivo"]
		if back:
			walk.corners.reverse()
		walk.wren = _wren_at(walk.corners[0])
		_let_through(walk.wren, walks)
		walks.append(walk)
	await PhysicsTicks.run(self, 20)
	var faults: Dictionary[String, bool] = {}
	var ticks := 0
	while walks.any(func(walk: Walks.Walk) -> bool: return not walk.is_over()):
		for walk: Walks.Walk in walks:
			if walk.is_over():
				continue
			walk.step()
			if ticks % 6 == 0 and _is_new(walk.wren.global_position):
				var seen := _camera_fault(walk.wren)
				if seen != "":
					var where := walk.wren.global_position.round()
					faults["%s: telecamera in %s, %s" % [walk.title, where, seen]] = true
		ticks += 1
		await get_tree().physics_frame
	for walk: Walks.Walk in walks:
		if (
			walk.fault == ""
			and absf(walk.wren.global_position.y - walk.corners[-1].y) > HEIGHT_SLACK
		):
			walk.fault = "arriva a quota %.2f" % walk.wren.global_position.y
		if walk.fault != "":
			faults["%s: %s" % [walk.title, walk.fault]] = true
		walk.wren.free()
	assert_int(walks.size()).is_greater(30)
	return faults.keys()


func _let_through(wren: Player, others: Array) -> void:
	for other: RefCounted in others:
		wren.add_collision_exception_with(other.wren)
		other.wren.add_collision_exception_with(wren)


## What is wrong with the camera: in a wall, or on top of her. Empty when she is seen well.
func _camera_fault(wren: Player) -> String:
	var rig := wren.camera_rig
	var ball := SphereShape3D.new()
	ball.radius = EYE
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = ball
	query.transform.origin = rig.pcam.global_position
	query.collision_mask = rig.wall_mask
	var hits := wren.get_world_3d().direct_space_state.intersect_shape(query, 1)
	if not hits.is_empty():
		var body: CollisionObject3D = hits[0]["collider"]
		return (
			"dentro %s" % body.shape_owner_get_owner(body.shape_find_owner(hits[0]["shape"])).name
		)
	var room := _room_behind(wren)
	return "" if room > CAMERA_NEAR else "a %.2f m da lei" % room


func _room_behind(wren: Player) -> float:
	return wren.camera_rig.pcam.global_position.distance_to(wren.global_position + Vector3.UP * 1.5)


## The older places have a test of their views of their own (test_harbour_views).
static func _is_new(at: Vector3) -> bool:
	return at.y > 30.0 or at.x > 92.0 or at.z > 22.0 or (at.x > 48.0 and at.z > 0.0)


func test_every_route_there() -> void:
	assert_str("\n".join(await _walk_all(false))).is_empty()


func test_every_route_back() -> void:
	assert_str("\n".join(await _walk_all(true))).is_empty()


## Whoever comes along the beach a little aside of the route reaches the mole all the same.
func test_no_low_rock_bars_the_way_to_the_mole() -> void:
	for z: float in [6.0, 8.5]:
		var walk := Walks.Walk.new()
		walk.corners.assign([Vector3(38.0, 0.0, z), Vector3(46.0, 0.1, 8.0)])
		walk.wren = _wren_at(walk.corners[0])
		await PhysicsTicks.run(self, 20)
		while not walk.is_over():
			walk.step()
			await get_tree().physics_frame
		assert_str(walk.fault).is_empty()
		walk.wren.free()


## The gap and the fallen block of the mole both ways, the wall with its rest, and the climbs and
## jumps that were there before.
func test_every_climb_and_jump() -> void:
	var tries: Array = []
	for title: String in _level.data["prove"]:
		var climb := Walks.Climb.new()
		climb.title = title
		climb.stops = _level.data["prove"][title]
		climb.wren = _wren_at(NarrowsPorto.point_of(climb.stops[0]["punto"]))
		_let_through(climb.wren, tries)
		tries.append(climb)
	await PhysicsTicks.run(self, 20)
	while tries.any(func(climb: Walks.Climb) -> bool: return not climb.is_over()):
		for climb: Walks.Climb in tries:
			if not climb.is_over():
				climb.step()
		await get_tree().physics_frame
	var faults: PackedStringArray = []
	for climb: Walks.Climb in tries:
		if climb.fault != "":
			faults.append("%s: %s" % [climb.title, climb.fault])
		climb.wren.free()
	assert_str("\n".join(faults)).is_empty()


## Down the rope from the heath to the inn, and up again.
func test_the_rope_of_the_hoist_goes_down_and_up() -> void:
	for way: Array in [[ROPE_TOP, ROPE_FOOT], [ROPE_FOOT, ROPE_TOP]]:
		var goal: Vector3 = way[1]
		var wren := _wren_at(way[0])
		await PhysicsTicks.run(self, 20)
		for tick in 900:
			var flat := (goal - wren.global_position) * Vector3(1.0, 0.0, 1.0)
			if (
				wren.is_on_floor()
				and flat.length() < 0.5
				and absf(goal.y - wren.global_position.y) < 0.5
			):
				break
			if wren.state != Player.State.CLIMB:
				wren.camera_rig.yaw = MovementMath.yaw_of(flat)
			wren.input.move = Vector2(0.0, -1.0)
			await get_tree().physics_frame
		assert_vector(wren.global_position).is_equal_approx(goal, Vector3.ONE * 0.8)
		assert_float(wren.health.current).is_equal(wren.health.max_health)
		wren.free()


## Who steps into the gap ends in the sea, and comes back to the stones she left.
func test_who_falls_in_the_gap_is_back_on_the_mole() -> void:
	var wren := _wren_at(GAP_EDGE + Vector3(1.2, 0.0, -0.7))
	_level.player = wren
	await PhysicsTicks.run(self, 30)
	wren.camera_rig.yaw = MovementMath.yaw_of(GAP - wren.global_position)
	var lowest := INF
	var back := false
	for tick in 300:
		wren.input.move = Vector2(0.0, -0.45 if lowest == INF or lowest > 2.0 else 0.0)
		await get_tree().physics_frame
		lowest = minf(lowest, wren.global_position.y)
		if lowest < -1.0 and wren.is_on_floor() and wren.global_position.y > 2.4:
			back = true
			break
	_level.player = null
	(
		assert_bool(back)
		. override_failure_message("piu' in basso %.2f, adesso %s" % [lowest, wren.global_position])
		. is_true()
	)
	wren.free()


func test_every_new_place_has_ground_and_room() -> void:
	await PhysicsTicks.run(self, 3)
	var space := _level.get_world_3d().direct_space_state
	for title: String in _level.data["luoghi"]:
		var at := NarrowsPorto.point_of(_level.data["luoghi"][title]["punto"])
		var under := PhysicsRayQueryParameters3D.create(at + Vector3.UP, at + Vector3.DOWN)
		var hit := space.intersect_ray(under)
		assert_bool(hit.is_empty()).override_failure_message(title + ": nel vuoto").is_false()
		if hit.is_empty():
			continue
		assert_float(hit.position.y).override_failure_message(title).is_equal_approx(at.y, 0.06)
		(
			assert_bool(TraversalProbe.fits(space, at, 0.35, 1.8, 1))
			. override_failure_message(title + ": non ci sta")
			. is_true()
		)


## Ships come alongside the mole: under its berth there is no more beach.
func test_the_berth_has_deep_water() -> void:
	var sea: HarbourSea = _level.get_node("Sea")
	assert_float(LOW - sea.bed_at(BERTH)).is_greater(CogHull.DRAUGHT)
	var space := _level.get_world_3d().direct_space_state
	var from := Vector3(BERTH.x, 1.0, BERTH.y)
	var hit := space.intersect_ray(
		PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 9.0)
	)
	assert_float(hit.position.y).is_less(LOW - CogHull.DRAUGHT)


## And they get there. With the lowest tide a cog goes around the point and alongside; to leave she
## is hauled back the way she came, stern first, through the same places.
func test_a_cog_comes_alongside_at_low_water() -> void:
	assert_str(await _sail([_ways()["entrata"]], LOW)).is_empty()


## With high water she also turns right round inside the mole, and leaves bow first.
func test_a_cog_turns_and_leaves_at_high_water() -> void:
	var ways := _ways()
	var spot: Array = ways["giro"]
	var turn: Array = []
	for angle in range(0, 361, 15):
		turn.append([spot[0], spot[1], angle])
	var legs: Array = [ways["entrata"], ways["al_giro"], turn, ways["uscita"]]
	assert_str(await _sail(legs, HIGH)).is_empty()


## The check itself: laid across the mole, or over the beach, she is stopped.
func test_a_cog_cannot_go_through_the_mole() -> void:
	assert_str(await _sail([[[12.0, 60.0, 90.0]]], HIGH)).contains("urta")
	assert_str(await _sail([[[20.0, 24.0, 0.0]]], LOW)).contains("tocca il fondo")


static func _ways() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(CogHull.WAYS))


## Takes the whole hull through every pose (x, z, degrees), and through those in between. The first
## fault, or nothing.
func _sail(legs: Array, tide: float) -> String:
	var sea: HarbourSea = _level.get_node("Sea")
	var still := sea.level
	sea.level = tide
	await PhysicsTicks.run(self, 3)
	var fault := ""
	for leg: Array in legs:
		for i in leg.size():
			var from: Array = leg[maxi(i - 1, 0)]
			for step in range(1, SAIL_STEPS + 1):
				var pose := CogHull.between(from, leg[i], float(step) / SAIL_STEPS, tide)
				if fault == "":
					fault = _hull_fault(sea, pose, tide)
	sea.level = still
	return fault


func _hull_fault(sea: HarbourSea, pose: Transform3D, tide: float) -> String:
	for spot in CogHull.keel_spots():
		var at := pose * spot
		if tide - sea.bed_at(Vector2(at.x, at.z)) < CogHull.DRAUGHT:
			return "la nave tocca il fondo in %s" % at
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = CogHull.solid()
	query.transform = pose
	var hits := _level.get_world_3d().direct_space_state.intersect_shape(query, 1)
	return "" if hits.is_empty() else "la nave urta in %s" % pose.origin
