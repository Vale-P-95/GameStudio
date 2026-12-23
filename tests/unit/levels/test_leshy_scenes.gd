extends GdUnitTestSuite
## The leshy's ring: what comes out, when, and how one gets out of it
## (design/mechanics/incontro-leshy.md; script of act 2, 5.2). The land is a flat one with the
## real layout: the whole level is tested in tests/integration/levels.

const SCRIPT := "res://src/data/dialogue/act2_cedar_deep.dialogue"
const WRITTEN := "res://design/narrative/dialogue/act2_cedar_deep.dialogue"


class FlatCedarDeep:
	extends CedarDeepWorld

	## Rise of the ground for each metre towards +X.
	var slope := 0.0

	func _ready() -> void:
		layout = StillmereLayout.load_file(layout_path)
		environment = Environment.new()
		environment.fog_mode = Environment.FOG_MODE_DEPTH
		environment.fog_depth_begin = 35.0
		environment.fog_depth_end = 240.0
		environment.fog_density = 0.3
		player = CharacterBody3D.new()
		player.add_to_group(&"player")
		add_child(player)

	func height_at(x: float, _z: float) -> float:
		return x * slope


var _story: Dictionary
var _book: Dictionary
var _world: FlatCedarDeep
var _scenes: LeshyScenes


func before_test() -> void:
	_story = GameSession.story.save_state()
	_book = GameSession.bestiary.save_state()
	GameSession.story.load_state({})
	GameSession.bestiary.load_state({})
	_world = auto_free(FlatCedarDeep.new())
	var talk := NpcTalk.new()
	talk.name = "NpcTalk"
	talk.poi = "C04b"
	talk.cue = LeshyScenes.WIFE_TALK
	talk.cast = [["Wife", &"spinner", Vector2.ZERO]]
	talk.script_path = SCRIPT
	_world.add_child(talk)
	_scenes = LeshyScenes.new()
	_world.add_child(_scenes)
	add_child(_world)
	await get_tree().process_frame
	await get_tree().process_frame


func after_test() -> void:
	get_tree().paused = false
	GameSession.story.load_state(_story)
	GameSession.bestiary.load_state(_book)


## Walks Wren to `at` in small steps, as somebody who does not travel.
func _go(at: Vector2) -> void:
	var from := Vector2(_world.player.position.x, _world.player.position.z)
	var steps := ceili(from.distance_to(at) / 6.0)
	for i in steps:
		var spot := from.lerp(at, float(i + 1) / steps)
		_world.player.position = Vector3(spot.x, 0.0, spot.y)
		_scenes._process(0.01)


func _enter_ring() -> void:
	_world.player.position = Vector3(-84.0, 0.0, 332.0)
	_scenes._process(0.01)
	_go(_scenes.start.move_toward(_scenes.center, 6.0))


func test_the_script_of_the_game_is_the_written_one() -> void:
	assert_object(load(SCRIPT)).is_not_null()
	assert_str(FileAccess.get_file_as_string(SCRIPT)).is_equal(
		FileAccess.get_file_as_string(WRITTEN)
	)


func test_his_gestures_answer_to_lines_of_the_script() -> void:
	var scene := FileAccess.get_file_as_string(SCRIPT).split("~ c5_leshy\n")[1].split("\n~ ")[0]
	var starts: Array = LeshyScenes.GESTURES.map(func(row: Array) -> String: return row[0])
	starts.append(LeshyScenes.CUTTERS_LINE)
	for line: String in starts:
		assert_str(scene).contains("\t" + line)


func test_wren_gets_lost_only_inside_the_ring() -> void:
	_world.player.position = Vector3(-84.0, 0.0, 332.0)
	_scenes._process(0.01)
	assert_bool(_scenes.lost).is_false()
	_enter_ring()
	assert_bool(_scenes.lost).is_true()


func test_whoever_walks_out_comes_back_where_they_walked_in() -> void:
	_enter_ring()
	_go(_scenes.center)
	assert_float(_scenes._mist.amount).is_equal(0.0)
	var edge := _scenes.center + Vector2(-_scenes.radius, 0.0)
	_go(edge + Vector2(3.0, 0.0))
	assert_float(_world.environment.fog_depth_end).is_less(6.0)
	_go(edge - Vector2(1.0, 0.0))
	assert_int(_scenes.laps).is_equal(1)
	# And something is heard far off, from where the next clue is.
	assert_object(_scenes._far_sound.stream).is_not_null()
	var at := Vector2(_world.player.position.x, _world.player.position.z)
	assert_float(at.distance_to(_scenes.start)).is_less(0.5)
	for i in 40:
		_scenes._process(0.1)
	assert_float(_world.environment.fog_depth_end).is_equal_approx(240.0, 0.01)
	assert_float(_world.environment.fog_density).is_equal_approx(0.3, 0.001)
	assert_bool(_scenes.lost).is_true()


