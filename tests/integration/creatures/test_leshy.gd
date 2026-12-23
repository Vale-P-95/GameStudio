extends GdUnitTestSuite
## The leshy: he comes out of the grass and goes back into it, throws no shadow, walks without
## sliding, and a blow finds nobody (design/mechanics/incontro-leshy.md).

const SCENE := "res://src/gameplay/creatures/leshy/leshy.tscn"

var _man: Leshy
var _wren: CharacterBody3D


func before_test() -> void:
	_wren = auto_free(CharacterBody3D.new())
	_wren.add_to_group(&"player")
	add_child(_wren)
	_wren.position = Vector3(0.0, 0.0, 25.0)
	_man = auto_free((load(SCENE) as PackedScene).instantiate())
	_man.ground = func(_x: float, _z: float) -> float: return 0.0
	add_child(_man)
	await get_tree().process_frame


func _wait(seconds: float) -> void:
	await PhysicsTicks.run(self, roundi(seconds * Engine.physics_ticks_per_second))


func _size() -> float:
	return (_man.get_node("Model") as Node3D).scale.x


func test_every_clip_he_uses_is_in_the_model() -> void:
	var clips := _man.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	var used: Array[StringName] = [
		&"Palm", &"Mislead", &"Regard", &"StepAside", &"Laugh", &"Part", &"Vanish", &"Bow"
	]
	used.append_array(Leshy.LOOPS)
	for clip in used:
		assert_bool(clips.has_animation(clip)).override_failure_message(clip).is_true()
	for cue: Array in Leshy.CUES:
		assert_float(cue[1]).is_less(clips.get_animation(cue[0]).length)


func test_he_throws_no_shadow() -> void:
	for node in _man.find_children("*", "GeometryInstance3D", true, false):
		assert_int((node as GeometryInstance3D).cast_shadow).is_equal(
			GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		)


func test_he_grows_out_of_the_grass_and_sinks_back() -> void:
	assert_bool(_man.visible).is_false()
	_man.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	assert_bool(_man.visible).is_true()
	assert_float(_size()).is_less(0.1)
	await _wait(Leshy.GROW_TIME + 0.3)
	assert_float(_size()).is_equal_approx(1.0, 0.001)
	assert_str(String(_man.current_clip())).is_equal("Watch")
	monitor_signals(_man, false)
	_man.vanish()
	await _wait(2.4)
	await assert_signal(_man).is_emitted("vanished")
	assert_bool(_man.visible).is_false()


func test_he_walks_at_the_pace_of_his_feet() -> void:
	_man.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	await _wait(Leshy.GROW_TIME + 0.3)
	_man.walk([Vector2(2.0, 2.0)] as Array[Vector2])
	var last := _man.position
	var from := Engine.get_process_frames()
	while _man.is_walking() and Engine.get_process_frames() - from < 900:
		await get_tree().process_frame
		var step := Leshy.WALK_SPEED * get_process_delta_time()
		assert_float(_man.position.distance_to(last)).is_less_equal(step * 1.5 + 0.002)
		last = _man.position
	assert_vector(_man.position).is_equal_approx(Vector3(2.0, 0.0, 2.0), Vector3.ONE * 0.4)


func test_the_gestures_come_one_after_the_other() -> void:
	_man.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	_man.gesture(&"Laugh")
	_man.gesture(&"Vanish")
	var seen: Array[String] = []
	for frame in 700:
		await get_tree().process_frame
		var clip := String(_man.current_clip())
		if clip != "" and (seen.is_empty() or seen.back() != clip):
			seen.append(clip)
		if not _man.here:
			break
	assert_array(seen).is_equal(["Vanish", "Laugh", "Vanish"])


func test_a_blow_finds_nobody() -> void:
	_man.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	await _wait(Leshy.GROW_TIME + 0.3)
	monitor_signals(_man, false)
	var info := DamageInfo.new()
	info.amount = 30.0
	info.attacker = _wren
	(_man.get_node("Hurtbox") as Hurtbox).receive_hit(info)
	await assert_signal(_man).is_emitted("struck")
	assert_str(String(_man.current_clip())).is_equal("Part")
	await _wait(2.0)
	assert_bool(_man.here).is_false()
