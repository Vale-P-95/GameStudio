extends GdUnitTestSuite
## Wren goes round the three new places of The Narrows (the greybox) with her real controller:
## every new route there and back on foot, the hoist and the raft with her on board, and the gate of
## the slide that opens from the quarry only.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
## Among the beds, and on the meadow of the harbour outside the plot and the quarry.
const GARDEN := Vector3(38.0, 19.0, -33.0)
const MEADOW := Vector3(35.0, 19.0, -18.0)
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const HARBOUR := "res://src/levels/narrows_porto/data/porto_grigio.json"
const REACHED := 0.35
const STUCK_TICKS := 90
const HEIGHT_SLACK := 0.4
const TRIP_TICKS := 1500
## The longest blow of the blade (data in src/resources/weapons/moves) and how far she stands.
const BLADE_REACH := 2.1
const SACK_GAP := 1.3
const YARD_FLOOR := 17.0
const LOOKOUT_FLOOR := 23.0
const LOOKOUT_PATH: Array[Vector2] = [
	Vector2(-26.4, -49.0), Vector2(-29.45, -49.6), Vector2(-32.1, -52.0), Vector2(-26.4, -57.0)
]
const BEACH_WALK: Array[Vector2] = [
	Vector2(-5.0, 12.8),
	Vector2(6.0, 12.4),
	Vector2(18.0, 14.6),
	Vector2(33.0, 13.4),
	Vector2(40.6, 5.0)
]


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


## Where a roof is nearest to where she walks, and the spot of the roof she aims at.
const ROOFS: Array[Array] = [
	[Vector3(53.4, 19.0, -49.1), Vector3(54.1, 16.8, -45.9)],
	[Vector3(56.6, 19.0, -47.9), Vector3(57.4, 16.8, -44.6)],
	[Vector3(53.9, 19.0, -42.1), Vector3(57.1, 16.8, -41.4)],
	[Vector3(7.4, 17.0, -33.8), Vector3(7.6, 18.5, -32.9)],
	[Vector3(12.6, 17.0, -33.8), Vector3(12.6, 19.2, -32.9)],
	[Vector3(16.5, 17.0, -34.6), Vector3(16.5, 17.9, -31.4)],
	[Vector3(20.6, 17.0, -34.6), Vector3(21.4, 17.9, -31.4)],
	[Vector3(28.0, 16.3, -35.6), Vector3(26.4, 15.2, -32.4)],
	[Vector3(28.0, 15.4, -34.1), Vector3(26.4, 16.0, -30.9)],
	[Vector3(19.2, 10.5, -19.0), Vector3(19.2, 9.4, -16.4)],
	[Vector3(25.5, 8.6, -20.1), Vector3(23.6, 9.3, -17.0)],
	[Vector3(25.5, 9.0, -20.6), Vector3(28.6, 7.7, -18.4)],
	[Vector3(25.5, 8.2, -19.1), Vector3(29.4, 8.8, -16.9)],
	[Vector3(28.5, 10.5, -23.6), Vector3(30.0, 7.9, -18.0)],
	[Vector3(63.5, 16.9, -44.5), Vector3(58.2, 16.8, -44.5)],
	[Vector3(26.0, 10.5, -28.0), Vector3(26.5, 14.8, -28.0)],
]


## A way of the review, stop by stop.
class Climb:
	extends RefCounted
	const PATIENCE := 900
	var title := ""
	var wren: Player
	var stops: Array = []
	var next := 1
	var ticks := 0
	var fault := ""

	func is_over() -> bool:
		return fault != "" or next >= stops.size()

	func step() -> void:
		var goal := NarrowsPorto.point_of(stops[next]["punto"])
		var way := (goal - wren.global_position) * Vector3(1.0, 0.0, 1.0)
		var tall := goal.y - wren.global_position.y
		ticks += 1
		wren.input.jump_pressed = false
		if wren.state == Player.State.MOVE and wren.is_on_floor() and way.length() < 0.4:
			if absf(tall) > 0.6:
				fault = "tappa %d a quota %.2f, non %.2f" % [next, wren.global_position.y, goal.y]
			next += 1
			ticks = 0
			wren.input.move = Vector2.ZERO
			return
		if ticks > PATIENCE:
			fault = (
				"tappa %d, ferma in %s, mossa %s, vita %.0f"
				% [next, wren.global_position, Player.State.keys()[wren.state], wren.health.current]
			)
			wren.input.move = Vector2.ZERO
			return
		if wren.state != Player.State.CLIMB:
			wren.camera_rig.yaw = MovementMath.yaw_of(way)
		wren.input.move = Vector2(0.0, -1.0)
		if wren.state != Player.State.MOVE:
			return
		var held := wren.is_on_wall() and tall > 0.4
		wren.input.jump_pressed = (held and ticks % 9 == 0) or (stops[next]["salta"] and _edge(way))

	func _edge(way: Vector3) -> bool:
		if not wren.is_on_floor():
			return false
		var ahead := wren.global_position + way.normalized() * 0.4
		var under := PhysicsRayQueryParameters3D.create(
			ahead + Vector3.UP * 0.3, ahead + Vector3.DOWN * 0.6, 1
		)
		return wren.get_world_3d().direct_space_state.intersect_ray(under).is_empty()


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