func test_a_way_out_is_there_within_ninety_seconds_and_all_clues_in_six_minutes() -> void:
	_enter_ring()
	assert_bool(LeshyScenes.knows(LeshyScenes.LINE_BREAD, GameSession.bestiary)).is_false()
	for second in 91:
		_scenes._process(1.0)
	assert_int(GameSession.story.leshy_clues).is_equal(1)
	_go(_scenes.center + Vector2(0.0, 2.5))
	_scenes.clues.watch(1.0, _world.player.position, Vector3.FORWARD)
	assert_bool(LeshyScenes.knows(LeshyScenes.LINE_BREAD, GameSession.bestiary)).is_true()
	_scenes._process(0.01)
	assert_int(_scenes.station.process_mode).is_equal(Node.PROCESS_MODE_INHERIT)
	for second in 300:
		_scenes._process(1.0)
	assert_int(GameSession.story.leshy_clues).is_equal(LeshyClues.CLUES.size())


func test_an_offence_makes_the_next_clue_wait_and_leaves_the_found_ones() -> void:
	_enter_ring()
	GameSession.bestiary.add_note(&"old_offering_stump")
	var before := _scenes.wait
	_scenes.man.struck.emit()
	assert_float(_scenes.wait).is_equal_approx(before + LeshyScenes.OFFENCE, 0.01)
	_scenes.man.struck.emit()
	assert_float(_scenes.wait).is_less_equal(LeshyScenes.LONGEST_WAIT)
	assert_bool(LeshyClues.is_read(0, GameSession.bestiary)).is_true()


func test_a_journey_out_of_the_ring_frees_wren() -> void:
	_enter_ring()
	_world.player.position = Vector3(400.0, 0.0, 0.0)
	_scenes._process(0.01)
	assert_bool(_scenes.lost).is_false()
	assert_float(_scenes._mist.amount).is_equal(0.0)


func test_he_always_points_away_from_the_clue() -> void:
	for spot: Vector2 in [Vector2(10.0, 0.0), Vector2(-4.0, 9.0), Vector2(-6.0, -7.0)]:
		var yaw := LeshyScenes.lying_yaw(spot, Vector2.ZERO)
		var arm := Vector2(sin(yaw + LeshyScenes.POINTS), cos(yaw + LeshyScenes.POINTS))
		assert_float(arm.dot(spot.normalized())).is_equal_approx(1.0, 0.001)


func test_he_shows_himself_and_never_comes_near() -> void:
	_enter_ring()
	_go(_scenes.center + Vector2(0.0, 80.0))
	var man := _scenes.man
	man.leave()
	for attempt in 20:
		if not man.is_tree:
			_scenes._plant()
	assert_bool(man.is_tree).is_true()
	assert_float(man.position.distance_to(_world.player.position)).is_greater(
		LeshyScenes.NEVER_NEARER
	)
	# In a wood with no trunks the only hidden places are those Wren does not look at.
	assert_bool(_scenes._is_hidden(Vector2(man.position.x, man.position.z))).is_true()
	man.wake()
	_go(Vector2(man.position.x, man.position.z))
	assert_bool(not man.here or man.is_leaving()).is_true()


func test_his_trunk_comes_and_goes_only_out_of_sight() -> void:
	_enter_ring()
	_go(_scenes.center + Vector2(0.0, 80.0))
	var man := _scenes.man
	# With no camera Wren looks to -Z.
	var before := _scenes.center + Vector2(0.0, 55.0)
	man.stand(before, _scenes.center)
	_scenes._visit(0.1)
	assert_bool(man.is_tree).is_true()
	assert_bool(_scenes._is_hidden(before)).is_false()
	# Walked past: it is behind them, and too near to be him again.
	_go(before + Vector2(0.0, -12.0))
	var now := Vector2(man.position.x, man.position.z)
	assert_bool(man.is_tree and now.distance_to(before) < 0.1).is_false()


func test_he_never_stands_where_his_roots_would_hang_in_the_air() -> void:
	_enter_ring()
	var at := _scenes.center + Vector2(0.0, 60.0)
	assert_bool(_scenes._has_room(at)).is_true()
	_world.slope = 0.9
	assert_bool(_scenes._has_room(at)).is_false()


