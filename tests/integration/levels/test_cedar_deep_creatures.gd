extends GdUnitTestSuite
## Cedar Deep shows its adversaries, not test boxes
## (design/art/revisione-grafica-2026-12-22.md, item 2).

const SCENE := "res://src/levels/cedar_deep/cedar_deep_world.tscn"


func test_the_adversaries_stand_where_the_layout_puts_them() -> void:
	var world: CedarDeepWorld = auto_free((load(SCENE) as PackedScene).instantiate())
	add_child(world)
	assert_array(world.find_children("*Placeholder", "", true, false)).is_empty()
	var humbaba := world.get_node("Creatures/Humbaba") as Humbaba
	assert_object(humbaba).is_not_null()
	var keeper: Array = world.layout.arena("humbaba")["keeper_spot"]
	var at := Vector2(humbaba.position.x, humbaba.position.z)
	assert_float(at.distance_to(Vector2(float(keeper[0]), float(keeper[1])))).is_less(0.5)

	var watcher := world.get_node("Creatures/Sasabonsam") as Sasabonsam
	assert_array(watcher.find_children("*", "MeshInstance3D", true, false)).is_not_empty()
	var arena := world.layout.arena("sasabonsam")
	var cedar: Dictionary = arena["cedars"][2]
	var from_bark := (
		Vector2(watcher.position.x, watcher.position.z).distance_to(
			Vector2(float(cedar["x"]), float(cedar["z"]))
		)
		- float(cedar["trunk_r"])
	)
	assert_float(from_bark).is_equal_approx(CedarDeepWorld.SASABONSAM_PERCH, 0.05)
	# He waits alive: the clip runs, and the head can follow Wren.
	var clips: AnimationPlayer = watcher.find_children("*", "AnimationPlayer", true, false)[0]
	assert_str(clips.current_animation).is_equal("PerchIdle")
	assert_array(watcher.find_children("Gaze", "", true, false)).is_not_empty()
	# His hooks close on a bough, not on the air.
	assert_object(world.get_node_or_null("Creatures/SasabonsamBough")).is_not_null()
	assert_object(watcher.bough).is_not_null()
	assert_int(watcher.place).is_equal(Sasabonsam.Place.BOUGH)

	# The mapinguari waits on his own feet in the marsh, away from the main road.
	var beast := world.get_node("Creatures/Mapinguari") as Mapinguari
	var marsh := world.layout.poi_position("F01")
	assert_float(Vector2(beast.position.x - marsh.x, beast.position.z - marsh.z).length()).is_less(
		0.5
	)
	assert_float(beast.position.y).is_equal_approx(world.height_at(marsh.x, marsh.z), 0.1)
	assert_array(beast.find_children("*", "MapinguariEye", true, false)).is_not_empty()


## The leshy's ring in the real wood: the stump of the kit, the clues on the ground, a road in
## that is free, and a talk with the wife who waits at C04b.
func test_the_ring_of_the_leshy_is_in_the_wood() -> void:
	var before := GameSession.story.save_state()
	GameSession.story.load_state({})
	var world: CedarDeepWorld = auto_free((load(SCENE) as PackedScene).instantiate())
	add_child(world)
	await PhysicsTicks.run(self, 3)
	var scenes := world.get_node("LeshyScenes") as LeshyScenes
	assert_object(scenes.man).is_not_null()
	assert_bool(scenes.man.visible).is_false()
	assert_float(scenes.start.distance_to(scenes.center)).is_equal_approx(
		scenes.radius - LeshyScenes.INSIDE, 0.1
	)
	assert_int(world.objects.placed("forest_offering_stump")).is_equal(1)
	for place in scenes.clues.get_children():
		var spot := (place as Node3D).position
		assert_float(spot.y).is_equal_approx(world.height_at(spot.x, spot.z), 0.05)
		assert_bool(world.dressing.is_kept_clear(spot.x, spot.z)).is_true()
	var talk := world.get_node("NpcTalk") as NpcTalk
	assert_bool(talk.people.has("Wife")).is_true()
	# Before any clue, nothing at the stump asks for a key.
	assert_int(scenes.station.process_mode).is_equal(Node.PROCESS_MODE_DISABLED)
	GameSession.story.load_state(before)
