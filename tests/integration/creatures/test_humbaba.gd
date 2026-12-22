extends GdUnitTestSuite
## Ḫumbaba, the way of force: seven fires
## (design/mechanics/incontri-cedar-deep.md section 6).

const ARENA := "res://src/levels/test_range/humbaba_arena.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _hum: Humbaba


func before_test() -> void:
	_runner = scene_runner(ARENA)
	_player = _runner.find_child("Player")
	_hum = _runner.find_child("Humbaba")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_hum.bt_player.set_active(false)
	_hum.breather_time = 0.5
	await PhysicsTicks.run(self, 5)


func _ticks(seconds: float) -> int:
	return ceili(seconds * 60.0) + 3


func _hit(hurtbox_name: String, amount: float, heavy := false) -> bool:
	var info := DamageInfo.new()
	info.attacker = _player
	info.amount = amount
	info.heavy = heavy
	return (_hum.get_node("Visual/%s" % hurtbox_name) as Hurtbox).receive_hit(info)


## Lowers Resolve into fire `fire` and waits out the breather.
func _enter_fire(fire: int) -> void:
	var top := 1.0 if fire <= 1 else _hum.data.phase_thresholds[fire - 2]
	_hum.resolve.apply_tale_action(_hum.resolve.resolve - top * _hum.data.max_resolve + 1.0)
	await PhysicsTicks.run(self, _ticks(_hum.breather_time))
	_hum.bt_player.set_active(false)


func test_a_spent_fire_is_a_breather_without_attacks_or_resolve_loss() -> void:
	_hum.resolve.apply_tale_action(_hum.data.max_resolve * 0.15)
	await PhysicsTicks.run(self, 2)
	assert_int(_hum.phase).is_equal(2)
	assert_bool(_hum.breathing).is_true()
	assert_bool(_hum.resolve.can_be_hit()).is_false()
	assert_object(_hum.pick_attack(3.0)).is_null()
	assert_bool(_hum.start_attack(_hum.data.get_attack(Humbaba.FIST_SWEEP))).is_false()
	await PhysicsTicks.run(self, _ticks(_hum.breather_time))
	assert_bool(_hum.breathing).is_false()
	assert_bool(_hum.resolve.can_be_hit()).is_true()


func test_the_fire_changes_only_at_the_end_of_the_move() -> void:
	var sweep := _hum.data.get_attack(Humbaba.FIST_SWEEP)
	_hum.start_attack(sweep)
	_hum.resolve.apply_tale_action(_hum.data.max_resolve * 0.15)
	await PhysicsTicks.run(self, 10)
	assert_int(_hum.phase).is_equal(1)
	await PhysicsTicks.run(self, _ticks(sweep.total_time()))
	assert_int(_hum.phase).is_equal(2)
	assert_bool(_hum.breathing).is_true()


func test_each_fire_uses_only_its_own_moves() -> void:
	for distance in [2.0, 5.0, 12.0, 25.0]:
		var pick := _hum.pick_attack(distance)
		assert_bool(StringName(pick.id) in [Humbaba.FIST_SWEEP, Humbaba.BACKHAND]).is_true()
	await _enter_fire(3)
	assert_int(_hum.phase).is_equal(3)
	assert_str(String(_hum.pick_attack(12.0).id)).is_equal(String(Humbaba.FLOOD_VOICE))
	await _enter_fire(6)
	assert_str(String(_hum.pick_attack(25.0).id)).is_equal(String(Humbaba.ROOT_GRASP))


func test_the_last_fire_never_asks_two_red_moves_in_a_row() -> void:
	await _enter_fire(7)
	assert_int(_hum.phase).is_equal(7)
	_hum.start_attack(_hum.data.get_attack(Humbaba.STOMP))
	_hum.cancel_attack()
	for distance in [2.0, 3.5, 5.0]:
		var pick := _hum.pick_attack(distance)
		assert_bool(pick.parryable).is_true()
	_hum.start_attack(_hum.data.get_attack(Humbaba.FIST_SWEEP))
	_hum.cancel_attack()
	_hum.cooldowns.clear()
	assert_bool(_hum.pick_attack(3.5).parryable).is_false()


