## The rocks of the harbour have lighter levels, and up close they are the same as before.
extends GdUnitTestSuite

const RockImport := preload("res://src/levels/narrows_porto/riva/rock_import.gd")
const SIDE := 24


func test_a_rock_torn_by_its_seams_steps_down_all_the_same() -> void:
	var rock := _torn_ground(RockImport.UNWRAPPED[0])
	assert_array(_levels_of(rock)).is_empty()
	var light := RockImport.with_levels(rock)
	assert_int(_levels_of(light).size()).is_greater(0)
	assert_int(light.get_faces().size()).is_equal(rock.get_faces().size())
	assert_object(light.surface_get_material(0)).is_same(rock.surface_get_material(0))
	assert_bool(light.get_aabb().is_equal_approx(rock.get_aabb())).is_true()


func test_its_shadow_has_the_same_levels() -> void:
	var light := RockImport.with_levels(_torn_ground(RockImport.UNWRAPPED[0]))
	assert_int(_levels_of(light.shadow_mesh).size()).is_equal(_levels_of(light).size())
	assert_int(light.shadow_mesh.surface_get_array_index_len(0)).is_equal(
		light.surface_get_array_index_len(0)
	)
	assert_int(light.shadow_mesh.surface_get_array_len(0)).is_less(light.surface_get_array_len(0))


func test_what_needs_its_unwrapping_is_left_alone() -> void:
	var wall := _torn_ground("muro")
	assert_object(RockImport.with_levels(wall)).is_same(wall)


func _levels_of(mesh: Mesh) -> Array:
	return RenderingServer.mesh_get_surface(mesh.get_rid(), 0).get("lods", [])


## Flat ground with each square unwrapped by itself, as the rocks are.
func _torn_ground(worn: String) -> ArrayMesh:
	var made := SurfaceTool.new()
	made.begin(Mesh.PRIMITIVE_TRIANGLES)
	for x in SIDE:
		for z in SIDE:
			for corner: Vector2i in [
				Vector2i(0, 0),
				Vector2i(1, 0),
				Vector2i(1, 1),
				Vector2i(0, 0),
				Vector2i(1, 1),
				Vector2i(0, 1)
			]:
				made.set_normal(Vector3.UP)
				made.set_uv(Vector2(x * 2 + corner.x, z * 2 + corner.y))
				made.add_vertex(Vector3(x + corner.x, 0.0, z + corner.y))
	made.index()
	var material := StandardMaterial3D.new()
	material.resource_name = worn
	made.set_material(material)
	return made.commit()
