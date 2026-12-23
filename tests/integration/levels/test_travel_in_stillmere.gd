extends GdUnitTestSuite
## Travel between refuges and the faster sprint on a known road, in the real land (D-062).

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"
## Physics ticks for Wren to settle on the ground after a move.
const SETTLE := 30

var _runner: GdUnitSceneRunner
var _world: StillmereWorld


func before_test() -> void:
	GameSession.travel.load_state({})
	_runner = scene_runner(WORLD)
	_world = _runner.scene() as StillmereWorld
	await PhysicsTicks.run(self, 3)


func after_test() -> void:
	get_tree().paused = false
	GameSession.travel.load_state({})
	GameSession.stores.load_state({})


func test_a_refuge_is_solid_ground_after_the_move() -> void:
	var player := _world.player as Player
	for id: String in ["S06f", "S08a", "S09c", "S04f"]:
		var at := _world.layout.poi_position(id)
		player.velocity = Vector3.ZERO
		player.global_position = at + Vector3.UP * 0.5
		player.reset_physics_interpolation()
		await PhysicsTicks.run(self, SETTLE)
		assert_float(player.global_position.y).is_greater(at.y - 1.0)


func test_a_road_is_fast_only_once_walked_and_left_behind() -> void:
	var player := _world.player as Player
	var walker := _world.get_node("RoadWalker") as RoadWalker
	var road: Array = _world.layout.paths()["archive_road"]["pts"]
	var start := Vector3(float(road[0][0]), 0.0, float(road[0][1]))
	walker.look(start)
	assert_bool(player.on_known_road).is_false()
	walker.look(start + Vector3(0.0, 0.0, -walker.config.learn_distance * 2.0))
	walker.look(start)
	assert_bool(player.on_known_road).is_true()
	assert_array(walker.known_lines()).is_not_empty()


func test_the_guides_ask_for_their_fare() -> void:
	GameSession.stores.load_state({})
	var screen := TravelScreen.new()
	var refuge := {"land": WORLD, "id": "S09c", "spot": Vector3.ZERO}
	screen.setup([refuge] as Array[Dictionary], GameSession.stores, 5)
	add_child(screen)
	var trips: Array = []
	screen.chosen.connect(func(r: Dictionary) -> void: trips.append(r))
	screen.choose(refuge)
	assert_array(trips).is_empty()
	GameSession.stores.add_coins(5)
	screen.choose(refuge)
	assert_int(trips.size()).is_equal(1)
	assert_int(GameSession.stores.coins).is_equal(0)