func test_after_the_stomp_a_heavy_blow_to_the_neck_is_a_tale_action() -> void:
	assert_bool(_hit("NeckHurtbox", 10.0, true)).is_false()
	var stomp := _hum.data.get_attack(Humbaba.STOMP)
	_hum.start_attack(stomp)
	await PhysicsTicks.run(self, _ticks(stomp.total_time()))
	assert_bool(_hum.kneeling).is_true()
	assert_bool(_hum.neck_open()).is_true()
	var before := _hum.resolve.resolve
	assert_bool(_hit("NeckHurtbox", 10.0, true)).is_true()
	var drop := _hum.data.max_resolve * _hum.neck_share
	assert_float(before - _hum.resolve.resolve).is_greater_equal(drop)
	assert_bool(_hum.resolve.is_stunned()).is_true()
	await PhysicsTicks.run(self, _ticks(_hum.kneel_time))
	assert_bool(_hum.kneeling).is_false()


func test_the_splendour_breaks_only_while_he_recovers() -> void:
	var box := _hum.get_node("Visual/SplendourHurtbox") as Area3D
	await PhysicsTicks.run(self, 2)
	assert_bool(box.monitorable).is_false()
	var backhand := _hum.data.get_attack(Humbaba.BACKHAND)
	_hum.start_attack(backhand)
	await PhysicsTicks.run(self, _ticks(backhand.windup + backhand.active))
	assert_bool(box.monitorable).is_true()
	var before := _hum.resolve.resolve
	_hit("SplendourHurtbox", 100.0)
	assert_bool(_hum.splendour.is_broken()).is_true()
	var share := _hum.data.max_resolve * _hum.splendour_share
	assert_float(before - _hum.resolve.resolve).is_greater_equal(share)
	assert_bool(GameSession.bestiary.has_line(&"humbaba", &"seven_splendours")).is_true()


func test_a_cedar_trunk_shelters_wren_from_the_flood_voice() -> void:
	var cedar := _runner.find_child("Cedar5") as Node3D
	var state := {"hits": 0}
	_hum.global_position = cedar.global_position + Vector3(0.0, 0.1, -8.0)
	_player.global_position = cedar.global_position + Vector3(0.0, 0.1, 4.0)
	await PhysicsTicks.run(self, 3)
	var voice := _hum.data.get_attack(Humbaba.FLOOD_VOICE)
	var forward := Vector3.BACK
	var cone := HumbabaHazard.create(
		HumbabaHazard.Shape.CONE, voice, _hum, _hum.global_position, forward
	)
	cone.size = _hum.voice_reach
	cone.warn_time = 0.05
	cone.live_time = 0.3
	cone.struck.connect(func(_i: DamageInfo) -> void: state.hits += 1)
	_runner.scene().add_child(cone)
	await PhysicsTicks.run(self, 15)
	assert_int(state.hits).is_equal(0)
	_player.global_position = cedar.global_position + Vector3(5.0, 0.1, 2.0)
	var open := HumbabaHazard.create(
		HumbabaHazard.Shape.CONE, voice, _hum, _hum.global_position, forward
	)
	open.size = _hum.voice_reach
	open.warn_time = 0.05
	open.live_time = 0.3
	open.struck.connect(func(_i: DamageInfo) -> void: state.hits += 1)
	_runner.scene().add_child(open)
	await PhysicsTicks.run(self, 15)
	assert_int(state.hits).is_equal(1)


func test_the_root_grasp_lands_under_a_wren_who_stands_still() -> void:
	_hum.bt_player.blackboard.set_var(&"target", _player)
	var state := {"hits": 0}
	var grasp := _hum.data.get_attack(Humbaba.ROOT_GRASP)
	_hum.start_attack(grasp)
	await PhysicsTicks.run(self, 1)
	var found := _runner.scene().find_children("*", "HumbabaHazard", true, false)
	assert_int(found.size()).is_equal(1)
	var hazard := found[0] as HumbabaHazard
	assert_float(hazard.global_position.distance_to(_player.global_position)).is_less(1.0)
	hazard.struck.connect(func(_i: DamageInfo) -> void: state.hits += 1)
	await PhysicsTicks.run(self, _ticks(grasp.windup + grasp.active))
	assert_int(state.hits).is_equal(1)


