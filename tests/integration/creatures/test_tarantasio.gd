extends GdUnitTestSuite
## Tarantasio, the great clash (design/mechanics/incontri-e-bestiario.md, section 4).

const ARENA := "res://src/levels/test_range/sink_arena.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _tara: Tarantasio


func before_test() -> void:
	_runner = scene_runner(ARENA)
	_player = _runner.find_child("Player")
	_tara = _runner.find_child("Tarantasio")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await PhysicsTicks.run(self, 5)


func _ticks(seconds: float) -> int:
	return ceili(seconds * 60.0) + 3


func _hit(hurtbox_name: String, amount: float, ranged := false) -> void:
	var info := DamageInfo.new()
	info.attacker = _player
	info.amount = amount
	info.ranged = ranged
	(_tara.get_node("Visual/%s" % hurtbox_name) as Hurtbox).receive_hit(info)


func test_crossing_a_threshold_dives_for_a_breather_then_surfaces() -> void:
	_tara.bt_player.set_active(false)
	_tara.resolve.apply_tale_action(_tara.data.max_resolve * 0.4)
	await PhysicsTicks.run(self, 2)
	assert_int(_tara.phase).is_equal(2)
	assert_bool(_tara.diving).is_true()
	assert_bool(_tara.is_targetable()).is_false()
	assert_bool(_tara.resolve.can_be_hit()).is_false()
	assert_bool(_tara.start_attack(_tara.data.get_attack(&"t_bite_pair"))).is_false()
	await PhysicsTicks.run(self, _ticks(_tara.dive_time))
	assert_bool(_tara.diving).is_false()
	assert_bool(_tara.resolve.can_be_hit()).is_true()


func test_the_phase_change_waits_for_the_end_of_the_move() -> void:
	_tara.bt_player.set_active(false)
	var lunge := _tara.data.get_attack(&"t_reed_lunge")
	_tara.start_attack(lunge)
	_tara.resolve.apply_tale_action(_tara.data.max_resolve * 0.4)
	await PhysicsTicks.run(self, 10)
	assert_int(_tara.phase).is_equal(1)
	assert_bool(_tara.diving).is_false()
	await PhysicsTicks.run(self, _ticks(lunge.total_time()))
	assert_int(_tara.phase).is_equal(2)
	assert_bool(_tara.diving).is_true()


func test_running_aground_on_the_thin_flats_is_a_tale_action() -> void:
	var state := {"stranded": false}
	_tara.stranded.connect(func() -> void: state.stranded = true)
	_tara.bt_player.set_active(false)
	var flats := _runner.find_child("ThinFlats") as Node3D
	_tara.global_position = flats.global_position + Vector3.UP * 0.1
	await PhysicsTicks.run(self, 5)
	assert_bool(state.stranded).is_true()
	var expected := _tara.data.max_resolve * (1.0 - _tara.strand_share)
	assert_float(_tara.resolve.resolve).is_equal_approx(expected, 0.01)
	assert_bool(_tara.resolve.is_stunned()).is_true()
	await PhysicsTicks.run(self, _ticks(_tara.strand_stun - 1.0))
	assert_bool(_tara.resolve.is_stunned()).is_true()


func test_only_a_stone_breaks_a_breath_sac_and_the_fog_clears() -> void:
	_tara.bt_player.set_active(false)
	var sac := _tara.get_node("SacLeftPart") as BreakablePart
	_hit("SacLeftHurtbox", 80.0)
	assert_bool(sac.is_broken()).is_false()
	var cloud := FeverCloud.create(10.0, 20.0, 8.0)
	_runner.scene().add_child(cloud)
	var before := _tara.resolve.resolve
	_hit("SacLeftHurtbox", 70.0, true)
	assert_bool(sac.is_broken()).is_true()
	var sac_drop := _tara.data.max_resolve * _tara.sac_share
	assert_float(before - _tara.resolve.resolve).is_greater_equal(sac_drop)
	assert_bool(GameSession.bestiary.has_line(&"tarantasio", &"breath")).is_true()
	assert_bool(_tara.get_node("Visual/SacLeft").visible).is_false()
	assert_float(_tara.fog_blocked_time()).is_greater(0.0)
	await PhysicsTicks.run(self, 2)
	assert_bool(is_instance_valid(cloud)).is_false()


