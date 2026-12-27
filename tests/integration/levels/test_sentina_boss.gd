extends GdUnitTestSuite
## The runaway wheel with the real Wren: pins broken with the pole, the water to the balcony, the
## drum hooked while the wheel is stuck (design/levels/stillmere/dungeon-sentina-wyrmcrest.md, 7).

const SCENE := "res://src/levels/sentina/sentina_graybox.tscn"
const STEP_TICKS := 6

var _world: SentinaGraybox
var _wren: Player


func before_test() -> void:
	_world = auto_free((load(SCENE) as PackedScene).instantiate())
	add_child(_world)
	await PhysicsTicks.run(self, 30)
	_wren = _world.player
	_wren.read_device_input = false
	_world.set_flag(&"kappa_libero")


func test_the_brake_starts_the_fight() -> void:
	await _place(Vector3(20, 0.05, 12))
	assert_str(String(_world.interact())).is_equal("freno_ruota")
	assert_bool(_world.boss.active).is_true()
	assert_int(_world.boss.phase).is_equal(1)
	assert_int(_world.boss.pins.size()).is_equal(2)
	assert_bool(_world.has_flag(&"ruota_ferma")).is_false()


func test_a_sweep_hurts_who_stays_on_the_mark() -> void:
	await _place(Vector3(6, 0.05, 12))
	_world.boss.start()
	var before := _wren.health.current
	await _until(&"sweep")
	await PhysicsTicks.run(self, 40)
	assert_float(_wren.health.current).is_less(before)


func test_the_pole_breaks_the_pins_and_the_water_starts_to_move() -> void:
	_world.boss.start()
	for pin: SentinaBoss.BrakePin in _world.boss.pins.duplicate():
		var side := 1.0 if pin.position.z < 12.0 else -1.0
		await _place(pin.position + Vector3(0, 0.05, side * 1.4))
		_wren.health.reset()
		var full := pin.health
		for swing in 12:
			if pin.health <= 0.0:
				break
			_face(pin.position)
			_wren.input.attack_light_pressed = true
			await PhysicsTicks.run(self, 48)
		assert_float(pin.health).is_less(full)
		assert_float(pin.health).is_equal(0.0)
	assert_int(_world.boss.phase).is_equal(2)
	await PhysicsTicks.run(self, 30)
	assert_bool(_world.is_water_moving() or _world.water_name == "high").is_true()


func test_high_water_lifts_the_buckets_to_the_balcony() -> void:
	await _place(Vector3(22.2, 0.7, 16.9))
	_world.set_water("high")
	await _settle()
	assert_float(_wren.global_position.y).is_greater(2.0)
	await _walk(Vector2(22.2, 18.7), true)
	await _walk(Vector2(22.3, 21.0), true)
	assert_float(_wren.global_position.y).is_greater(3.0)


func test_three_hooks_on_the_drum_stop_the_wheel() -> void:
	_world.boss.start()
	_world.boss.stop_water()
	# stop_water only answers in phase 2.
	assert_int(_world.boss.phase).is_equal(1)
	for pin: SentinaBoss.BrakePin in _world.boss.pins:
		var info := DamageInfo.new()
		info.amount = 100.0
		pin.apply_damage(info)
	await _place(Vector3(22.3, 3.25, 21.0))
	assert_str(String(_world.interact())).is_equal("fermo_acqua")
	assert_int(_world.boss.phase).is_equal(3)
	await _settle()
	await _place(Vector3(3, 0.05, 12))
	for hook in 3:
		_wren.health.reset()
		await _until(&"stuck")
		var wheel := _world.boss.wheel.position
		_wren.global_position = Vector3(wheel.x + 2.4, 0.05, wheel.z)
		_wren.reset_physics_interpolation()
		assert_str(String(_world.interact())).is_equal("pertica")
	assert_bool(_world.boss.active).is_false()
	assert_bool(_world.has_flag(&"ruota_ferma")).is_true()


func test_a_fall_restarts_the_phase_at_the_door() -> void:
	await _place(Vector3(6, 0.05, 12))
	_world.boss.start()
	await _until(&"bucket_warn")
	_wren.health.current = 1.0
	var spent := 0
	while _wren.state != Player.State.DEAD and spent < 600:
		await PhysicsTicks.run(self, STEP_TICKS)
		spent += STEP_TICKS
	assert_int(_wren.state).is_equal(Player.State.DEAD)
	assert_bool(_world.boss.active).is_false()
	assert_str(String(_world.interact())).is_empty()
	spent = 0
	while _wren.state == Player.State.DEAD and spent < 1800:
		_wren.input.jump_pressed = true
		await PhysicsTicks.run(self, STEP_TICKS)
		spent += STEP_TICKS
	await PhysicsTicks.run(self, 30)
	assert_float(_wren.global_position.distance_to(_world.restart_at)).is_less(1.0)
	_world.boss.start()
	assert_int(_world.boss.phase).is_equal(1)


func test_the_drum_cannot_be_hooked_from_the_balcony() -> void:
	_world.boss.start()
	for pin: SentinaBoss.BrakePin in _world.boss.pins:
		var info := DamageInfo.new()
		info.amount = 100.0
		pin.apply_damage(info)
	_world.boss.stop_water()
	await _settle()
	await _place(Vector3(22.3, 3.25, 21.0))
	await _until(&"stuck")
	_wren.global_position = Vector3(21.0, 3.25, 20.0)
	assert_bool(_world.boss.hook()).is_false()


func _place(at: Vector3) -> void:
	_wren.global_position = at
	_wren.velocity = Vector3.ZERO
	_wren.reset_physics_interpolation()
	await PhysicsTicks.run(self, 30)


func _face(target: Vector3) -> void:
	var away := target - _wren.global_position
	_wren.visual.rotation.y = MovementMath.yaw_of(Vector3(away.x, 0, away.z).normalized())


func _until(move: StringName) -> void:
	var spent := 0
	while _world.boss.move != move and spent < 1800:
		await PhysicsTicks.run(self, STEP_TICKS)
		spent += STEP_TICKS
	assert_str(String(_world.boss.move)).is_equal(String(move))


func _settle() -> void:
	while _world.is_water_moving():
		await PhysicsTicks.run(self, STEP_TICKS)
	await PhysicsTicks.run(self, STEP_TICKS)


func _walk(target: Vector2, hop := false) -> void:
	var spent := 0
	while spent < 900:
		var away := target - Vector2(_wren.global_position.x, _wren.global_position.z)
		if away.length() < 0.6:
			break
		var dir := Vector3(away.x, 0, away.y).normalized().rotated(Vector3.UP, -_wren.camera_yaw)
		_wren.input.move = Vector2(dir.x, dir.z)
		_wren.input.jump_pressed = hop and spent % 30 == 0
		await PhysicsTicks.run(self, STEP_TICKS)
		spent += STEP_TICKS
	_wren.input.move = Vector2.ZERO