## Walks the routes of the new places, or the ones of the harbour next door.
func _walk_all(back: bool, of_harbour := false) -> void:
	var harbour: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HARBOUR))
	var walks: Array[Walk] = []
	for title: String in _level.data["percorsi"]:
		if harbour["percorsi"].has(title) != of_harbour:
			continue
		var route: Dictionary = _level.data["percorsi"][title]
		if route.has("mosse"):
			continue  # it asks for a vault and a jump: test_every_climb_and_jump_of_the_review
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


## Nobody walks on the roofs here: from every spot near one she runs at it and jumps all the way.
func test_nobody_gets_on_a_roof() -> void:
	var tries: Array[Dictionary] = []
	for way: Array in ROOFS:
		var from: Vector3 = way[0]
		var wren := _wren_at(from)
		for other in tries:
			wren.add_collision_exception_with(other["wren"])
			(other["wren"] as Player).add_collision_exception_with(wren)
		tries.append({"wren": wren, "roof": way[1], "from": from})
	await PhysicsTicks.run(self, 10)
	var faults: Dictionary[String, bool] = {}
	for tick in 240:
		for one in tries:
			var wren: Player = one["wren"]
			var way: Vector3 = one["roof"] - wren.global_position
			var flat := way * Vector3(1.0, 0.0, 1.0)
			if wren.is_on_floor() and flat.length() < 1.5 and absf(way.y) < 0.7:
				faults["da %s sul tetto in %s" % [one["from"], one["roof"]]] = true
			wren.camera_rig.yaw = MovementMath.yaw_of(flat)
			wren.input.move = Vector2(0.0, -1.0)
			wren.input.sprint = true
			wren.input.jump_pressed = tick % 9 == 0
		await get_tree().physics_frame
	for one in tries:
		(one["wren"] as Player).free()
	assert_str("\n".join(faults.keys())).is_empty()


## Along the foot of the rocks that close the beach, there and back.
func _walk_the_beach() -> void:
	var wren := _wren_at(Vector3(BEACH_WALK[0].x, 0.3, BEACH_WALK[0].y))
	await PhysicsTicks.run(self, 20)
	var walk := Walk.new()
	walk.wren = wren
	for at in BEACH_WALK:
		walk.corners.append(Vector3(at.x, 0.0, at.y))
	for i in range(BEACH_WALK.size() - 2, -1, -1):
		walk.corners.append(walk.corners[i])
	for _tick in TRIP_TICKS * 2:
		if walk.is_over():
			break
		walk.step()
		await PhysicsTicks.run(self, 1)
	assert_str(walk.fault).is_empty()
	assert_int(walk.next).is_equal(walk.corners.size())
	wren.free()


## What bars the new places must leave the ways of the harbour open too.
func test_every_new_route_there() -> void:
	await _walk_all(false)
	await _walk_all(false, true)
	assert_bool(_level.gates[0].is_open).is_true()
	await _walk_the_beach()


func test_every_new_route_back() -> void:
	await _walk_all(true)
	await _walk_all(true, true)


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
	_check_the_works()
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


## The stone comes down as much as the platform goes up, and the bar at the top is across the way in
## until the platform is there.
func _check_the_works() -> void:
	var works: HoistWorks = _level.get_node("Casotto")
	var carrier := _level.carriers[0]
	var low := minf(carrier.near.y, carrier.far.y)
	var high := maxf(carrier.near.y, carrier.far.y)
	assert_float(works.weight_height(low) + low).is_equal_approx(
		works.weight_height(high) + high, 0.001
	)
	assert_float(works.weight_height(high)).is_less(works.weight_height(low))
	assert_float(works.bar_lift(low)).is_equal(0.0)
	assert_float(works.bar_lift(high)).is_equal(1.0)
	# With the platform all the way up there is still rope to see between it and its wheel, and the
	# rope that is pulled runs beside the boards, not through them.
	var axle := works.find_child("RuotaGrande", true, false) as Node3D
	assert_float(axle.position.y - high - works.knot).is_greater(1.2)
	assert_float(absf(works.pull_x - carrier.near.x)).is_greater(carrier.side * 0.5)
	_check_the_chain(works, carrier)


