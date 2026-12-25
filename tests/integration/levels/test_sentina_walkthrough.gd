extends GdUnitTestSuite
## The real Wren walks La Sentina from the landing to the great hall: route, three water heights
## and sizes (design/levels/stillmere/dungeon-sentina-wyrmcrest.md).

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


func test_wren_walks_the_whole_dungeon() -> void:
	# Landing, wet stair, dormitory, wheel hall, sluice gallery.
	await _walk(
		[
			[-38, 11.5],
			[-26, 11.5],
			[-9, 11.5],
			[0.5, 11.5],
			[9, 5],
			[19, 5],
			[19, 5],
			[25, 12],
			[27, 12]
		]
	)
	await _walk([[27, 6.2], [33, 6.2]])
	await _turn("volantino_media")
	# Board the boat at middle water, then raise the lake and ride it to the balcony.
	await _walk([[37.4, 6.2]])
	assert_str(String(_world.interact())).is_equal("volantino_alta")
	# The chain bell rings for a moment before the water moves: time to step on the boat.
	await _walk([[37.4, 8.6]])
	await _settle()
	assert_float(_wren.global_position.y).is_greater(2.0)
	await _walk([[40.5, 8.6]], true)
	assert_float(_wren.global_position.y).is_greater(3.0)
	# Kappa well: free it from the ledge stairs, then climb back.
	await _walk([[40.5, 12], [45, 12], [45.2, 17.5], [46.5, 17.5], [54.5, 17.5], [52, 11]])
	await _turn("kappa")
	await _walk([[54.5, 17.5], [46.5, 17.5], [45.2, 17.5], [45, 12], [40.5, 12]])
	# Lower the water and take the low doors.
	await _walk([[40.5, 6.2], [29, 6.2]])
	await _turn("volantino_bassa")
	await _walk([[27, 6.2], [27, 12], [25, 12], [20, 12]])
	await _walk([[19, 22], [19, 30], [19, 33], [39, 33]])
	assert_float(_wren.global_position.y).is_less(-1.5)
	assert_bool(await _try_walk(Vector2(43, 33), 120)).is_false()
	# The great wheel still bars the Throat: stop it, then go through.
	await _walk([[19, 33], [19, 30], [19, 22], [20, 12]])
	await _turn("freno_ruota")
	# The fight has its own suite (test_sentina_boss.gd): here it is taken as won.
	_world.boss.defeat()
	await _settle()
	await _walk(
		[[19, 22], [19, 33], [42, 33], [45.5, 33], [45.5, 45], [50, 45], [50, 39], [50, 26.5]]
	)
	await _turn("leva_gola")
	# Out by the hearth: back to the dormitory and up to the great hall.
	await _walk(
		[
			[50, 39],
			[50, 45],
			[45.5, 45],
			[45.5, 33],
			[19, 33],
			[19, 22],
			[9, 11.5],
			[-9, 11.5],
			[-17, 11.5],
			[-17, -6]
		]
	)
	assert_float(_wren.global_position.y).is_greater(7.5)


func test_low_doors_are_shut_by_the_water_at_middle_height() -> void:
	_wren.global_position = Vector3(5, 0.1, 22)
	_wren.reset_physics_interpolation()
	await PhysicsTicks.run(self, 20)
	await _walk([[5, 29]])
	var reached := await _try_walk(Vector2(5, 34), 240)
	assert_bool(reached).is_false()
	assert_float(_wren.global_position.z).is_less(30.0)


func _turn(point: String) -> void:
	assert_str(String(_world.interact())).is_equal(point)
	await _settle()


func _settle() -> void:
	while _world.is_water_moving():
		await PhysicsTicks.run(self, STEP_TICKS)
	await PhysicsTicks.run(self, STEP_TICKS)


func _walk(spots: Array, hop := false) -> void:
	for spot: Array in spots:
		var target := Vector2(spot[0], spot[1])
		var reached := await _try_walk(target, 900, hop)
		(
			assert_bool(reached)
			. override_failure_message(
				"Wren stopped at %s on the way to %s" % [_wren.global_position, target]
			)
			. is_true()
		)


func _try_walk(target: Vector2, ticks: int, hop := false) -> bool:
	var spent := 0
	while spent < ticks:
		var at := Vector2(_wren.global_position.x, _wren.global_position.z)
		var away := target - at
		if away.length() < 0.6:
			_wren.input.move = Vector2.ZERO
			await PhysicsTicks.run(self, STEP_TICKS)
			return true
		var dir := Vector3(away.x, 0, away.y).normalized().rotated(Vector3.UP, -_wren.camera_yaw)
		_wren.input.move = Vector2(dir.x, dir.z)
		_wren.input.jump_pressed = hop and spent % 30 == 0
		await PhysicsTicks.run(self, STEP_TICKS)
		spent += STEP_TICKS
	_wren.input.move = Vector2.ZERO
	return false


func test_the_dry_pool_has_a_way_out() -> void:
	_world.set_water("low")
	await _settle()
	_wren.global_position = Vector3(33, -2.3, 12)
	_wren.reset_physics_interpolation()
	await PhysicsTicks.run(self, 20)
	await _walk([[33, 16], [27, 16]])
	assert_float(_wren.global_position.y).is_greater(-0.2)
