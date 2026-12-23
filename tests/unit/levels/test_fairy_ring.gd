extends GdUnitTestSuite
## The fairies of Stillmere: when they dance, what scares them, how they fly
## (design/bestiary/schede-dettaglio/stillmere.md, "Fate").

const STEP := 1.0 / 60.0


func test_they_dance_from_dusk_to_dawn() -> void:
	assert_bool(FairyRing.is_dance_hour(12.0)).is_false()
	assert_bool(FairyRing.is_dance_hour(19.0)).is_true()
	assert_bool(FairyRing.is_dance_hour(2.0)).is_true()


func test_a_run_or_a_blow_scares_them_and_a_quiet_walk_does_not() -> void:
	assert_bool(FairyRing.scares(8.0, 4.5, false)).is_false()
	assert_bool(FairyRing.scares(8.0, 6.0, false)).is_true()
	assert_bool(FairyRing.scares(8.0, 0.0, true)).is_true()
	assert_bool(FairyRing.scares(FairyRing.HEARS_RUN + 1.0, 6.0, true)).is_false()
	assert_bool(FairyRing.scares(1.0, 0.0, false)).is_true()


func test_a_fairy_settles_at_its_place_without_a_jerk() -> void:
	var at := Vector3.ZERO
	var speed := Vector3.ZERO
	var goal := Vector3(0.0, 2.0, 1.0)
	for i in roundi(4.0 / STEP):
		var next := Fairy.steer(at, speed, goal, STEP)
		assert_float(next.distance_to(speed)).is_less_equal(Fairy.TOP_PUSH * STEP + 0.0001)
		speed = next
		at += speed * STEP
	assert_float(at.distance_to(goal)).is_less(0.02)


func test_the_clip_does_not_flicker_at_a_threshold() -> void:
	var edge := Fairy.FLIES_AT - 0.05
	assert_str(String(Fairy.clip_for(edge, Fairy.IDLE, false))).is_equal("Idle")
	assert_str(String(Fairy.clip_for(edge, Fairy.WALK, false))).is_equal("Walk")
	assert_str(String(Fairy.clip_for(0.7, Fairy.IDLE, true))).is_equal("Dance")


func test_the_rushes_stay_low_and_close_to_the_circle() -> void:
	var flat := func(_at: Vector3) -> float: return 0.0
	var box := FairyRingMesh.build(FairyRing.RADIUS, flat).get_aabb()
	assert_float(box.end.y).is_between(0.2, 0.45)
	assert_float(box.size.x).is_between(2.0 * FairyRing.RADIUS, 2.0 * FairyRing.RADIUS + 0.7)


func test_no_cattail_stands_in_the_ring() -> void:
	for i in FairyRing.CLUMPS.size():
		assert_float(FairyRing.clump_place(i).length()).is_greater(FairyRing.RADIUS + 0.4)


func test_their_wings_are_heard_when_they_rise_and_not_before() -> void:
	var ring: FairyRing = auto_free(
		FairyRing.create(func(_x: float, _z: float) -> float: return 0.0)
	)
	add_child(ring)
	ring.set_process(false)
	ring.advance(0.1, null, 12.0)
	for wings in ring._wings:
		assert_bool(wings.playing).is_false()
	for i in 2:
		ring.advance(0.1, null, 19.0)
	assert_bool(ring._wings[0].playing).is_true()
	assert_bool(ring._wings[1].playing).is_false()
	ring.advance(FairyRing.RISE_GAP, null, 19.0)
	assert_bool(ring._wings[1].playing).is_true()