## The chain that is drawn: no link missing or too many, its foot on the yoke, its end on the stone.
func _check_the_chain(works: HoistWorks, carrier: ZoneCarrier) -> void:
	var drawn := 0
	for part: String in ["Rising", "Turning", "Falling"]:
		var shown := works.get_node(part) as MultiMeshInstance3D
		var many := shown.multimesh
		assert_int(many.visible_instance_count).is_between(1, many.instance_count)
		drawn += many.visible_instance_count
	assert_int(drawn).is_equal(works.links + 1)
	var foot := works.get_node("Rising") as Node3D
	assert_float(foot.position.y).is_equal_approx(carrier.height() + works.knot, 0.02)
	var stone := works.find_child("Contrappeso", true, false) as Node3D
	var end := works.get_node("Falling") as Node3D
	assert_float(end.position.y).is_equal_approx(stone.position.y + works.ring_link, 0.001)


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
	# The bar is drawn up, and the platform waits while she is where it comes down.
	await get_tree().process_frame
	var bar := _level.get_node("Casotto").find_child("SbarraOvest", true, false) as Node3D
	assert_float(bar.rotation.z).is_equal_approx(HoistWorks.BAR_UP, 0.02)
	_check_the_chain(_level.get_node("Casotto"), hoist)
	wren.global_position = hoist.far + Vector3(0.0, 0.1, 6.0)
	await PhysicsTicks.run(self, 3)
	wren.global_position = hoist.far + Vector3(0.0, 0.1, 1.3)
	wren.velocity = Vector3.ZERO
	await PhysicsTicks.run(self, 90)
	assert_bool(hoist.is_moving()).is_false()
	wren.global_position = hoist.far + Vector3(0.0, 0.1, 0.5)
	await PhysicsTicks.run(self, 90)
	assert_bool(hoist.is_moving()).is_true()
	wren.free()


## The round of the wreck, in the order it is found: the stern door and the hold are walked in the
## routes; here she jumps from the broken deck to the bow over the two rocks, winds the windlass,
## comes back over the rocks, enters the cabin, opens the hatch and climbs down to the hold and up.
func test_the_high_road_and_the_short_way_of_the_wreck() -> void:
	var masthead := _gate("Cima dell'albero caduta")
	var hatch := _gate("Grata del boccaporto")
	var road: Array[Vector3] = []
	for corner: Array in _level.data["strada_alta"]:
		road.append(NarrowsPorto.point_of(corner))
	var wren := _wren_at(road[0])
	await PhysicsTicks.run(self, 20)
	for i in range(1, road.size()):
		await _go(wren, road[i], i >= 2 and i <= 4)
		_assert_near(wren, road[i], "strada alta, tappa %d" % i)
	assert_bool(masthead.is_open).is_true()
	assert_bool(hatch.is_open).is_false()
	road.reverse()
	for i in range(1, road.size()):
		await _go(wren, road[i], i >= 2 and i <= 4)
		_assert_near(wren, road[i], "ritorno, tappa %d" % i)
	for corner: Array in _level.data["porta_della_cabina"]:
		await _go(wren, NarrowsPorto.point_of(corner), false)
		_assert_near(wren, NarrowsPorto.point_of(corner), "porta della cabina")
	var ladder: Dictionary = _level.data["scale_a_pioli"][0]
	await _go(wren, NarrowsPorto.point_of(ladder["uscita"]), false, 60)
	assert_bool(hatch.is_open).is_true()
	wren.free()
	# The ladder of the hatch, from the hold up to the cabin.
	var foot := NarrowsPorto.point_of(ladder["piede"])
	var side := Vector3(ladder["verso"][0], 0.0, ladder["verso"][1])
	wren = _wren_at(foot + side * 0.9)
	await PhysicsTicks.run(self, 10)
	await _go(wren, NarrowsPorto.point_of(ladder["uscita"]), false, 400)
	_assert_near(wren, NarrowsPorto.point_of(ladder["uscita"]), "su per il boccaporto")
	wren.free()


