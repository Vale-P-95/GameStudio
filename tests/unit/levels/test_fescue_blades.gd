## The fescue of the cliff is made lighter at import, and stays the same tuft.
extends GdUnitTestSuite

const FescueBlades := preload("res://src/levels/narrows_porto/riva/fescue_blades.gd")
const LIBRARY := "res://assets/art/environments/narrows_riva/piante_rupe.glb"


## Two blades of five sections, one metre tall, their triangles mixed as the importer leaves them.
func _blades(turned: bool) -> ArrayMesh:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	var places := PackedVector3Array()
	var uvs := PackedVector2Array()
	var ways: Array[PackedInt32Array] = []
	for blade in 2:
		for row in 6:
			for side in 2:
				places.append(Vector3(blade + side * 0.01, row * 0.2, 0.0))
				uvs.append(Vector2(side * 0.0234, 0.502 + row * 0.0992))
		for row in 5:
			var low := blade * 12 + row * 2
			ways.append(PackedInt32Array([low, low + 1, low + 3]))
			ways.append(PackedInt32Array([low, low + 3, low + 2]))
	var order := PackedInt32Array()
	for i in ways.size():
		var way := ways[i * 7 % ways.size()]
		if turned:
			way.reverse()
		order.append_array(way)
	arrays[Mesh.ARRAY_VERTEX] = places
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = order
	var made := ArrayMesh.new()
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return made


func test_a_blade_keeps_its_ends_its_width_and_its_front() -> void:
	for turned: bool in [false, true]:
		var mesh := _blades(turned)
		var lighter := FescueBlades.lighten(mesh, "festuca_a_l0")
		var before := mesh.get_faces()
		var after := lighter.get_faces()
		assert_int(before.size()).is_equal(2 * 10 * 3)
		assert_int(after.size()).is_equal(2 * 6 * 3)
		assert_float(_area(after)).is_equal_approx(_area(before), 0.0001)
		assert_vector(lighter.get_aabb().size).is_equal_approx(
			mesh.get_aabb().size, Vector3.ONE * 0.001
		)


## A head of seed begins on the sheet where the blade ends.
func test_the_heads_of_seed_stay_whole() -> void:
	var mesh := _blades(false)
	var arrays := mesh.surface_get_arrays(0)
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	for i in uvs.size():
		uvs[i].x = 0.0234 if uvs[i].x < 0.01 else 0.12
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	var seeds := ArrayMesh.new()
	seeds.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var lighter := FescueBlades.lighten(seeds, "festuca_a_l0")
	assert_int(lighter.get_faces().size()).is_equal(seeds.get_faces().size())


func test_only_the_near_levels_of_fescue_change() -> void:
	var mesh := _blades(false)
	for title: String in ["festuca_a_l2", "erica_a_l0", "ginestrone_c_l1"]:
		assert_object(FescueBlades.lighten(mesh, title)).is_same(mesh)


func test_the_library_comes_out_of_the_import_lighter() -> void:
	var built: Node = auto_free((load(LIBRARY) as PackedScene).instantiate())
	for kind: String in ["festuca_a", "festuca_b", "festuca_c"]:
		for level in 2:
			var found := built.find_child("%s_l%d" % [kind, level], true, false) as MeshInstance3D
			@warning_ignore("integer_division")
			var now := found.mesh.get_faces().size() / 3
			var drawn: int = found.mesh.get_meta(ShorePlants.LeafTrim.DRAWN)
			assert_int(now).is_between(drawn / 2, drawn * 4 / 5)


## Twice the surface seen from the front, less that seen from behind.
func _area(faces: PackedVector3Array) -> float:
	var sum := 0.0
	for i in range(0, faces.size(), 3):
		sum += (faces[i + 1] - faces[i]).cross(faces[i + 2] - faces[i]).z
	return sum
