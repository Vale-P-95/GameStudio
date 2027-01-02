extends GdUnitTestSuite
## Wren goes round the little town of the Levante (greybox) with her real controller: bridge, ford,
## quay and market, and the ways of the next steps. The tide shuts the ford, and the town is not in
## memory where nobody sees it.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_town.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const ZONES := "res://src/levels/narrows_porto/data/zone_grigio.json"
const Walks := preload("res://tests/integration/levels/test_narrows_zone_walk.gd")
const HEIGHT_SLACK := 0.4
const CAMERA_NEAR := 1.2
const EYE := 0.05
const SEWER := "Fogna dei contrabbandieri"
const SHELF := "Grotta: dal pontile al ripiano nascosto"
## Longest wait (ticks) for the town to come up.
const COMES_UP := 600
## Ticks she is given to cross the ford.
const CROSSING := 1500
## Most triangles of the town drawn from afar, and of its cliffs, which are always there.
const MASSES_MOST := 9000
const SKYLINE_MOST := 1200
## Most triangles of what hides the town from itself, drawn by the processor at every frame.
const SCREENS_MOST := 2000
## How far to the side (m) a street is measured, and by what steps.
const WIDEST := 20.0
const STRIDE := 0.05

var _level: NarrowsTown
var _steps_per_frame := 0


func before() -> void:
	_steps_per_frame = Engine.max_physics_steps_per_frame
	Engine.max_physics_steps_per_frame = 1
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)


func after() -> void:
	Engine.max_physics_steps_per_frame = _steps_per_frame
	_level.free()


func before_test() -> void:
	_level.set_tide("oggi")
	_level.town.walker = null
	_level.town.bring(LevanteTown.State.WHOLE)
	await PhysicsTicks.run(self, 3)


func _wren_at(at: Vector3) -> Player:
	var wren: Player = PLAYER.instantiate()
	wren.read_device_input = false
	wren.position = at + Vector3.UP * 0.1
	_level.add_child(wren)
	# As for the camera on the screen: see test_narrows_wider_walk.
	wren.camera_rig.pcam.process_priority = 300
	NarrowsPorto.welcome(wren)
	return wren


func _ways() -> Array:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(NarrowsTown.TOWN))
	return plan["percorsi"].keys()


func _walk_all(back: bool) -> PackedStringArray:
	var walks: Array = []
	for title: String in _ways():
		var walk := Walks.Walk.new()
		walk.title = title
		for corner: Array in _level.data["percorsi"][title]["punti"]:
			walk.corners.append(NarrowsPorto.point_of(corner))
		if back:
			walk.corners.reverse()
		walk.wren = _wren_at(walk.corners[0])
		for other: Walks.Walk in walks:
			walk.wren.add_collision_exception_with(other.wren)
			other.wren.add_collision_exception_with(walk.wren)
		walks.append(walk)
	await PhysicsTicks.run(self, 20)
	var faults: Dictionary[String, bool] = {}
	var ticks := 0
	while walks.any(func(walk: Walks.Walk) -> bool: return not walk.is_over()):
		for walk: Walks.Walk in walks:
			if walk.is_over():
				continue
			walk.step()
			if ticks % 6 == 0:
				var seen := _camera_fault(walk.wren)
				if seen != "":
					var where := walk.wren.global_position.round()
					faults["%s: telecamera in %s, %s" % [walk.title, where, seen]] = true
		ticks += 1
		await get_tree().physics_frame
	for walk: Walks.Walk in walks:
		var tall := walk.wren.global_position.y
		if walk.fault == "" and absf(tall - walk.corners[-1].y) > HEIGHT_SLACK:
			walk.fault = "arriva a quota %.2f" % tall
		if walk.fault != "":
			faults["%s: %s" % [walk.title, walk.fault]] = true
		walk.wren.free()
	return faults.keys()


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
	var room := rig.pcam.global_position.distance_to(wren.global_position + Vector3.UP * 1.5)
	return "" if room > CAMERA_NEAR else "a %.2f m da lei" % room


func test_every_way_of_the_town_there() -> void:
	assert_str("\n".join(await _walk_all(false))).is_empty()


func test_every_way_of_the_town_back() -> void:
	assert_str("\n".join(await _walk_all(true))).is_empty()


## The path from the beach was under the high water: now it is the dry way to the town.
func test_the_path_by_the_sea_stays_dry() -> void:
	await PhysicsTicks.run(self, 3)
	var space := _level.get_world_3d().direct_space_state
	for at: Vector2 in [Vector2(54, 7.9), Vector2(60, 6.3), Vector2(66, 4.5), Vector2(74, 2.7)]:
		var from := Vector3(at.x, 5.0, at.y)
		var hit := space.intersect_ray(
			PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 9.0)
		)
		assert_float(hit["position"].y).is_greater(HarbourTide.levels["alta viva"])


