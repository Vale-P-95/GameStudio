extends GdUnitTestSuite
## What floats in the real harbour, through a whole tide: nothing under the sand, nothing flung,
## nothing left hanging, nothing in the way of boat, raft, steps and slip.

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
const TICK := 1.0 / 60.0
const HURRY := 8
## Seconds the sea takes here from full to low: 12 minutes in the game. Faster is harder.
const EBB := 20.0
const FULL := 0.67
const LOW := -1.47
## Farther under the ground than this (m), or faster than this (m/s), something is wrong.
const SUNK := 0.12
const FLUNG := 4.5

var _zone: NarrowsZone
var _sea: HarbourSea
var _afloat: HarbourAfloat
var _eye: Camera3D
var _worst_speed := 0.0


func before() -> void:
	_zone = load(ZONE).instantiate()
	_zone.with_tide = true
	_zone.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(_zone)
	_eye = Camera3D.new()
	_zone.add_child(_eye)
	_sea = _zone.get_node("Sea")
	_afloat = _zone.get_node("CoseInMare")
	for frame in 5:
		await get_tree().physics_frame


func after() -> void:
	Engine.physics_ticks_per_second = 60
	Engine.time_scale = 1.0
	_zone.free()


func test_1_nothing_is_there_while_the_water_is_still() -> void:
	await get_tree().physics_frame
	assert_int(_afloat.get_child_count()).is_equal(0)


## Seen from the jetty they are worked out in full, from the slip they ride the waves.
# gdlint: disable=unused-argument
@warning_ignore("unused_parameter")
func test_2_a_whole_tide_leaves_everything_in_order(
	eye: Vector3, test_parameters := [[Vector3(-5.0, 2.0, 3.0)], [Vector3(45.0, 2.0, 8.0)]]
) -> void:
	Engine.physics_ticks_per_second = 60 * HURRY
	Engine.time_scale = HURRY
	_sea.level = FULL
	_sea.alive = false
	await _run(0.1)
	_sea.alive = true
	await _run(0.1)
	_afloat.drift.wren = null
	_eye.position = eye
	_eye.make_current()
	_worst_speed = 0.0
	await _run(6.0)
	for way: Vector2 in [Vector2(FULL, LOW), Vector2(LOW, FULL)]:
		for tick in int(EBB / TICK):
			_sea.level = lerpf(way.x, way.y, tick * TICK / EBB)
			await get_tree().physics_frame
			for thing in _afloat.drift.things:
				if thing.way == DriftingBody.Way.FREE:
					_worst_speed = maxf(_worst_speed, thing.linear_velocity.length())
			if tick % 200 == 0:
				_check("%.2f" % _sea.level)
		_sea.level = way.y
		await _run(10.0)
		_check("%.2f" % _sea.level)
	if OS.has_environment("DETTA"):
		print("worst speed ", _worst_speed, " eye ", eye)
	assert_float(_worst_speed).is_less(FLUNG)


# gdlint: enable=unused-argument
func test_3_when_the_hour_leaps_all_go_back_to_their_places() -> void:
	_sea.level = LOW
	await _run(6.0)
	_check("leap")
	for spec: Dictionary in _afloat.plan["cose"]:
		var at := _afloat.things[spec["nome"]].global_position
		var place := Vector2(spec["posto"][0], spec["posto"][1])
		assert_float(Vector2(at.x, at.z).distance_to(place)).is_less(2.5)
	_sea.alive = false
	await _run(0.2)
	assert_int(_afloat.get_child_count()).is_equal(0)


func _run(seconds: float) -> void:
	for tick in int(seconds / TICK):
		await get_tree().physics_frame


func _check(when: String) -> void:
	for title in _afloat.things:
		var thing := _afloat.things[title]
		var at := thing.global_position
		var said := "%s, sea at %s, at %v" % [title, when, at]
		var ground := _afloat.ground_at(Vector2(at.x, at.z))
		var low := at.y - thing._tall() * 0.5
		if OS.has_environment("DETTA"):
			print(
				said,
				" ground %.2f low %.2f way %d sleeps %s" % [ground, low, thing.way, thing.sleeping]
			)
		assert_float(low).override_failure_message(said + " is in the ground").is_greater(
			minf(ground, _sea.bed_at(Vector2(at.x, at.z))) - SUNK
		)
		for place in _afloat.drift.clear:
			(
				assert_bool(place.grow(-0.6).has_point(Vector2(at.x, at.z)))
				. override_failure_message(said + " is in the way")
				. is_false()
			)
		if thing.sleeping and _sea.level < low:
			# Dry and still: something holds it up.
			var held := (
				PhysicsServer3D.body_get_direct_state(thing.get_rid()).get_contact_count() > 0
			)
			var near := low - ground < 0.25
			assert_bool(held or near).override_failure_message(said + " hangs in the air").is_true()
	for net in _afloat.nets:
		for along in SeaNet.ALONG:
			for down in SeaNet.DOWN:
				var knot := net.knot(along, down)
				assert_bool(knot.is_finite() and knot.y > -7.0 and knot.y < 1.6).is_true()