## From the rocks beside the hull to the gap in its side: she climbs with the jump button.
func test_the_rocks_lead_up_to_the_deck() -> void:
	await _climb_along("salita_dagli_scogli")


## The boards of the cabin roof, fallen inside, lead up to the lookout.
func test_the_fallen_roof_leads_up_to_the_lookout() -> void:
	await _climb_along("salita_al_tetto")


## The roof is open: whoever reached it from the deck would skip the windlass and the cabin door.
func test_the_roof_is_out_of_reach_from_the_deck() -> void:
	var door := NarrowsPorto.point_of(_level.data["porta_della_cabina"][0])
	var roof := NarrowsPorto.point_of(_level.data["salita_al_tetto"][-1])
	var aside := (roof - door).cross(Vector3.UP).normalized()
	for k in [-3.4, -2.6, -1.0, 1.0, 2.6, 3.4]:
		var wren := _wren_at(door + aside * k + Vector3.UP * 0.6)
		await PhysicsTicks.run(self, 10)
		var highest := wren.global_position.y
		for tick in 240:
			var way := (roof - wren.global_position) * Vector3(1.0, 0.0, 1.0)
			wren.camera_rig.yaw = MovementMath.yaw_of(way)
			wren.input.move = Vector2(0.0, -1.0)
			wren.input.jump_pressed = tick % 9 == 0
			await get_tree().physics_frame
			highest = maxf(highest, wren.global_position.y)
		(
			assert_float(highest)
			. override_failure_message("da %.1f m sale a %.2f" % [k, highest])
			. is_less(roof.y - 0.3)
		)
		wren.free()


func _climb_along(title: String) -> void:
	var road: Array = _level.data[title]
	var wren := _wren_at(NarrowsPorto.point_of(road[0]))
	await PhysicsTicks.run(self, 20)
	for i in range(1, road.size()):
		var goal := NarrowsPorto.point_of(road[i])
		for tick in 240:
			var way := (goal - wren.global_position) * Vector3(1.0, 0.0, 1.0)
			if way.length() < 0.35 and wren.is_on_floor():
				break
			wren.camera_rig.yaw = MovementMath.yaw_of(way)
			wren.input.move = Vector2(0.0, -minf(1.0, way.length()))
			wren.input.jump_pressed = wren.is_on_wall() and goal.y > wren.global_position.y + 0.4
			await get_tree().physics_frame
		wren.input.move = Vector2.ZERO
		await PhysicsTicks.run(self, 12)
		_assert_near(wren, goal, "%s, tappa %d" % [title, i])
	wren.free()


func _gate(title: String) -> ZoneGate:
	for gate in _level.gates:
		if gate.name == title:
			return gate
	return null


func _assert_near(wren: Player, goal: Vector3, what: String) -> void:
	(
		assert_float(wren.global_position.distance_to(goal))
		. override_failure_message(
			"%s: lei in %s invece di %s" % [what, wren.global_position, goal]
		)
		. is_less(0.9)
	)


## Runs straight to `goal`; with `leaps` she jumps where the ground ends, and waits to land.
func _go(wren: Player, goal: Vector3, leaps: bool, patience := 240) -> void:
	var space := wren.get_world_3d().direct_space_state
	for i in patience:
		var way := (goal - wren.global_position) * Vector3(1.0, 0.0, 1.0)
		if way.length() < 0.3 and wren.is_on_floor():
			break
		wren.camera_rig.yaw = MovementMath.yaw_of(way)
		wren.input.move = Vector2(0.0, -minf(1.0, way.length()))
		if leaps and wren.is_on_floor():
			var ahead := wren.global_position + way.normalized() * 0.35
			var under := PhysicsRayQueryParameters3D.create(
				ahead + Vector3.UP * 0.3, ahead + Vector3.DOWN * 0.5, 1
			)
			wren.input.jump_pressed = space.intersect_ray(under).is_empty()
		await get_tree().physics_frame
	wren.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 12)