## Whether on this way of the plan she gets to the end and does more than walk.
func _vaults(title: String) -> bool:
	var climb := Walks.Climb.new()
	climb.stops = _level.data["prove"][title]
	climb.wren = _wren_at(NarrowsPorto.point_of(climb.stops[0]["punto"]))
	await PhysicsTicks.run(self, 20)
	var vaulted := false
	while not climb.is_over():
		climb.step()
		vaulted = vaulted or climb.wren.state != Player.State.MOVE
		await get_tree().physics_frame
	assert_str(climb.fault).is_empty()
	climb.wren.free()
	return vaulted


func test_she_vaults_the_bench_of_the_market() -> void:
	assert_bool(await _vaults("Mercato: scavalca il banco di pietra")).is_true()


func test_she_vaults_the_staves_of_the_coopers() -> void:
	assert_bool(await _vaults("Bottai: scavalca le doghe pronte")).is_true()


## The town hides itself behind boxes of its own, away from the account of the harbour.
func test_the_screens_of_the_town_stay_in_their_account() -> void:
	var screens: OccluderInstance3D = _level.town.get_node("Whole/Screens")
	assert_int(screens.occluder.get_indices().size() / 3).is_between(1, SCREENS_MOST)
	_level.town.bring(LevanteTown.State.MASSES)
	await PhysicsTicks.run(self, 3)
	assert_array(_level.town.find_children("*", "OccluderInstance3D", true, false)).is_empty()


func test_she_rolls_across_the_square() -> void:
	var stops: Array = _level.data["prove"]["Mercato: capriola dal pozzo alla piazza"]
	var from := NarrowsPorto.point_of(stops[0]["punto"])
	var wren := _wren_at(from)
	await PhysicsTicks.run(self, 20)
	wren.camera_rig.yaw = MovementMath.yaw_of(NarrowsPorto.point_of(stops[1]["punto"]) - from)
	wren.input.move = Vector2(0.0, -1.0)
	wren.input.dodge_pressed = true
	await get_tree().physics_frame
	await get_tree().physics_frame
	assert_int(wren.state).is_equal(Player.State.DODGE)
	wren.input.dodge_pressed = false
	for tick in 90:
		await get_tree().physics_frame
	assert_float(wren.global_position.y).is_equal_approx(from.y, 0.1)
	assert_float(wren.global_position.distance_to(from)).is_greater(3.0)
	wren.free()


func _try_the_ford(tide: String) -> Vector2i:
	return await _try(_level.data["guado"], tide)


## Where she gets to along `way` with this tide: the number of corners, and how many times the sea
## gave her back.
func _try(way: Array, tide: String) -> Vector2i:
	_level.set_tide(tide)
	var walk := Walks.Walk.new()
	for corner: Array in way:
		walk.corners.append(NarrowsPorto.point_of(corner))
	walk.wren = _wren_at(walk.corners[0])
	_level.player = walk.wren
	_level._firm.origin = walk.corners[0]
	await PhysicsTicks.run(self, 20)
	var given_back := 0
	var was := walk.wren.global_position
	for tick in CROSSING:
		if walk.is_over() or given_back > 1:
			break
		walk.step()
		await get_tree().physics_frame
		if walk.wren.global_position.distance_to(was) > 1.0:
			given_back += 1
		was = walk.wren.global_position
	_level.player = null
	var reached := walk.next
	assert_bool(walk.fault == "" or given_back > 0).override_failure_message(walk.fault).is_true()
	walk.wren.free()
	return Vector2i(reached, given_back)


func test_the_ford_is_open_with_the_low_water_and_today() -> void:
	for tide: String in ["bassa media", "oggi"]:
		var end := await _try_the_ford(tide)
		assert_int(end.x).override_failure_message(tide).is_equal(_level.data["guado"].size())
		assert_int(end.y).is_equal(0)


func test_the_high_water_shuts_the_ford_and_gives_her_back() -> void:
	var end := await _try_the_ford("alta media")
	assert_int(end.x).is_less(_level.data["guado"].size())
	assert_int(end.y).is_greater(0)