func test_if_wren_fades_the_current_fire_is_lit_full_again() -> void:
	await _enter_fire(2)
	_hum.resolve.apply_tale_action(_hum.data.max_resolve * 0.05)
	_hum.bt_player.blackboard.set_var(&"target", _player)
	Events.actor_died.emit(_player)
	await PhysicsTicks.run(self, 2)
	var top := _hum.data.phase_thresholds[0] * _hum.data.max_resolve
	assert_float(_hum.resolve.resolve).is_equal_approx(top, 0.01)
	assert_int(_hum.phase).is_equal(2)


func test_he_never_follows_past_the_ring_and_recovers_if_wren_waits_outside() -> void:
	_hum.ring_wait = 0.3
	_hum.resolve.apply_tale_action(_hum.data.max_resolve * 0.1)
	var lost := _hum.data.max_resolve - _hum.resolve.resolve
	_player.global_position = _hum.home + Vector3(0.0, 0.1, _hum.ring_radius + 5.0)
	await PhysicsTicks.run(self, 2)
	assert_bool(_hum.can_see(_player)).is_false()
	await PhysicsTicks.run(self, _ticks(_hum.ring_wait))
	var expected := _hum.data.max_resolve - lost * (1.0 - _hum.ring_refund)
	assert_float(_hum.resolve.resolve).is_equal_approx(expected, 0.01)


func test_humbaba_wears_the_rigged_model_with_his_clips() -> void:
	var model := _hum.get_node_or_null("Visual/Model")
	assert_object(model).is_not_null()
	var players := model.find_children("*", "AnimationPlayer", true, false)
	assert_bool(players.is_empty()).is_false()
	var anim := players[0] as AnimationPlayer
	for clip in ["Idle", "Walk", "Run", "Attack", "Hit", "Yield"]:
		# The clips live in the model itself, not in a separate library.
		assert_bool(anim.has_animation(clip)).is_true()


## Swings Wren's own hit box at Ḫumbaba from just outside his body, coming
## from the direction of `toward` (his front when zero).
func _swing_from(toward := Vector3.ZERO) -> void:
	var radius: float = (_hum.get_node("CollisionShape3D").shape as CapsuleShape3D).radius
	var side := _hum.facing() if toward == Vector3.ZERO else toward
	side.y = 0.0
	var front := _hum.global_position + side.normalized() * (maxf(side.length(), radius) + 0.8)
	_player.global_position = front
	var back := _hum.global_position - front
	_player.visual.rotation.y = atan2(-back.x, -back.z)
	var swing := AttackData.new()
	swing.damage = 10.0
	swing.reach = 2.5
	swing.hit_width = 1.5
	swing.heavy = true
	_player._fit_hitbox(swing)
	_player.hitbox.activate(swing)
	await PhysicsTicks.run(self, 4)
	_player.hitbox.deactivate()


func test_a_melee_blow_reaches_the_neck_while_he_kneels() -> void:
	var stomp := _hum.data.get_attack(Humbaba.STOMP)
	_hum.start_attack(stomp)
	await PhysicsTicks.run(self, _ticks(stomp.total_time()))
	var before := _hum.resolve.resolve
	await _swing_from()
	var drop := _hum.data.max_resolve * _hum.neck_share
	assert_float(before - _hum.resolve.resolve).is_greater_equal(drop)


func test_a_melee_blow_reaches_the_splendour_while_he_recovers() -> void:
	var backhand := _hum.data.get_attack(Humbaba.BACKHAND)
	_hum.start_attack(backhand)
	await PhysicsTicks.run(self, _ticks(backhand.windup + backhand.active))
	var box := _hum.get_node("Visual/SplendourHurtbox") as Area3D
	var hp := _hum.splendour.hp
	await _swing_from(box.global_position - _hum.global_position)
	assert_float(_hum.splendour.hp).is_less(hp)


func test_the_camera_pulls_back_while_he_is_locked_on() -> void:
	var rig := _player.get_node("PlayerCamera") as PlayerCamera
	var normal := rig.pcam.spring_length
	# Within lock-on range, or LockOn drops the target on the next tick.
	_player.global_position = _hum.global_position + _hum.facing() * 8.0
	_player.lock_on.target = _hum
	await PhysicsTicks.run(self, _ticks(rig.giant_blend_time * 2.0))
	assert_float(rig.pcam.spring_length).is_equal_approx(_hum.data.lock_camera_length, 0.1)
	_player.lock_on.target = null
	await PhysicsTicks.run(self, _ticks(rig.giant_blend_time * 2.0))
	assert_float(rig.pcam.spring_length).is_equal_approx(normal, 0.1)