## Every way of the review (zone/revisione.py) with the move it is there for: vaults and climbs
## start by themselves, ledges and gaps with the jump button. All at once, one Wren each.
func test_every_climb_and_jump_of_the_review() -> void:
	var tries: Array[Climb] = []
	for title: String in _level.data["prove"]:
		var climb := Climb.new()
		climb.title = title
		climb.stops = _level.data["prove"][title]
		climb.wren = _wren_at(NarrowsPorto.point_of(climb.stops[0]["punto"]))
		for other in tries:
			climb.wren.add_collision_exception_with(other.wren)
			other.wren.add_collision_exception_with(climb.wren)
		tries.append(climb)
	await PhysicsTicks.run(self, 20)
	while tries.any(func(climb: Climb) -> bool: return not climb.is_over()):
		for climb in tries:
			if not climb.is_over():
				climb.step()
		await get_tree().physics_frame
	var faults: PackedStringArray = []
	for climb in tries:
		if climb.fault != "":
			faults.append("%s: %s" % [climb.title, climb.fault])
		climb.wren.free()
	assert_int(tries.size()).is_greater(9)
	assert_str("\n".join(faults)).is_empty()


## The yard behind the sail loft is where she learns to strike: in front of each sack, from both
## sides, her sword and her spin touch nothing else, the camera keeps its distance and a roll back
## goes all the way.
func test_the_sacks_leave_room_for_sword_roll_and_camera() -> void:
	var sacks: Array[Vector3] = []
	for piece: Dictionary in _level.data["pezzi"]:
		if piece["nome"] == "sacco da colpire":
			sacks.append(_middle_of(piece["vertici"]))
	assert_int(sacks.size()).is_equal(2)
	for sack in sacks:
		for side: float in [-1.0, 1.0]:
			var title := "sacco %s, lato %+.0f" % [sack, side]
			var wren := _wren_at(Vector3(sack.x + side * SACK_GAP, YARD_FLOOR, sack.z))
			var way := Vector3(-side, 0.0, 0.0)
			wren.camera_rig.yaw = MovementMath.yaw_of(way)
			await PhysicsTicks.run(self, 60)
			var touched := ", ".join(_touched_by_a_spin(wren))
			assert_str(touched).override_failure_message(title + " tocca " + touched).is_empty()
			var room: float = wren.camera_rig._arm.length
			assert_float(room).override_failure_message(title + ", telecamera").is_greater(4.5)
			var from := wren.global_position
			wren.input.move = Vector2(0.0, 1.0)
			wren.input.dodge_pressed = true
			await get_tree().physics_frame
			wren.input.dodge_pressed = false
			await PhysicsTicks.run(self, ceili(wren.stats.roll_time * 60.0) + 6)
			var rolled := wren.global_position.distance_to(from)
			# Nine tenths of what her roll walks in the open: nothing behind her stops it.
			var all_the_way: float = wren.stats.roll_distance * 0.9
			assert_float(rolled).override_failure_message(title + ", capriola").is_greater(
				all_the_way
			)
			wren.free()


## A cut of her sword sends the sack away from her; walking into it moves it aside, and jumping at
## it she finds nothing to climb.
func test_her_sword_swings_the_sack_and_her_shoulder_moves_it() -> void:
	var sack: HangingSack = _level.get_node("Sacco0")
	var hangs := sack.global_position
	var wren := _wren_at(Vector3(hangs.x - SACK_GAP - 0.4, YARD_FLOOR, hangs.z))
	wren.camera_rig.yaw = MovementMath.yaw_of(Vector3.RIGHT)
	await PhysicsTicks.run(self, 60)
	wren.input.move = Vector2(0.0, -1.0)
	await PhysicsTicks.run(self, 8)
	wren.input.move = Vector2.ZERO
	await PhysicsTicks.run(self, 20)
	wren.input.attack_light_pressed = true
	await get_tree().physics_frame
	wren.input.attack_light_pressed = false
	var farthest := 0.0
	# A second of the game, not sixty ticks: the freeze of the blow is counted in real time, and the
	# faster the machine the more ticks it eats.
	var played := 0.0
	while played < 1.0:
		await get_tree().physics_frame
		played += Engine.time_scale / Engine.physics_ticks_per_second
		farthest = maxf(farthest, sack.point_of_bag(sack.weight_below).x - hangs.x)
	assert_float(farthest).is_greater(0.12)
	var bag: Node3D = _level.get_node("Corderia").find_child("Sacco0", true, false)
	assert_vector(bag.global_position).is_equal_approx(sack.point_of_bag(0.0), Vector3.ONE * 0.01)
	wren.input.move = Vector2(0.0, -1.0)
	for i in 90:
		wren.input.jump_pressed = i == 5
		await get_tree().physics_frame
		assert_int(wren.state).is_not_equal(Player.State.LEDGE)
	assert_float(wren.global_position.x).is_greater(hangs.x + 0.5)
	wren.free()