func test_every_new_place_has_ground_and_room() -> void:
	var space := _level.get_world_3d().direct_space_state
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(NarrowsTown.TOWN))
	for title: String in plan["luoghi"]:
		var at := NarrowsPorto.point_of(plan["luoghi"][title]["punto"])
		var hit := space.intersect_ray(
			PhysicsRayQueryParameters3D.create(at + Vector3.UP, at + Vector3.DOWN)
		)
		assert_bool(hit.is_empty()).override_failure_message(title + ": nel vuoto").is_false()
		if hit.is_empty():
			continue
		assert_float(hit["position"].y).override_failure_message(title).is_equal_approx(at.y, 0.1)
		(
			assert_bool(TraversalProbe.fits(space, at, 0.35, 1.8, 1))
			. override_failure_message(title + ": non ci sta")
			. is_true()
		)


## The widths of the plan (D-147), from wall to wall and from wall to drop, in the game itself.
func test_the_streets_have_room_for_people_and_carts() -> void:
	var space := _level.get_world_3d().direct_space_state
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(NarrowsTown.TOWN))
	assert_int(plan["larghezze"].size()).is_greater(0)
	for place: Dictionary in plan["larghezze"]:
		var turn := deg_to_rad(place["gradi"])
		var aside := Vector3(-sin(turn), 0.0, cos(turn))
		var wide := 0.0
		for side: float in [-1.0, 1.0]:
			wide += _room_towards(space, NarrowsPorto.point_of(place["punto"]), aside * side)
		var words := "%s: largo %.1f, minimo %.1f" % [place["nome"], wide, place["minimo"]]
		assert_float(wide).override_failure_message(words).is_greater_equal(place["minimo"] - 0.1)


## How far (m) from `at` there is ground and nothing in the way, up to WIDEST.
func _room_towards(space: PhysicsDirectSpaceState3D, at: Vector3, way: Vector3) -> float:
	var ground := at.y
	var gone := 0.0
	while gone < WIDEST:
		var next := at + way * (gone + STRIDE)
		next.y = ground
		var ray := PhysicsRayQueryParameters3D.create(
			next + Vector3.UP * 1.8, next + Vector3.DOWN * 0.6, NarrowsPorto.WORLD_LAYER
		)
		ray.hit_from_inside = true
		var hit := space.intersect_ray(ray)
		if hit.is_empty() or hit["position"].y > ground + 0.45:
			break
		ground = hit["position"].y
		gone += STRIDE
	return gone


## From no place of the harbour of today is the whole town up, and what can be seen of it is drawn.
func test_the_harbour_of_today_carries_only_what_it_sees() -> void:
	_level.town.bring(LevanteTown.State.MASSES)
	await PhysicsTicks.run(self, 3)
	assert_int(_level.town.find_children("*", "CollisionObject3D", true, false).size()).is_equal(0)
	var corners := PackedVector3Array()
	for drawn: MeshInstance3D in _level.town.find_children("Town_*", "", true, false):
		if drawn.get_parent().name != &"Skyline":
			corners.append_array(drawn.mesh.get_faces())
	assert_int(corners.size() / 3).is_between(1, MASSES_MOST)
	_level.town.bring(LevanteTown.State.AWAY)
	await PhysicsTicks.run(self, 3)
	var left := 0
	for drawn: MeshInstance3D in _level.town.find_children("*", "MeshInstance3D", true, false):
		left += drawn.mesh.get_faces().size() / 3
	assert_int(left).is_between(1, SKYLINE_MOST)
	var space := _level.get_world_3d().direct_space_state
	var places: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ZONES))["luoghi"]
	var faults: PackedStringArray = []
	for title: String in places:
		var at := NarrowsPorto.point_of(places[title]["punto"])
		var wanted := _level.town.wanted_at(at)
		if wanted == LevanteTown.State.WHOLE:
			faults.append(title + ": la carica intera")
		if wanted != LevanteTown.State.AWAY:
			continue
		var eye := at + Vector3.UP * 2.4
		for corner in corners:
			if corner.y < 0.0:
				continue
			var ray := PhysicsRayQueryParameters3D.create(eye, corner, 1)
			if space.intersect_ray(ray).is_empty():
				faults.append("%s: vede %s, che non c'è" % [title, corner])
				break
	assert_str("\n".join(faults)).is_empty()


## She runs in from the salt pans: the ground is there before her, without the game stopping.
func test_the_town_comes_up_before_she_gets_there() -> void:
	var town := _level.town
	town.bring(LevanteTown.State.AWAY)
	var wren := Node3D.new()
	_level.add_child(wren)
	wren.global_position = Vector3(70.0, 1.2, 4.0)
	town.walker = wren
	var ready_at := INF
	for tick in COMES_UP:
		wren.global_position.x = minf(wren.global_position.x + 6.0 / 60.0, 106.0)
		await get_tree().physics_frame
		if town.state == LevanteTown.State.WHOLE:
			ready_at = wren.global_position.x
			break
	assert_float(ready_at).is_less(106.0)
	wren.global_position = Vector3(24.2, 10.5, -24.35)
	for tick in COMES_UP:
		await get_tree().physics_frame
		if town.state == LevanteTown.State.AWAY:
			break
	assert_int(town.state).is_equal(LevanteTown.State.AWAY)
	town.walker = null
	wren.free()