func test_fever_breath_leaves_a_cloud_that_drains_stamina() -> void:
	_tara.bt_player.set_active(false)
	var breath := _tara.data.get_attack(&"t_fever_breath")
	_tara.start_attack(breath)
	await PhysicsTicks.run(self, _ticks(breath.windup))
	var clouds := _runner.scene().get_tree().get_nodes_in_group(FeverCloud.GROUP)
	assert_int(clouds.size()).is_equal(1)
	var cloud := clouds[0] as FeverCloud
	_player.global_position = cloud.global_position + Vector3.UP * 0.1
	await PhysicsTicks.run(self, 5)
	var full := _player.stamina.current
	await PhysicsTicks.run(self, 60)
	assert_float(_player.stamina.current).is_less(full - cloud.stamina_drain * 0.5)


func test_breaking_the_tail_retires_the_tail_sweep() -> void:
	_tara.bt_player.set_active(false)
	_hit("TailHurtbox", 200.0)
	assert_bool((_tara.get_node("TailPart") as BreakablePart).is_broken()).is_true()
	assert_float(_tara.cooldowns.get(&"t_tail_sweep", 0.0)).is_equal(INF)


func test_tarantasio_wears_its_3d_model_and_the_lock_on_aims_at_the_head() -> void:
	var model := _tara.get_node_or_null("Visual/Model")
	assert_object(model).is_not_null()
	assert_bool(model.find_children("*", "MeshInstance3D", true, false).is_empty()).is_false()
	var point := _tara.get_lock_on_point()
	assert_float(point.y - _tara.global_position.y).is_equal_approx(_tara.head_height, 0.01)
	var ahead := (point - _tara.global_position).dot(_tara.facing())
	assert_float(ahead).is_equal_approx(_tara.head_distance, 0.01)


func test_every_attack_has_its_own_clip_on_the_attack_timeline() -> void:
	var anim: AnimationPlayer = _tara.find_children("*", "AnimationPlayer", true, false)[0]
	for attack: AttackData in _tara.data.attacks:
		assert_bool(anim.has_animation(attack.id)).is_true()
		var length := anim.get_animation(attack.id).length
		assert_float(length).is_equal_approx(attack.total_time(), 0.05)
	assert_bool(_tara.has_tired_clips).is_true()


func test_the_breath_sacs_follow_the_raised_throat() -> void:
	_tara.bt_player.set_active(false)
	var sac := _tara.get_node("Visual/SacLeft") as Node3D
	var hurtbox := _tara.get_node("Visual/SacLeftHurtbox") as Node3D
	var rest := sac.position.y
	var breath := _tara.data.get_attack(&"t_fever_breath")
	_tara.start_attack(breath)
	await PhysicsTicks.run(self, _ticks(breath.windup * 0.9))
	assert_float(sac.position.y).is_greater(rest + 0.3)
	var gap := hurtbox.to_global(Vector3(-0.55, 1.55, -5.6)).distance_to(sac.global_position)
	assert_float(gap).is_less(0.4)


## Sixteen metres of body: turned across, the solid shape is across too.
func test_the_solid_body_turns_with_the_model() -> void:
	_tara.bt_player.set_active(false)
	for degrees: float in [0.0, 90.0, 210.0]:
		_tara.visual.rotation.y = deg_to_rad(degrees)
		await PhysicsTicks.run(self, 2)
		var solid := (_tara.get_node("CollisionShape3D") as Node3D).global_basis.z
		assert_float(absf(solid.dot(_tara.facing()))).is_equal_approx(1.0, 0.001)


func test_the_dive_sinks_and_rises_without_a_jump() -> void:
	_tara.bt_player.set_active(false)
	_tara.resolve.apply_tale_action(_tara.data.max_resolve * 0.4)
	var last := _tara.visual.position.y
	var biggest := 0.0
	for i in _ticks(_tara.dive_time + 1.0) + 1:
		# One tick at a time: PhysicsTicks.run(1) spans two.
		await get_tree().physics_frame
		biggest = maxf(biggest, absf(_tara.visual.position.y - last))
		last = _tara.visual.position.y
	assert_float(biggest).is_between(0.01, 0.3)
	assert_float(last).is_equal_approx(0.0, 0.01)
