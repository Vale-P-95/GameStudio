extends GdUnitTestSuite
## The squonk in its glen (D-038): when it comes out, how it reacts and how it dissolves,
## stepped by hand with a walker in place of the player.

const TICK := 1.0 / 60.0
const CLIPS: Array[StringName] = [&"Idle", &"Weep", &"Walk", &"Run", &"Notice", &"Tremble", &"Melt"]

var _squonk: Squonk
var _walker: Node3D
var _hour := 19.0


func before_test() -> void:
	_hour = 19.0
	_walker = auto_free(Node3D.new())
	add_child(_walker)
	_walker.global_position = Vector3(60.0, 0.0, 0.0)
	_squonk = Squonk.new()
	_squonk.hour_of_day = func() -> float: return _hour
	_squonk.watcher = _walker
	add_child(auto_free(_squonk))
	_squonk.set_physics_process(false)


func _step(seconds: float, walk := Vector3.ZERO) -> void:
	for tick in roundi(seconds / TICK):
		_walker.global_position += walk * TICK
		_squonk._physics_process(TICK)


## Puts the walker at a distance from the squonk, on its side of the glen.
func _stand_at(distance: float) -> void:
	_walker.global_position = _squonk.body.global_position + Vector3(distance, 0.0, 0.0)
	_squonk._last_place = _walker.global_position
	_squonk._speed = 0.0


func test_the_model_has_all_its_clips_and_a_skeleton_for_the_face() -> void:
	for clip in CLIPS:
		assert_bool(_squonk.body.clips().has_animation(clip)).is_true()
	var skeleton: Skeleton3D = _squonk.body.find_children("*", "Skeleton3D", true, false)[0]
	for bone: String in ["eye.L", "lid_up.R", "brow.L", "ear_02.R", "chin"]:
		# The import may turn the dot of the side into an underscore.
		var known := maxi(skeleton.find_bone(bone), skeleton.find_bone(bone.replace(".", "_")))
		assert_int(known).is_greater_equal(0)


func test_it_stays_away_by_day_and_weeps_at_dusk() -> void:
	_hour = 12.0
	_step(0.1)
	assert_int(_squonk.state).is_equal(Squonk.State.AWAY)
	assert_bool(_squonk.body.visible).is_false()
	_hour = 19.0
	_step(0.1)
	assert_int(_squonk.state).is_equal(Squonk.State.WEEPING)
	assert_bool(_squonk.body.visible).is_true()
	assert_str(_squonk.body.current_clip()).is_equal("Weep")


func test_it_does_not_come_out_in_front_of_you() -> void:
	_walker.global_position = Vector3.ZERO
	_step(0.5)
	assert_int(_squonk.state).is_equal(Squonk.State.AWAY)


func test_from_afar_or_keeping_still_it_goes_on_weeping() -> void:
	_step(0.1)
	_stand_at(8.0)
	_step(5.0)
	assert_int(_squonk.state).is_equal(Squonk.State.WEEPING)
	assert_float(_squonk.fright).is_equal(0.0)


func test_walking_near_makes_it_cower_then_flee_then_dissolve() -> void:
	_step(0.1)
	_stand_at(11.5)
	var seen: Array[int] = []
	for step in 60:
		if _squonk.state == Squonk.State.MELTING:
			break
		# Follows it at the same distance when it flees.
		if _squonk.state == Squonk.State.FLEEING:
			_stand_at(9.0)
		_step(0.2, Vector3(0.0, 0.0, 2.5 if step % 2 == 0 else -2.5))
		if not seen.has(_squonk.state):
			seen.append(_squonk.state)
	assert_array(seen).contains([Squonk.State.COWERING, Squonk.State.FLEEING])
	assert_int(_squonk.state).is_equal(Squonk.State.MELTING)
	assert_int(_squonk.flights).is_equal(1)
	assert_int(_squonk.trail.count()).is_greater(3)


func test_too_near_it_dissolves_and_returns_the_next_dusk_elsewhere() -> void:
	_step(0.1)
	var first := _squonk.body.global_position
	monitor_signals(_squonk, false)
	_stand_at(5.0)
	_step(0.05)
	assert_int(_squonk.state).is_equal(Squonk.State.MELTING)
	await assert_signal(_squonk).is_emitted("melted")
	_squonk._on_dissolved()
	_walker.global_position = Vector3(60.0, 0.0, 0.0)
	_step(1.0)
	assert_int(_squonk.state).is_equal(Squonk.State.AWAY)
	_hour = 9.0
	_step(0.1)
	_hour = 18.5
	_step(0.1)
	assert_int(_squonk.state).is_equal(Squonk.State.WEEPING)
	assert_float(first.distance_to(_squonk.body.global_position)).is_greater(3.0)


func test_the_body_goes_to_water_and_leaves_a_pool_on_the_ground() -> void:
	_step(0.1)
	_squonk.height_at = func(x: float, _z: float) -> float: return x * 0.1
	_squonk.melt()
	var pool := _squonk.body.get_node(^"Pool") as MeshInstance3D
	assert_object(pool).is_not_null()
	var box := pool.get_aabb()
	assert_float(box.size.y).is_equal_approx(box.size.x * 0.1, 0.02)
	_squonk.body.set_melt(1.0)
	assert_bool(_squonk.body.get_node(^"Model").visible).is_false()
	_squonk.body.set_melt(0.0)
	assert_bool(_squonk.body.get_node(^"Model").visible).is_true()


func test_the_last_ray_falls_where_it_weeps() -> void:
	assert_bool(_squonk.ray.is_lit()).is_false()
	_step(0.1)
	assert_vector(_squonk.ray.global_position).is_equal(_squonk.body.global_position)
	await await_millis(200)
	assert_bool(_squonk.ray.is_lit()).is_true()


func test_its_voice_sobs_with_the_clip_and_the_rain_covers_it() -> void:
	var voice := _squonk.body.voice
	voice.follow(&"Weep", 0.0)
	assert_bool(voice.sob.playing).is_false()
	voice.follow(&"Weep", 0.1)
	assert_bool(voice.sob.playing).is_true()
	voice.sob.stop()
	voice.follow(&"Weep", 3.0)
	assert_bool(voice.sob.playing).is_false()
	voice.follow(&"Weep", 0.1)
	assert_bool(voice.sob.playing).is_true()
	voice.dissolve(1.0)
	assert_bool(voice.rain.playing).is_true()


func test_when_dusk_is_over_it_thins_out_and_does_not_vanish_at_once() -> void:
	_hour = 19.0
	_step(0.1)
	_squonk.body._change.custom_step(Squonk.GATHER_TIME)
	_hour = 12.0
	_step(0.1)
	assert_int(_squonk.state).is_equal(Squonk.State.AWAY)
	assert_bool(_squonk.body.visible).is_true()
	assert_float(_squonk.body.melt).is_less(0.2)
	_squonk.body._change.custom_step(Squonk.GATHER_TIME * 0.5)
	assert_float(_squonk.body.melt).is_between(0.3, 0.7)
	_squonk.body._change.custom_step(Squonk.GATHER_TIME)
	assert_bool(_squonk.body.visible).is_false()
