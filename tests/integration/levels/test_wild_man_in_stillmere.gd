extends GdUnitTestSuite
## The Wild Man in his level: at the oak first, at home later, silent when offended.

const WORLD := "res://src/levels/stillmere/stillmere_world.tscn"

var _story: Dictionary
var _world: StillmereWorld
var _scenes: WildManScenes


func before_test() -> void:
	_story = GameSession.story.save_state()
	GameSession.story.load_state({})
	GameSession.bestiary.load_state({})
	_world = auto_free((load(WORLD) as PackedScene).instantiate())
	add_child(_world)
	_scenes = _world.get_node("WildManScenes")
	await PhysicsTicks.run(self, 3)


func after_test() -> void:
	get_tree().paused = false
	GameSession.story.load_state(_story)
	GameSession.bestiary.load_state({})


func test_he_waits_at_the_oak_then_seated_at_home() -> void:
	var man := _scenes.man
	assert_float(Vector2(man.position.x, man.position.z).distance_to(WildManScenes.OAK)).is_less(
		0.1
	)
	assert_float(man.position.y).is_equal_approx(
		_world.height_at(man.position.x, man.position.z), 0.05
	)
	GameSession.story.tracking_taught = true
	Events.game_loaded.emit(0)
	assert_int(man.rest).is_equal(WildMan.Rest.SEATED)
	assert_float(Vector2(man.position.x, man.position.z).distance_to(WildManScenes.SEAT)).is_less(
		1.0
	)


func test_the_oak_scene_opens_his_first_talk() -> void:
	_world.scene_triggered.emit(WildManScenes.FIRST_TALK)
	await PhysicsTicks.run(self, 3)
	var talk := _world.get_node("NpcTalk") as NpcTalk
	assert_object(talk.balloon).is_not_null()
	assert_str(talk.balloon.speaker()).is_not_empty()
	# The world waits, and he does not.
	assert_bool(get_tree().paused).is_true()
	assert_bool(_scenes.man.can_process()).is_true()


func test_offended_he_falls_silent_until_wren_rests() -> void:
	_scenes.man.wronged.emit()
	assert_bool(_scenes.is_angry()).is_true()
	await PhysicsTicks.run(self, 3)
	assert_int(_scenes.station.process_mode).is_equal(Node.PROCESS_MODE_DISABLED)
	_world.scene_triggered.emit(WildManScenes.FIRST_TALK)
	await PhysicsTicks.run(self, 2)
	assert_bool(is_instance_valid((_world.get_node("NpcTalk") as NpcTalk).balloon)).is_false()
	_world.rested.emit("S04", "")
	assert_bool(_scenes.is_angry()).is_false()
	assert_str(_scenes.next_cue()).is_equal(WildManScenes.FIRST_TALK)
