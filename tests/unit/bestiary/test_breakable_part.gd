extends GdUnitTestSuite

var _resolve: ResolveComponent
var _part: BreakablePart
var _mesh: Node3D


func before_test() -> void:
	GameSession.bestiary.load_state({})
	_resolve = auto_free(ResolveComponent.new())
	_resolve.max_resolve = 100.0
	_resolve.max_poise = 100.0
	_resolve.skin = CombatTypes.SkinType.SOFT
	_resolve.defense = 0.0
	add_child(_resolve)
	_resolve.reset()
	_mesh = auto_free(Node3D.new())
	_part = auto_free(BreakablePart.new())
	_part.max_hp = 30.0
	_part.resolve = _resolve
	_part.creature_id = &"hodag"
	_part.line_id = &"tracks"
	_part.posture_damage_on_break = 60.0
	_part.hide_on_break = [_mesh]
	add_child(_part)


func _hit(amount: float) -> DamageInfo:
	var info := DamageInfo.new()
	info.amount = amount
	info.hit_type = CombatTypes.HitType.PIERCE
	return info


func test_hits_lower_resolve_too() -> void:
	_part.apply_damage(_hit(10.0))
	assert_float(_part.hp).is_equal(20.0)
	assert_float(_resolve.resolve).is_less(100.0)
	assert_bool(_part.is_broken()).is_false()


func test_breaking_writes_the_line_and_hides_the_part() -> void:
	_part.apply_damage(_hit(20.0))
	_part.apply_damage(_hit(20.0))
	assert_bool(_part.is_broken()).is_true()
	assert_bool(_mesh.visible).is_false()
	assert_bool(GameSession.bestiary.has_line(&"hodag", &"tracks")).is_true()
	assert_float(_resolve.poise).is_less_equal(40.0)


func test_breaks_only_once() -> void:
	var state := {"count": 0}
	_part.broken.connect(func() -> void: state.count += 1)
	for i in 4:
		_part.apply_damage(_hit(20.0))
	assert_int(state.count).is_equal(1)


func test_hit_on_a_standing_part_splashes_gold_with_four_frame_stop() -> void:
	var events: Array = []
	var record := func(_tier: int, _pos: Vector3, kind: StringName, stop: float) -> void:
		events.append([kind, stop])
	Events.feedback_event.connect(record)
	var hurtbox: Hurtbox = auto_free(Hurtbox.new())
	hurtbox.damageable = _part
	add_child(hurtbox)
	hurtbox.receive_hit(_hit(10.0))
	_part.hp = 0.0
	hurtbox.receive_hit(_hit(10.0))
	Events.feedback_event.disconnect(record)
	assert_array(events).has_size(2)
	assert_str(String(events[0][0])).is_equal(String(Feedback.GOLD))
	assert_float(events[0][1]).is_equal_approx(Feedback.WEAK_POINT_HITSTOP, 0.001)
	# A broken part is no longer the right spot.
	assert_str(String(events[1][0])).is_equal(String(Feedback.INK))


func test_marked_part_takes_the_window_bonus_unmarked_does_not() -> void:
	var info := _hit(10.0)
	info.marked_bonus = 1.5
	assert_float(_part.part_damage(info)).is_equal(10.0)
	_part.marked = true
	assert_float(_part.part_damage(info)).is_equal(15.0)


func test_page_strike_bonus_hits_every_part() -> void:
	var info := _hit(10.0)
	info.part_bonus = 3.0
	assert_float(_part.part_damage(info)).is_equal(30.0)
