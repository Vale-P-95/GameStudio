extends GdUnitTestSuite
## From Stillmere to the castle of Wyrmcrest and back, in the real lands: every end is within reach
## of a dry and open spot, and the land left behind is gone before the next one is built.

const STILLMERE := "res://src/levels/stillmere/stillmere_world.tscn"
const SETTLE_TICKS := 60
## Half width of the clear room asked around Wren, in metres.
const ROOM := 0.45
const DRIFT := 1.0


func after_test() -> void:
	get_tree().paused = false
	var level := get_tree().current_scene
	get_tree().current_scene = null
	if is_instance_valid(level):
		level.queue_free()
	await get_tree().process_frame


func test_wren_stands_dry_at_every_end() -> void:
	var ends := LandPassages.load_ends()
	for land: String in [LandPassages.BILGE, LandPassages.CASTLE, STILLMERE]:
		await LandSwap.go(get_tree(), land)
		for id: String in ends:
			if ends[id]["land"] == land:
				await _check_end(id, ends[id])


func test_the_land_left_is_gone_and_wren_keeps_her_weapons() -> void:
	var first: Node = await LandSwap.go(get_tree(), LandPassages.CASTLE)
	var left: WeakRef = weakref(first)
	var there := LandPassages.arrival("door_landing")
	var bilge: Node = await LandSwap.go(get_tree(), there["land"], there["spot"], there["view"])
	assert_object(left.get_ref()).is_null()
	assert_object(get_tree().current_scene).is_same(bilge)
	var player := bilge.get("player") as Player
	assert_float(player.global_position.distance_to(there["spot"])).is_less(DRIFT)
	assert_array(player.stats.melee_weapons).is_not_empty()


func _check_end(id: String, end: Dictionary) -> void:
	var level := get_tree().current_scene
	var passages := level.get_node("LandPassages") as LandPassages
	var player := level.get("player") as Player
	for key: String in ["at", "arrive"]:
		var spot := Vector3(end[key][0], end[key][1], end[key][2])
		player.velocity = Vector3.ZERO
		player.global_position = spot + Vector3.UP * 0.3
		player.reset_physics_interpolation()
		for tick in SETTLE_TICKS:
			get_tree().paused = false
			await get_tree().physics_frame
		var feet := player.global_position
		var drift := Vector2(feet.x - spot.x, feet.z - spot.z).length()
		var dry := player.is_on_floor() and is_nan(player.water_surface_y)
		(
			assert_bool(dry and drift < DRIFT and _clear(player, feet))
			. override_failure_message(
				(
					"%s, %s: at %s, floor %s, water %s, clear %s"
					% [
						id,
						key,
						feet,
						player.is_on_floor(),
						player.water_surface_y,
						_clear(player, feet)
					]
				)
			)
			. is_true()
		)
		if key == "at":
			assert_str(passages.offered()).is_equal(id)


## True when nothing solid stands within ROOM of Wren standing at `feet`.
func _clear(player: Player, feet: Vector3) -> bool:
	var shape := CapsuleShape3D.new()
	shape.radius = ROOM
	shape.height = 1.4
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape
	query.transform = Transform3D(Basis.IDENTITY, feet + Vector3.UP * 1.3)
	query.collision_mask = player.collision_mask
	query.exclude = [player.get_rid()]
	return player.get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty()