func test_he_waits_as_a_trunk_beside_the_stump() -> void:
	_enter_ring()
	_go(_scenes.center + Vector2(0.0, -40.0))
	var man := _scenes.man
	assert_bool(man.is_tree).is_true()
	(
		assert_float(Vector2(man.position.x, man.position.z).distance_to(_scenes._stump_side()))
		. is_less(0.1)
	)


func test_the_coat_gives_the_path_back_but_not_the_woodcutters() -> void:
	_enter_ring()
	_scenes.turn_coat()
	assert_bool(GameSession.story.leshy_path_open).is_true()
	assert_bool(GameSession.story.leshy_offered).is_false()
	assert_object(_scenes._cutters).is_null()
	_go(_scenes.center + Vector2(-_scenes.radius - 5.0, 0.0))
	assert_int(_scenes.laps).is_equal(0)


func test_he_laughs_beside_the_trunk_of_the_coat_and_not_inside_it() -> void:
	_enter_ring()
	var trunk: Vector2 = LeshyClues.CLUES[2]["at"]
	# Before the coat, looking at it (with no camera Wren looks to -Z).
	_go(trunk + Vector2(0.0, 3.4))
	await get_tree().physics_frame
	await get_tree().physics_frame
	_scenes.turn_coat()
	var his := Vector2(_scenes.man.position.x, _scenes.man.position.z)
	assert_float(his.distance_to(trunk)).is_greater(LeshyClues.TRUNK_RADIUS + 1.0)
	assert_float(his.distance_to(trunk + Vector2(0.0, 3.4))).is_equal_approx(
		LeshyScenes.LAUGHS_FROM, 0.05
	)


func test_bread_and_salt_open_the_path_and_the_woodcutters_come_out() -> void:
	_enter_ring()
	GameSession.bestiary.hear_line(LeshyScenes.CREATURE, LeshyScenes.LINE_BREAD)
	_go(_scenes.center + Vector2(2.0, 2.0))
	_scenes.meet()
	var talk := _world.get_node("NpcTalk") as NpcTalk
	var gestures: Array[StringName] = []
	var lines: Array[String] = []
	for frame in 900:
		await get_tree().process_frame
		if not is_instance_valid(talk.balloon):
			break
		if talk.balloon.line_key() == "":
			continue
		if not talk.balloon.line_key() in lines:
			lines.append(talk.balloon.line_key())
		var answers := talk.balloon.answers()
		if not answers.is_empty():
			answers[0].pressed.emit()
		else:
			talk.balloon.advance()
		if not _scenes.man.current_clip() in gestures:
			gestures.append(_scenes.man.current_clip())
	assert_int(lines.size()).override_failure_message(str(lines)).is_equal(4)
	assert_bool(GameSession.story.leshy_offered).is_true()
	assert_bool(GameSession.story.leshy_path_open).is_true()
	assert_bool(_scenes._bread.visible).is_true()
	assert_int(_scenes._cutters.routines.size()).is_equal(3)
	assert_bool(get_tree().paused).is_false()
	# He goes on by himself: looks at the bread, makes room, bows, and is gone.
	var from := _scenes.man.position
	for clip: StringName in [&"Regard", &"StepAside", &"Bow"]:
		_scenes.man._clips.animation_finished.emit(_scenes.man.current_clip())
		await get_tree().process_frame
	assert_float(_scenes.man.position.distance_to(from)).is_equal_approx(Leshy.STEP_ASIDE, 0.01)


func test_the_ring_is_saved() -> void:
	var story := StoryState.new()
	story.leshy_clues = 3
	story.leshy_path_open = true
	story.leshy_offered = true
	var other := StoryState.new()
	other.load_state(JSON.parse_string(JSON.stringify(story.save_state())))
	assert_int(other.leshy_clues).is_equal(3)
	assert_bool(other.leshy_path_open and other.leshy_offered).is_true()


func test_a_loaded_game_finds_the_bread_and_the_woodcutters_at_home() -> void:
	GameSession.story.leshy_clues = 2
	GameSession.story.leshy_path_open = true
	GameSession.story.leshy_offered = true
	Events.game_loaded.emit(0)
	assert_bool(_scenes._bread.visible).is_true()
	assert_int(_scenes.clues.shown).is_equal(2)
	var wife := _world.layout.poi_position("C04b")
	for cutter in _scenes._cutters.routines:
		assert_float(cutter.villager.global_position.distance_to(wife)).is_less(30.0)
		assert_int(cutter.step).is_equal(1)
