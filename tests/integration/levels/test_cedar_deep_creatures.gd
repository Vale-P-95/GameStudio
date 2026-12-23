extends GdUnitTestSuite
## Cedar Deep shows its two adversaries, not test boxes
## (design/art/revisione-grafica-2026-12-22.md, item 2).

const SCENE := "res://src/levels/cedar_deep/cedar_deep_world.tscn"


func test_the_two_adversaries_stand_where_the_layout_puts_them() -> void:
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
