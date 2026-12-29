extends GdUnitTestSuite
## The practice sacks behind the sail loft: they give under a blow, away from it, and come to rest.

const TICK := 1.0 / 60.0

var _sack: HangingSack


func before_test() -> void:
	_sack = auto_free(HangingSack.new())
	_sack.position.y = 2.7
	add_child(_sack)
	_sack.set_physics_process(false)


## The farthest the bag gets from where it hangs, along `way`, in `seconds`; in degrees from the beam.
func _reach(way: Vector2, seconds: float) -> float:
	var most := 0.0
	for i in roundi(seconds / TICK):
		_sack._physics_process(TICK)
		var at := _sack.point_of_bag(_sack.weight_below) - _sack.global_position
		most = maxf(most, rad_to_deg(atan2(Vector2(at.x, at.z).dot(way), -at.y)))
	return most


func _blow(knockback: float, way: Vector3) -> DamageInfo:
	var info := DamageInfo.new()
	info.knockback = knockback
	info.direction = way
	return info


func test_a_blow_sends_it_away_from_the_striker() -> void:
	_sack._hurtbox.receive_hit(_blow(1.0, Vector3.RIGHT))
	assert_float(_reach(Vector2.RIGHT, 0.6)).is_between(5.0, 13.0)
	assert_float(absf(_sack.point_of_bag(0.5).z)).is_less(0.01)


func test_a_heavy_blow_counts_for_more_but_never_reaches_the_beam() -> void:
	_sack._hurtbox.receive_hit(_blow(3.5, Vector3.BACK))
	assert_float(_reach(Vector2.DOWN, 0.6)).is_between(17.0, 28.0)
	for i in 6:
		_sack._hurtbox.receive_hit(_blow(4.0, Vector3.BACK))
		assert_float(_reach(Vector2.DOWN, 0.4)).is_less(60.0)


func test_a_low_blow_bends_the_bag_on_its_neck() -> void:
	_sack.push(Vector2(1.0, 0.0), 1.0)
	_reach(Vector2.RIGHT, 0.1)
	assert_float(_sack.bag_tilt.x).is_greater(_sack.rope_tilt.x + 0.03)


func test_every_swing_is_smaller_and_it_comes_to_rest() -> void:
	_sack.push(Vector2(2.0, 0.7), _sack.weight_below)
	var before := INF
	for i in 6:
		var now := _reach(Vector2(2.0, 0.7).normalized(), 2.6)
		assert_float(now).is_less(before)
		before = now
	_sack.set_physics_process(true)
	_reach(Vector2.RIGHT, 14.0)
	assert_bool(_sack.is_at_rest()).is_true()


func test_a_push_gives_the_point_its_speed() -> void:
	for below: float in [0.2, 0.55, 1.0]:
		_sack.rope_rate = Vector2.ZERO
		_sack.bag_rate = Vector2.ZERO
		_sack.push(Vector2(0.0, 1.0), below)
		var speed := _sack.rope_rate * _sack.rope_length + _sack.bag_rate * below
		assert_vector(speed).is_equal_approx(Vector2(0.0, 1.0), Vector2.ONE * 0.001)


## Wren walks through where it hangs: it goes aside, keeps off her and does not stop her.
func test_it_makes_way_for_who_walks_into_it() -> void:
	var walker: CharacterBody3D = auto_free(CharacterBody3D.new())
	var body := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.8
	body.shape = capsule
	body.position.y = 0.9
	walker.add_child(body)
	walker.position = Vector3(-1.4, 0.0, 0.05)
	add_child(walker)
	_sack._on_walker_near(walker)
	walker.velocity = Vector3(3.0, 0.0, 0.0)
	var nearest := INF
	for i in 56:
		walker.position.x += 3.0 * TICK
		_sack._physics_process(TICK)
		var at := _sack.point_of_bag(0.85)
		nearest = minf(nearest, Vector2(at.x - walker.position.x, at.z - 0.05).length())
	assert_float(nearest).is_greater(0.42)
	assert_float(_sack.bag_tilt.length()).is_less(1.2)