## The way of the sewer from the corner nearest to `from` to the one nearest to `to`.
func _part_of_the_sewer(from: Vector3, to: Vector3) -> Array:
	var way: Array = _level.data["percorsi"][SEWER]["punti"]
	var nearest := func(at: Vector3) -> int:
		var best := 0
		for i in way.size():
			var gap := NarrowsPorto.point_of(way[i]).distance_to(at)
			if gap < NarrowsPorto.point_of(way[best]).distance_to(at):
				best = i
		return best
	return way.slice(nearest.call(from), nearest.call(to) + 1)


func _place(title: String) -> Vector3:
	return NarrowsPorto.point_of(_level.data["luoghi"][title]["punto"])


func test_the_sewer_is_open_with_the_low_water_and_today() -> void:
	var way := _part_of_the_sewer(_place("Bocca della fogna"), _place("Grotta"))
	for tide: String in ["bassa media", "oggi"]:
		var end := await _try(way, tide)
		assert_int(end.x).override_failure_message(tide).is_equal(way.size())
		assert_int(end.y).is_equal(0)


func test_the_high_water_shuts_the_mouth_of_the_sewer() -> void:
	var way := _part_of_the_sewer(NarrowsPorto.point_of([160.0, 3.5, 7.0]), _place("Grotta"))
	var end := await _try(way, "alta media")
	assert_int(end.x).is_less(way.size())
	assert_int(end.y).is_greater(0)


## Whoever is inside when the sea shuts the mouth stands dry, and goes out by the yard.
func test_nobody_is_trapped_in_the_cave_by_the_highest_water() -> void:
	var foot := _place("Grotta")
	assert_float(foot.y).is_greater(HarbourTide.levels["alta viva"])
	var cave: Array = _level.data["percorsi"]["Grotta sotto il mercato"]["punti"]
	var dry: Array = cave.filter(func(at: Array) -> bool: return absf(at[1] - foot.y) < 0.05)
	assert_int(dry.size()).is_greater(3)
	var way: Array = _level.data["percorsi"][SEWER]["punti"]
	way = way.slice(way.find(_part_of_the_sewer(foot, foot)[0]))
	var end := await _try(way, "alta viva")
	assert_int(end.x).is_equal(way.size())
	assert_int(end.y).is_equal(0)


## Whether from the pier of the cave she gets up to the hidden shelf with this tide: by the raft, or
## at a run, with one leap.
func _gets_to_the_shelf(tide: String, at_once := false) -> bool:
	_level.set_tide(tide)
	var raft := _level.rafts[0]
	await PhysicsTicks.run(self, 240)
	var climb := Walks.Climb.new()
	climb.stops = _level.data["prove"][SHELF].duplicate(true)
	if at_once:
		climb.stops.remove_at(1)
		climb.stops[1]["salta"] = true
	else:
		climb.stops[1]["punto"][1] = raft.position.y
	climb.wren = _wren_at(NarrowsPorto.point_of(climb.stops[0]["punto"]))
	await PhysicsTicks.run(self, 20)
	climb.wren.input.sprint = at_once
	while not climb.is_over():
		climb.step()
		await get_tree().physics_frame
	climb.wren.free()
	return climb.fault == ""


func test_only_the_high_water_lifts_her_to_the_hidden_shelf() -> void:
	assert_bool(await _gets_to_the_shelf("alta media")).is_true()
	assert_bool(await _gets_to_the_shelf("alta viva")).is_true()


func test_the_low_water_leaves_the_hidden_shelf_out_of_reach() -> void:
	assert_bool(await _gets_to_the_shelf("oggi")).is_false()
	assert_bool(await _gets_to_the_shelf("bassa media")).is_false()
	assert_bool(await _gets_to_the_shelf("oggi", true)).is_false()


func test_she_drops_from_the_market_into_the_yard() -> void:
	await _vaults("Dogana: dal mercato giu' nel cortile")


func test_she_climbs_from_the_yard_to_the_market() -> void:
	assert_bool(await _vaults("Dogana: dal cortile su al mercato")).is_true()


func test_she_climbs_the_stair_of_the_giants() -> void:
	assert_bool(await _vaults("Scala dei giganti: su")).is_true()


func test_she_comes_down_the_stair_of_the_giants() -> void:
	await _vaults("Scala dei giganti: giu'")
