extends GdUnitTestSuite
## The far camps of the Floe: the way down to the sea ice is walkable and the beacon writes the
## camps on the map.

const WORLD := "res://src/levels/floe/floe_world.tscn"


func _ground(_x: float, _z: float) -> float:
	return 20.0


func test_the_beacon_notes_every_camp_only_from_its_terrace() -> void:
	var camps: FloeCamps = auto_free(FloeCamps.new())
	camps.knowledge = MapKnowledge.new()
	camps.setup(_ground)
	camps.look_from(Vector3(146.0, 20.0, 118.0))
	assert_int(camps.knowledge.known().size()).is_equal(0)
	camps.look_from(Vector3(146.0, 24.5, 118.0))
	assert_int(camps.knowledge.known().size()).is_equal(FloeCamps.CAMPS.size())


func test_the_ramp_leads_from_the_shore_down_to_the_sea_ice() -> void:
	var world: Node3D = auto_free(load(WORLD).instantiate())
	add_child(world)
	for i in 10:
		await get_tree().physics_frame
	# The terrain only has collision around Wren: bring her to the shore first.
	var wren := world.get("player") as Node3D
	wren.global_position = Vector3(-36.0, 13.0, -62.0)
	for i in 40:
		await get_tree().physics_frame
	var space := world.get_world_3d().direct_space_state
	var last := INF
	for step in 17:
		var x := -38.0 - step
		var ray := PhysicsRayQueryParameters3D.create(
			Vector3(x, 14.0, -62.0), Vector3(x, 8.0, -62.0), 1
		)
		var hit := space.intersect_ray(ray)
		assert_bool(hit.is_empty()).override_failure_message("no floor at x %.0f" % x).is_false()
		if hit.is_empty():
			return
		var height: float = hit.position.y
		if last != INF:
			(
				assert_float(absf(height - last))
				. override_failure_message("step of %.2f m at x %.0f" % [height - last, x])
				. is_less(0.6)
			)
		last = height
