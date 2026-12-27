extends GdUnitTestSuite
## The menu's way into a land puts Wren in the middle of its village: on her feet, dry and
## with room around her. A failure prints the nearest point that would do.

const SETTLE_TICKS := 120
## Half width of the clear room asked around Wren, in metres.
const ROOM := 0.9
const DRIFT := 1.5


func test_wren_arrives_on_open_ground_in_every_village() -> void:
	for land: Array in MainMenu.TEST_LANDS:
		if land.size() > 2:
			await _arrive(land[1], land[2], land[3])


func _arrive(path: String, spot: Vector2, view: float) -> void:
	var level := PlayKit.open_land(get_tree(), path, spot, view)
	var player := level.get("player") as Player
	# A villager may greet her on arrival and hold the game: the test lets it run on.
	for tick in SETTLE_TICKS:
		get_tree().paused = false
		await get_tree().physics_frame
	var at := player.global_position
	var drift := Vector2(at.x, at.z).distance_to(spot)
	var fine := (
		player.is_on_floor()
		and is_nan(player.water_surface_y)
		and drift < DRIFT
		and _clear(player, at)
	)
	var hint := "" if fine else str(_nearest_free(level, player, spot))
	(
		assert_bool(fine)
		. override_failure_message(
			(
				"%s: at %s (floor %s, water %s, drift %.1f), try %s"
				% [path, at, player.is_on_floor(), player.water_surface_y, drift, hint]
			)
		)
		. is_true()
	)
	get_tree().current_scene = null
	level.queue_free()
	await get_tree().process_frame


## True when nothing solid stands within ROOM of Wren standing at `feet`.
func _clear(player: Player, feet: Vector3) -> bool:
	var shape := CapsuleShape3D.new()
	shape.radius = ROOM
	shape.height = 2.4
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape
	query.transform = Transform3D(Basis.IDENTITY, feet + Vector3.UP * 1.5)
	query.collision_mask = player.collision_mask
	query.exclude = [player.get_rid()]
	return player.get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty()


## The nearest point of level ground with that room, looked for in widening rings.
func _nearest_free(level: Node, player: Player, spot: Vector2) -> Vector2:
	for ring in range(1, 30):
		for step in ring * 6:
			var point := spot + Vector2.from_angle(TAU * step / (ring * 6)) * ring
			var height: float = level.call(&"height_at", point.x, point.y)
			var feet := Vector3(point.x, height, point.y)
			if _clear(player, feet) and not _clear(player, feet + Vector3.DOWN * 0.8):
				return point
	return Vector2.INF
