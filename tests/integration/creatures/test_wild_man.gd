extends GdUnitTestSuite
## The Wild Man: he walks without sliding, keeps his gestures in order, and whoever strikes
## him is frightened away without a scratch (design/mechanics/incontro-uomo-selvatico.md).

const SCENE := "res://src/gameplay/creatures/wild_man/wild_man.tscn"

var _man: WildMan
var _wren: CharacterBody3D
var _health: HealthComponent


func before_test() -> void:
	_wren = auto_free(CharacterBody3D.new())
	_wren.add_to_group(&"player")
	_health = HealthComponent.new()
	_wren.add_child(_health)
	var hurtbox := Hurtbox.new()
	hurtbox.damageable = _health
	hurtbox.receiver = _wren
	_wren.add_child(hurtbox)
	add_child(_wren)
	_wren.position = Vector3(0.0, 0.0, 3.0)
	_man = auto_free((load(SCENE) as PackedScene).instantiate())
	_man.ground = func(_x: float, _z: float) -> float: return 0.0
	add_child(_man)
	_man.stand_at(Vector2.ZERO, Vector2(0.0, 5.0))
	await PhysicsTicks.run(self, 2)


func _ticks(seconds: float) -> void:
	await PhysicsTicks.run(self, roundi(seconds * Engine.physics_ticks_per_second))


func _blow() -> void:
	var info := DamageInfo.new()
	info.amount = 30.0
	info.attacker = _wren
	(_man.get_node("Hurtbox") as Hurtbox).receive_hit(info)


func test_every_clip_he_uses_is_in_the_model() -> void:
	var clips := _man.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	var used: Array[StringName] = [&"Sniff", &"Teach", &"ClubUp", &"ClubDown", &"StandUp"]
	used.append_array(WildMan.LOOPS)
	for cue: Array in WildMan.CUES:
		used.append(cue[0])
		assert_float(cue[1]).is_less(clips.get_animation(cue[0]).length)
	for clip in used:
		assert_bool(clips.has_animation(clip)).override_failure_message(clip).is_true()


func test_he_shoulders_the_club_walks_and_plants_it_again() -> void:
	_wren.position = Vector3(30.0, 0.0, 0.0)
	monitor_signals(_man, false)
	_man.walk([Vector2(4.0, 3.0)] as Array[Vector2])
	assert_str(String(_man.current_clip())).is_equal("ClubUp")
	var step := WildMan.WALK_SPEED / Engine.physics_ticks_per_second
	var last := _man.position
	var from := Engine.get_physics_frames()
	while _man.is_walking() and Engine.get_physics_frames() - from < 900:
		await get_tree().physics_frame
		assert_float(_man.position.distance_to(last)).is_less_equal(step * 2.0 + 0.001)
		last = _man.position
	await _ticks(2.0)
	await assert_signal(_man).is_emitted("arrived")
	assert_vector(_man.position).is_equal_approx(Vector3(4.0, 0.0, 3.0), Vector3.ONE * 0.4)
	assert_str(String(_man.current_clip())).is_equal("Idle")


func test_the_gestures_asked_on_the_way_come_in_order() -> void:
	_wren.position = Vector3(30.0, 0.0, 0.0)
	_man.walk([Vector2(0.0, 1.2)] as Array[Vector2])
	_man.gesture(&"Study")
	_man.gesture(&"Sniff")
	_man.gesture(&"Talk")
	var seen: Array[String] = []
	var from := Engine.get_physics_frames()
	while Engine.get_physics_frames() - from < 900:
		await get_tree().physics_frame
		var clip := String(_man.current_clip())
		if seen.is_empty() or seen[-1] != clip:
			seen.append(clip)
	assert_array(seen).is_equal(["ClubUp", "Walk", "ClubDown", "Sniff", "Talk"])


func test_he_goes_round_wren_and_waits_only_if_they_bar_the_way() -> void:
	_wren.position = Vector3(0.0, 0.0, 1.2)
	_man.walk([Vector2(0.0, 6.0)] as Array[Vector2])
	await _ticks(3.5)
	assert_float(_man.position.length()).is_less(0.2)
	assert_str(String(_man.current_clip())).is_equal("CarryIdle")
	_man.walk([Vector2(-5.0, 0.0)] as Array[Vector2])
	await _ticks(2.5)
	assert_float(_man.position.x).is_less(-0.8)


func test_struck_he_frightens_and_pushes_but_takes_no_health() -> void:
	monitor_signals(_man, false)
	var pushes: Array[DamageInfo] = []
	_health.damaged.connect(func(info: DamageInfo) -> void: pushes.append(info))
	var falls: Array[Vector3] = []
	_man.pounded.connect(func(at: Vector3) -> void: falls.append(at))
	var full := _health.current
	_blow()
	_blow()
	await assert_signal(_man).is_emitted("wronged")
	assert_bool(_man.is_frightening()).is_true()
	await _ticks(WildMan.SHOUT_AT + 0.3)
	assert_int(falls.size()).is_equal(1)
	assert_int(pushes.size()).is_equal(1)
	assert_float(pushes[0].knockback).is_equal(WildMan.SHOUT_PUSH)
	assert_float(pushes[0].direction.z).is_greater(0.99)
	assert_float(_health.current).is_equal(full)
	await _ticks(4.5)
	assert_str(String(_man.current_clip())).is_equal("Idle")


func test_the_shout_does_not_reach_far() -> void:
	_wren.position = Vector3(0.0, 0.0, WildMan.SHOUT_REACH + 1.0)
	var pushes: Array[DamageInfo] = []
	_health.damaged.connect(func(info: DamageInfo) -> void: pushes.append(info))
	_man.frighten()
	await _ticks(WildMan.SHOUT_AT + 0.3)
	assert_int(pushes.size()).is_equal(0)


func test_one_swing_is_a_warning_the_second_is_an_offence() -> void:
	var wrongs := [0]
	_man.wronged.connect(func() -> void: wrongs[0] += 1)
	_man._on_swing(null)
	assert_str(String(_man.current_clip())).is_equal("Hit")
	assert_int(wrongs[0]).is_equal(0)
	_man._on_swing(null)
	assert_int(wrongs[0]).is_equal(1)


func test_seated_he_gets_up_before_he_does_anything() -> void:
	_man.stand_at(Vector2.ZERO, Vector2(0.0, 5.0), WildMan.Rest.SEATED)
	assert_str(String(_man.current_clip())).is_equal("SitIdle")
	_man.gesture(&"Study")
	assert_str(String(_man.current_clip())).is_equal("StandUp")
	await _ticks(3.4)
	assert_str(String(_man.current_clip())).is_equal("Study")
	_man.settle()
	assert_str(String(_man.current_clip())).is_equal("Idle")
