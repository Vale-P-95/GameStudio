extends GdUnitTestSuite
## The walls of La Sentina hold the real Wren: no way over them or through them, by jumping on the
## furniture or by grabbing the top of a low passage
## (design/levels/stillmere/dungeon-sentina-wyrmcrest.md).

const SCENE := "res://src/levels/sentina/sentina_graybox.tscn"
const STEP_TICKS := 3
## Ticks to land before pushing.
const SETTLE_TICKS := 20
const WORLD_MASK := 1

var _world: SentinaGraybox
var _wren: Player


func before_test() -> void:
	_world = auto_free((load(SCENE) as PackedScene).instantiate())
	add_child(_world)
	await PhysicsTicks.run(self, 30)
	_wren = _world.player
	_wren.read_device_input = false


func test_every_space_is_closed_by_a_solid_ceiling() -> void:
	var space := _wren.get_world_3d().direct_space_state
	for entry: Dictionary in _world.layout.data["spaces"]:
		var rect := SentinaLayout.rect_of(entry)
		var high: float = entry["ceiling"]
		for share: Vector2 in [Vector2(0.1, 0.1), Vector2(0.5, 0.5), Vector2(0.9, 0.9)]:
			var at := rect.position + rect.size * share
			var query := PhysicsRayQueryParameters3D.create(
				Vector3(at.x, high - 0.2, at.y), Vector3(at.x, high + 0.3, at.y), WORLD_MASK
			)
			(
				assert_bool(space.intersect_ray(query).is_empty())
				. override_failure_message("No ceiling in %s at %s" % [entry["id"], at])
				. is_false()
			)


## Bunks, table and stove stand against the dormitory walls, two metres under their top.
func test_jumping_on_the_dormitory_furniture_keeps_wren_under_the_ceiling() -> void:
	var ceiling: float = _world.layout.space("dormitorio")["ceiling"]
	for spot: Array in [[-24.95, -1.0], [-20.75, -1.0], [-13.55, 1.0], [-17.75, 1.0]]:
		var highest := await _hop_towards(
			Vector3(spot[0], 2.45, 11.5 + spot[1] * 0.5), Vector2(0, spot[1])
		)
		(
			assert_float(highest)
			. override_failure_message("Wren rose to %s at x %s" % [highest, spot[0]])
			. is_less(ceiling - 1.5)
		)
		assert_float(_wren.global_position.z).is_between(8.0, 15.0)


## From the water of La Gola, the jamb of the low passage sits under a much taller wall: a hop
## there used to grab the top of the passage, on the far side of that wall.
func test_the_low_passage_gives_no_ledge_through_the_wall_of_the_throat() -> void:
	_wren.global_position = Vector3(44.65, 0.75, 31.05)
	var obstacle := _wren.traversal.scan(Vector3.LEFT)
	assert_bool(obstacle.found).is_true()
	var grabbed := (
		obstacle.has_top
		and obstacle.height <= _wren.stats.ledge_max_height
		and _wren.traversal.start_ledge(obstacle)
	)
	assert_bool(grabbed).is_false()


## Running and jumping at low furniture against a wall: a vault never carries Wren past it.
func test_vaulting_the_furniture_by_a_wall_stays_inside_the_room() -> void:
	# Start, way, space: barrels of the landing and of the wheel hall, trough of the gallery.
	for run: Array in [
		[Vector3(-39.8, 6.05, 11.0), Vector2.UP, "approdo"],
		[Vector3(7.6, 0.05, 4.0), Vector2.UP, "ruota"],
		[Vector3(34.0, 0.05, 17.6), Vector2.DOWN, "chiuse"],
	]:
		var room := SentinaLayout.rect_of(_world.layout.space(run[2]))
		for hop: bool in [false, true]:
			await _hop_towards(run[0], run[1], hop)
			var at := _wren.global_position
			(
				assert_bool(room.has_point(Vector2(at.x, at.z)))
				. override_failure_message("Wren left %s, now at %s" % [run[2], at])
				. is_true()
			)


## Puts Wren at `from` and pushes her `way` for a few seconds. Returns the highest her feet got.
func _hop_towards(from: Vector3, way: Vector2, hop := true) -> float:
	_wren.input.move = Vector2.ZERO
	_wren.velocity = Vector3.ZERO
	_wren.stamina.current = _wren.stamina.max_stamina
	_wren.global_position = from
	_wren.traversal.forget_fall()
	_wren.reset_physics_interpolation()
	await PhysicsTicks.run(self, SETTLE_TICKS)
	var highest := from.y
	for i in 90:
		var dir := Vector3(way.x, 0, way.y).rotated(Vector3.UP, -_wren.camera_yaw)
		_wren.input.move = Vector2(dir.x, dir.z)
		_wren.input.jump_pressed = hop and i % 8 == 0
		await PhysicsTicks.run(self, STEP_TICKS)
		highest = maxf(highest, _wren.global_position.y)
	_wren.input.move = Vector2.ZERO
	_wren.input.jump_pressed = false
	return highest
