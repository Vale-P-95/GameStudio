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


func _bark() -> float:
	return (_man._bark as ShaderMaterial).get_shader_parameter(&"grown")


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


func test_he_comes_out_of_a_trunk_and_turns_back_into_it() -> void:
	assert_bool(_man.visible).is_false()
	_man.stand(Vector2.ZERO, Vector2(0.0, 5.0))
	assert_bool(_man.visible and _man.is_tree).is_true()
	assert_bool(_man.here).is_false()
	assert_float(_bark()).is_equal(1.0)
	_man.wake()
	await _wait(Leshy.WAKE_TIME + 0.3)
	assert_float(_bark()).is_equal(0.0)
	assert_bool(_man._trunk.visible).is_false()
	assert_str(String(_man.current_clip())).is_equal("Watch")
	monitor_signals(_man, false)
	_man.vanish()
	await _wait(3.8)
	await assert_signal(_man).is_emitted("vanished")
	# The trunk stays where he stood, until somebody takes it away out of sight.
	assert_bool(_man.visible and _man.is_tree).is_true()
	assert_float(_bark()).is_equal(1.0)
	_man.leave()
	assert_bool(_man.visible or _man.is_tree).is_false()


## Valerio, 23 December 2026: he must never shrink again.
func test_he_never_changes_size() -> void:
	_man.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	_man.gesture(&"Vanish")
	var model := _man.get_node("Model") as Node3D
	var deadline := Time.get_ticks_msec() + 20000
	while Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
		assert_vector(model.scale).is_equal(Vector3.ONE)
		assert_vector(_man._trunk.scale).is_equal(Vector3.ONE)
		if _man.is_tree:
			break
	assert_bool(_man.is_tree).is_true()


## The bark reaches every part of him only after that part has stopped.
func test_the_bark_climbs_on_a_still_body() -> void:
	for clip: StringName in Leshy.BARK_CLIMBS:
		var climbs: Vector2 = Leshy.BARK_CLIMBS[clip]
		var length := _man._clips.get_animation(clip).length
		assert_float(climbs.x).is_less(climbs.y)
		assert_float(climbs.y).is_less(length)


func test_he_walks_at_the_pace_of_his_feet() -> void:
	_man.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	await _wait(Leshy.WAKE_TIME + 0.3)
	_man.walk([Vector2(2.0, 2.0)] as Array[Vector2])
	var last := _man.position
	var from := Engine.get_process_frames()
	var before := get_process_delta_time()
	while _man.is_walking() and Engine.get_process_frames() - from < 900:
		await get_tree().process_frame
		# The signal comes before the frame moves him: his last step took the time of the one before.
		var now := get_process_delta_time()
		var step := Leshy.WALK_SPEED * maxf(before, now)
		before = now
		assert_float(_man.position.distance_to(last)).is_less_equal(step * 1.5 + 0.002)
		last = _man.position
	assert_vector(_man.position).is_equal_approx(Vector3(2.0, 0.0, 2.0), Vector3.ONE * 0.4)


func test_the_gestures_come_one_after_the_other() -> void:
	_man.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	_man.gesture(&"Laugh")
	_man.gesture(&"Vanish")
	var seen: Array[String] = []
	var deadline := Time.get_ticks_msec() + 20000
	while Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
		var clip := String(_man.current_clip())
		if clip != "" and (seen.is_empty() or seen.back() != clip):
			seen.append(clip)
		if not _man.here:
			break
	assert_array(seen).is_equal(["Vanish", "Laugh", "Vanish"])


func test_a_blow_finds_nobody() -> void:
	_man.appear(Vector2.ZERO, Vector2(0.0, 5.0))
	await _wait(Leshy.WAKE_TIME + 0.3)
	monitor_signals(_man, false)
	var info := DamageInfo.new()
	info.amount = 30.0
	info.attacker = _wren
	(_man.get_node("Hurtbox") as Hurtbox).receive_hit(info)
	await assert_signal(_man).is_emitted("struck")
	assert_str(String(_man.current_clip())).is_equal("Part")
	await _wait(2.0)
	assert_bool(_man.here).is_false()
	assert_bool(_man.is_tree).is_true()
