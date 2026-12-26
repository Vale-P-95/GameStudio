extends GdUnitTestSuite
## The village (I-13), the ink thread (I-26) and the hush before the Warden (I-10).

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"

var _runner: GdUnitSceneRunner
var _world: StillmereWorld


func before_test() -> void:
	GameSession.bestiary.load_state({})
	GameSession.cobbler.load_state({})
	_runner = scene_runner(WORLD)
	_world = _runner.scene() as StillmereWorld
	await PhysicsTicks.run(self, 3)


func after_test() -> void:
	get_tree().paused = false
	GameSession.bestiary.load_state({})
	GameSession.cobbler.load_state({})


func _village() -> Node3D:
	return _world.get_node("Details/VillageChanges") as Node3D


func test_each_creature_back_on_its_page_adds_three_props_to_the_village() -> void:
	assert_int(_village().get_child_count()).is_equal(0)
	for id: StringName in [&"hodag", &"kappa", &"tarantasio"]:
		GameSession.bestiary.catalogue(id)
		var group := _village().get_node(String(id))
		assert_int(group.get_child_count()).is_equal(3)
	assert_int(_village().get_child_count()).is_equal(3)


func test_a_loaded_save_shows_the_village_as_it_was_left() -> void:
	GameSession.bestiary.catalogue(&"kappa")
	var saved := GameSession.bestiary.save_state()
	GameSession.bestiary.load_state({})
	Events.game_loaded.emit(0)
	await PhysicsTicks.run(self, 2)
	assert_int(_village().get_child_count()).is_equal(0)
	GameSession.bestiary.load_state(saved)
	Events.game_loaded.emit(0)
	assert_object(_village().get_node_or_null("kappa")).is_not_null()


func test_the_ink_thread_follows_the_deer_trail_to_the_ford() -> void:
	var trail := _world.get_node("Details/InkTrail") as InkTrail
	var points := trail.points()
	var route: Array = _world.layout.paths()["deer_trail"]["pts"]
	assert_vector(Vector2(points[0].x, points[0].z)).is_equal_approx(
		Vector2(route[0][0], route[0][1]), Vector2.ONE
	)
	var last := points[points.size() - 1]
	assert_vector(Vector2(last.x, last.z)).is_equal_approx(
		Vector2(route[-1][0], route[-1][1]), Vector2.ONE
	)
	for point in points:
		assert_float(point.y).is_greater(_world.layout.water_level())


func test_the_land_hushes_on_the_way_to_the_warden_and_not_after() -> void:
	var centre := Vector2(60.0, 10.0)
	var radii := Vector2(170.0, 140.0)
	var at := func(dx: float) -> float:
		return WardenApproach.closeness(centre + Vector2(dx, 0.0), centre, radii, 80.0)
	assert_float(at.call(-260.0)).is_equal(0.0)
	assert_float(at.call(-210.0)).is_equal_approx(0.5, 0.01)
	assert_float(at.call(-170.0)).is_equal_approx(1.0, 0.01)
	assert_float(at.call(0.0)).is_equal(1.0)


func test_crossing_into_the_wardens_reach_sends_the_birds_up_and_notes_it() -> void:
	var birds := _world.get_node("Details/Birds") as BirdFlush
	assert_int(birds.count()).is_equal(0)
	var player := _world.player as Player
	player.global_position = Vector3(-130.0, player.global_position.y + 2.0, 10.0)
	await PhysicsTicks.run(self, 5)
	assert_int(birds.count()).is_equal(BirdFlush.BIRDS)
	assert_bool(GameSession.bestiary.has_note(BirdFlush.NOTE)).is_true()


func test_the_table_gives_three_clues_about_the_next_hunt() -> void:
	var table := _world.get_node("Details/CommonTable") as CommonTable
	var balloon := table.sit()
	await PhysicsTicks.run(self, 3)
	assert_array(GameSession.bestiary.notes()).contains(
		[&"stump_gouges", &"smell_zone", &"bellow_heard"]
	)
	assert_str(balloon.speaker()).is_not_empty()
	assert_str(balloon.line_text()).is_not_empty()
	balloon.queue_free()
	get_tree().paused = false
	GameSession.bestiary.catalogue(&"hodag")
	assert_str(table.next_hunt()).is_equal("kappa")


func test_the_cobblers_piece_is_ready_after_the_next_hunt_and_goes_on_the_pole() -> void:
	var player := _world.player as Player
	var path := CobblerOrders.OFFERS[1]
	var orders := GameSession.cobbler
	assert_bool(orders.place(path)).is_true()
	assert_bool(orders.place(CobblerOrders.OFFERS[0])).is_false()
	assert_bool(orders.collect()).is_false()
	GameSession.bestiary.catalogue(&"hodag")
	assert_bool(orders.collect()).is_true()
	orders.apply_to(player)
	assert_str(player.current_weapon().binding.resource_path).is_equal(path)


func test_the_cobbler_bench_is_saved() -> void:
	var orders := CobblerOrders.new()
	orders.found = true
	orders.place(CobblerOrders.OFFERS[0])
	var copy := CobblerOrders.new()
	copy.load_state(orders.save_state())
	assert_str(copy.order).is_equal(CobblerOrders.OFFERS[0])
	assert_bool(copy.found).is_true()