## The way up is in the climbs of the review. Down: the hatch shuts the ladders from above until she
## has come up through it once, then she finds the three of them from the courtyard to the cellar.
func test_the_ladders_beside_the_hoist_take_her_down_once_the_hatch_is_open() -> void:
	var hatch := _gate("Botola della scaletta")
	hatch.open()
	await PhysicsTicks.run(self, 2)
	var shut: Node3D = _level.get_node("Scaletta").find_child("BotolaChiusa", true, false)
	assert_bool(shut.visible).is_false()
	var stops: Array[Vector3] = [
		Vector3(7.3, 15.6, -63.7),
		Vector3(7.4, 15.6, -64.75),
		Vector3(5.6, 8.2, -64.75),
		Vector3(5.5, 8.2, -63.7),
		Vector3(8.6, 0.8, -63.7)
	]
	var wren := _wren_at(Vector3(4.4, 23.0, -63.7))
	await PhysicsTicks.run(self, 10)
	for i in stops.size():
		await _go(wren, stops[i], false, 800)
		_assert_near(wren, stops[i], "giu' per la scaletta, tappa %d" % i)
	wren.free()


func _middle_of(corners: Array) -> Vector3:
	var sum := Vector3.ZERO
	for i in range(0, corners.size(), 3):
		sum += Vector3(corners[i], corners[i + 1], corners[i + 2])
	return sum / (corners.size() / 3.0)


## What stands within reach of the longest blow, all round her, sacks and floor aside.
func _touched_by_a_spin(wren: Player) -> PackedStringArray:
	var ball := CylinderShape3D.new()
	ball.radius = BLADE_REACH
	ball.height = 1.2
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = ball
	query.transform.origin = wren.global_position + Vector3.UP
	query.exclude = [wren.get_rid()]
	var names: PackedStringArray = []
	for hit in wren.get_world_3d().direct_space_state.intersect_shape(query, 32):
		var body: CollisionObject3D = hit["collider"]
		var shape := body.shape_owner_get_owner(body.shape_find_owner(hit["shape"]))
		var title := str((shape as Node).name)
		if not title.begins_with("sacco") and not title.begins_with("corda del sacco"):
			names.append(title)
	return names


## On the plateau the gardens have their own soil: the meadow, its bushes and its pines give way,
## and the holds of the wall to climb are the finished stones.
func test_the_gardens_have_the_plateau_to_themselves() -> void:
	var shore: HarbourShore = _level.get_node("HarbourShore")
	for title in shore.leaves:
		assert_object(shore.find_child(title, true, false)).is_null()
	for growing: String in ["Plants", "Pines"]:
		var plants: ShorePlants = shore.get_node(growing)
		assert_bool(plants.is_cleared(GARDEN)).is_true()
		assert_bool(plants.is_cleared(MEADOW)).is_false()
	var walls: Array = _level.data["pareti"]
	for title in _level.finished_walls:
		(
			assert_bool(walls.any(func(wall: Dictionary) -> bool: return wall["nome"] == title))
			. is_true()
		)


## Every rack of the plan stops her, so every one has to be seen where it stands.
func test_every_rack_is_seen_where_it_stops_her() -> void:
	var seen: Array[AABB] = []
	for rack: MeshInstance3D in _level.get_node("Orti").find_children(
		"Rastrelliera*", "MeshInstance3D", true, false
	):
		seen.append(rack.transform * rack.get_aabb())
	for piece: Dictionary in _level.data["pezzi"]:
		if piece["nome"] != "rastrelliera del pesce":
			continue
		var box: Array = piece["scatola"]
		var middle := Vector3(box[0] + box[3], box[1] + box[4], box[2] + box[5]) * 0.5
		(
			assert_bool(seen.any(func(rack: AABB) -> bool: return rack.has_point(middle)))
			. override_failure_message("no rack at %s" % middle)
			. is_true()
		)


## Around the lookout the ground is her own: it holds her at the height of the plan, from the
## door to the foot of the steps.
func test_the_lookout_stands_on_its_ground() -> void:
	var shore: HarbourShore = _level.get_node("VedettaTerra")
	assert_array(shore.grounds).contains(["prato_vedetta"])
	var space := _level.get_world_3d().direct_space_state
	for spot: Vector2 in LOOKOUT_PATH:
		var from := Vector3(spot.x, LOOKOUT_FLOOR + 1.5, spot.y)
		var down := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 3.0)
		var hit := space.intersect_ray(down)
		assert_bool(hit.is_empty()).is_false()
		assert_float(hit["position"].y).is_equal_approx(LOOKOUT_FLOOR, 0.08)
