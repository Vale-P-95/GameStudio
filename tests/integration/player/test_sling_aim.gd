extends GdUnitTestSuite
## Sling aim view (piano animazioni e controlli, PR 5): over the shoulder,
## a crosshair on screen and aimed stones that fly where it points.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
const CameraFoe := preload("res://tools/godot/playtester/camera_foe.gd")

var _runner: GdUnitSceneRunner
var _player: Player
var _stones: Array[SlingStone] = []


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = PI
	_stones.clear()
	_player.stone_thrown.connect(func(stone: SlingStone) -> void: _stones.append(stone))
	await PhysicsTicks.run(self, 20)


func _aim(ticks: int) -> void:
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await PhysicsTicks.run(self, ticks)


func test_aiming_moves_the_camera_over_the_shoulder_and_back() -> void:
	var rig := _player.camera_rig
	await _aim(60)
	assert_float(rig.aim_blend).is_equal(1.0)
	assert_float(rig.pcam.spring_length).is_equal_approx(rig.aim_spring_length, 0.01)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 30)
	assert_float(rig.aim_blend).is_equal(0.0)
	assert_float(rig.pcam.spring_length).is_greater(rig.aim_spring_length + 1.0)


func test_crosshair_shows_only_while_aiming() -> void:
	var hud := _runner.find_child("Hud")
	assert_bool(hud.crosshair_visible()).is_false()
	await _aim(60)
	assert_bool(hud.crosshair_visible()).is_true()
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 5)
	assert_bool(hud.crosshair_visible()).is_false()


func test_aimed_stone_rises_when_the_view_looks_up() -> void:
	_player.camera_rig.pitch = deg_to_rad(25.0)
	await _aim(60)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_stones.size()).is_equal(1)
	assert_float(_stones[0].velocity.y).is_greater(2.0)


func test_aimed_stone_flies_toward_the_crosshair() -> void:
	_player.camera_rig.pitch = 0.0
	await _aim(60)
	var hit := _player.camera_rig.aim_hit()
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 1)
	assert_int(_stones.size()).is_equal(1)
	var stone := _stones[0]
	var to_point: Vector3 = hit["point"] - stone.global_position
	var flat_dir := Vector2(stone.velocity.x, stone.velocity.z).normalized()
	var flat_goal := Vector2(to_point.x, to_point.z).normalized()
	assert_float(flat_dir.dot(flat_goal)).is_greater(0.98)


func test_the_ring_shows_where_the_stone_lands() -> void:
	_player.camera_rig.pitch = deg_to_rad(-25.0)
	await _aim(60)
	var drop: SlingLanding = _runner.scene().find_children("*", "SlingLanding", true, false)[0]
	assert_bool(drop.visible).is_true()
	var aimed := _player.camera_rig.aim_hit()["point"] as Vector3
	assert_float(drop.global_position.distance_to(aimed)).is_less(0.6)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 5)
	assert_bool(drop.visible).is_false()


func test_a_released_shot_rings_a_target_in_front() -> void:
	var target := SlingTarget.new()
	var ball := SphereShape3D.new()
	ball.radius = 0.3
	var shape := CollisionShape3D.new()
	shape.shape = ball
	target.add_child(shape)
	_player.get_parent().add_child(target)
	var hits: Array[Vector3] = []
	target.struck.connect(func(at: Vector3, _velocity: Vector3) -> void: hits.append(at))
	_player.camera_rig.pitch = 0.0
	await _aim(60)
	var camera := get_viewport().get_camera_3d()
	target.global_position = camera.global_position - camera.global_basis.z * 9.0
	await PhysicsTicks.run(self, 3)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 40)
	assert_int(hits.size()).is_equal(1)
	target.queue_free()


func test_the_aim_help_works_only_with_the_gamepad() -> void:
	var rig := _player.camera_rig
	var target := SlingTarget.new()
	_player.get_parent().add_child(target)
	rig.pitch = 0.0
	await _aim(60)
	var camera := get_viewport().get_camera_3d()
	var off := camera.global_basis.x * 0.25
	target.global_position = camera.global_position - camera.global_basis.z * 8.0 + off
	rig._on_pad = false
	assert_object(rig.aim_pull()).is_null()
	rig._on_pad = true
	assert_object(rig.aim_pull()).is_same(target)
	assert_vector(rig.aim_hit()["point"]).is_equal_approx(
		target.global_position, Vector3.ONE * 0.01
	)
	var before := GameSession.accessibility.aim_assist
	GameSession.accessibility.aim_assist = 0.0
	assert_object(rig.aim_pull()).is_null()
	GameSession.accessibility.aim_assist = before
	target.queue_free()


func test_a_shot_at_a_locked_foe_flies_at_it_from_the_first_moment() -> void:
	var foe: Node3D = auto_free(CameraFoe.new())
	add_child(foe)
	foe.global_position = _player.global_position + Vector3(0.0, 0.0, 8.0)
	_player.lock_on.target = foe
	await PhysicsTicks.run(self, 60)
	for ticks: int in [16, 60]:
		await _aim(ticks)
		assert_bool(_player.is_aiming()).is_true()
		var shot := SlingAim.launch(_player, 1.0)
		var goal: Vector3 = _player.lock_on.target_point() - shot[0]
		var off := Vector2(shot[1].x, shot[1].z).angle_to(Vector2(goal.x, goal.z))
		assert_float(absf(rad_to_deg(off))).is_less(1.5)
		_player.input.sling_held = false
		await PhysicsTicks.run(self, 60)