func test_a_freshly_written_line_is_drawn_letter_by_letter() -> void:
	assert_int(PenEffect.letters_shown(0.0, 40)).is_equal(0)
	assert_int(PenEffect.letters_shown(PenEffect.LINE_SECONDS / 2.0, 40)).is_equal(20)
	assert_int(PenEffect.letters_shown(10.0, 40)).is_equal(40)


func test_the_table_and_the_bench_are_modelled_pieces() -> void:
	var table := _world.get_node("Details/CommonTable")
	assert_int(table.find_children("*", "MeshInstance3D", true, false).size()).is_greater(2)
	assert_object(_world.get_node_or_null("Details/CobblerBench/Leprechaun")).is_not_null()


func test_the_cobbler_offers_his_pieces_and_takes_the_order() -> void:
	var bench := _world.get_node("Details/CobblerBench") as CobblerBench
	var balloon := bench.visit(_world.player)
	await PhysicsTicks.run(self, 3)
	balloon.complete()
	await PhysicsTicks.run(self, 3)
	assert_int(balloon.answers().size()).is_equal(4)
	balloon.answers()[1].pressed.emit()
	await PhysicsTicks.run(self, 3)
	assert_str(GameSession.cobbler.order).is_equal(CobblerOrders.OFFERS[1])
	balloon.queue_free()


## The fairies hang among the cattails by day, dance over their ring at dusk and go up above the
## reeds, for the whole evening, when Wren steps on it.
func test_the_fairies_dance_at_dusk_and_leave_when_their_ring_is_trodden() -> void:
	var ring := _world.get_node("Details/FairyRing") as FairyRing
	ring.set_process(false)
	assert_int(ring.fairies.size()).is_equal(FairyRing.MODELS.size())
	var wren: Node3D = auto_free(Node3D.new())
	add_child(wren)
	var evening := func(seconds: float, hour: float) -> void:
		for i in roundi(seconds * 30.0):
			ring.advance(1.0 / 30.0, null, hour)
	evening.call(2.0, 12.0)
	assert_int(ring.mood).is_equal(FairyRing.Mood.HIDDEN)
	evening.call(6.0, 19.0)
	assert_int(ring.mood).is_equal(FairyRing.Mood.DANCING)
	for fairy in ring.fairies:
		assert_float(Vector2(fairy.position.x, fairy.position.z).length()).is_less(FairyRing.RADIUS)
	wren.global_position = ring.global_position
	ring.advance(1.0 / 30.0, wren, 19.0)
	evening.call(8.0, 19.0)
	assert_int(ring.mood).is_equal(FairyRing.Mood.WARY)
	for fairy in ring.fairies:
		assert_float(fairy.position.y).is_greater(2.0)
	evening.call(1.0, 7.0)
	assert_int(ring.mood).is_equal(FairyRing.Mood.HIDDEN)


## The little folk market stands under the bridge by day; at dusk its lanterns are lit and
## a fairy minds each of three stalls, standing over the counter.
func test_the_little_folk_market_opens_at_dusk() -> void:
	var market := _world.get_node("Details/LittleFolkMarket") as LittleFolkMarket
	market.set_process(false)
	var stalls := market.find_children("marsh_stall_*", "MeshInstance3D", false, false)
	assert_int(stalls.size()).is_equal(LittleFolkMarket.STALLS.size())
	for stall: MeshInstance3D in stalls:
		assert_object(stall.mesh).is_not_null()
	assert_int(market.fairies.size()).is_equal(LittleFolkMarket.KEPT.size())
	market.advance(1.0 / 30.0, 5.0, 12.0)
	for fairy in market.fairies:
		assert_bool(fairy.visible).is_false()
	market.advance(1.0 / 30.0, 5.0, 19.0)
	for fairy in market.fairies:
		assert_bool(fairy.visible).is_true()


## At dusk the false lights run round the bog; turning the cloak puts them out and shows the
## true way, and by day all is still.
func test_the_turned_cloak_breaks_the_false_lights() -> void:
	var marsh := _world.get_node("Details/MarshLights") as MarshLights
	marsh.set_process(false)
	marsh.advance(0.1, null, 12.0)
	marsh.turn(null)
	assert_int(marsh.state).is_equal(MarshLights.State.ASLEEP)
	marsh.advance(0.1, null, 19.0)
	assert_int(marsh.state).is_equal(MarshLights.State.LURING)
	assert_bool(marsh.way.visible).is_false()
	marsh.turn(null)
	assert_int(marsh.state).is_equal(MarshLights.State.TURNING)
	for i in roundi(MarshLights.EFFECT_AT * 10.0) + 1:
		marsh.advance(0.1, null, 19.0)
	assert_int(marsh.state).is_equal(MarshLights.State.REVEALED)
	assert_bool(marsh.way.visible).is_true()
	# The gleams go out softly: smaller at every step, and gone when the fade is over.
	var fading := marsh.lights[0].scale.x
	marsh.advance(0.1, null, 19.0)
	assert_float(marsh.lights[0].scale.x).is_less(fading)
	for i in ceili(MarshLights.LIGHTING * 10.0):
		marsh.advance(0.1, null, 19.0)
	assert_int(marsh.state).is_equal(MarshLights.State.REVEALED)
	for light in marsh.lights:
		assert_bool(light.visible).is_false()
	marsh.advance(0.1, null, 9.0)
	assert_int(marsh.state).is_equal(MarshLights.State.ASLEEP)
