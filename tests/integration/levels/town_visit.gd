## A visit to the little town of the Levante for its test suites: the level, whole, and Wren with
## her real controller put down in it.
extends RefCounted

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_town.tscn")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const Walks := preload("res://tests/integration/levels/test_narrows_zone_walk.gd")
## Ticks she is given for a way that the sea may shut.
const CROSSING := 1500


## How she got on along a way.
class Outcome:
	extends RefCounted
	var fault := ""
	## Corners she got to, and how many times the sea gave her back.
	var reached := 0
	var given_back := 0
	## Whether she did more than walk.
	var vaulted := false
	## Nearest the camera came to her head (m).
	var eye := INF


var level: NarrowsTown
var _suite: GdUnitTestSuite
var _steps_per_frame := Engine.max_physics_steps_per_frame


func _init(suite: GdUnitTestSuite) -> void:
	_suite = suite
	Engine.max_physics_steps_per_frame = 1
	level = LEVEL.instantiate()
	level.with_player = false
	suite.add_child(level)


func end() -> void:
	Engine.max_physics_steps_per_frame = _steps_per_frame
	level.free()


## The whole town, with the sea of today.
func begin_again() -> void:
	level.set_tide("oggi")
	level.town.walker = null
	level.town.bring(LevanteTown.State.WHOLE)
	await PhysicsTicks.run(_suite, 3)


func place(title: String) -> Vector3:
	return NarrowsPorto.point_of(level.data["luoghi"][title]["punto"])


func wren_at(at: Vector3) -> Player:
	var wren: Player = PLAYER.instantiate()
	wren.read_device_input = false
	wren.position = at + Vector3.UP * 0.1
	level.add_child(wren)
	# As for the camera on the screen: see test_narrows_wider_walk.
	wren.camera_rig.pcam.process_priority = 300
	NarrowsPorto.welcome(wren)
	return wren


## Goes along one of the ways of the plan with leaps and vaults.
func climb(title: String) -> Outcome:
	return await climb_along(level.data["prove"][title])


func climb_along(stops: Array, sprints := false) -> Outcome:
	var way := Walks.Climb.new()
	way.stops = stops
	way.wren = wren_at(NarrowsPorto.point_of(stops[0]["punto"]))
	await PhysicsTicks.run(_suite, 20)
	way.wren.input.sprint = sprints
	var outcome := Outcome.new()
	while not way.is_over():
		way.step()
		outcome.vaulted = outcome.vaulted or way.wren.state != Player.State.MOVE
		await _suite.get_tree().physics_frame
		var head := way.wren.global_position + Vector3.UP * 1.5
		var eye := way.wren.camera_rig.pcam.global_position.distance_to(head)
		outcome.eye = minf(outcome.eye, eye)
	outcome.fault = way.fault
	way.wren.free()
	return outcome


## Walks along `way` with this tide, until she is there or the sea has given her back twice.
func walk_with_tide(way: Array, tide: String) -> Outcome:
	level.set_tide(tide)
	var walk := Walks.Walk.new()
	for corner: Array in way:
		walk.corners.append(NarrowsPorto.point_of(corner))
	walk.wren = wren_at(walk.corners[0])
	level.player = walk.wren
	level._firm.origin = walk.corners[0]
	await PhysicsTicks.run(_suite, 20)
	var outcome := Outcome.new()
	var was := walk.wren.global_position
	for tick in CROSSING:
		if walk.is_over() or outcome.given_back > 1:
			break
		walk.step()
		await _suite.get_tree().physics_frame
		if walk.wren.global_position.distance_to(was) > 1.0:
			outcome.given_back += 1
		was = walk.wren.global_position
	level.player = null
	outcome.reached = walk.next
	outcome.fault = "" if outcome.given_back > 0 else walk.fault
	walk.wren.free()
	return outcome
