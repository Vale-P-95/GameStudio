## The stones of the gorge and the long roots of the cedars throw the shadow of a lighter mesh, and
## that shadow keeps their shape and their place.
extends GdUnitTestSuite

const STONES := 6
## Triangles a stone may give the sun, at most.
const STONE_BUDGET := 700
## How much the box of the lighter mesh may differ (m).
const SAME_SHAPE := 0.12
const ROOTS := {
	"model": ["tree_cedar_root_a", "tree_cedar_root_b"],
	"atlas": "cedar",
	"each": 4,
	"from": 1.5,
	"length": 9.0,
	"scale": [0.8, 1.2],
	"lod_ends": [16, 44],
	"visible_to": 90,
}


func test_a_stone_throws_the_shadow_of_a_lighter_stone() -> void:
	for i in STONES:
		var stone := _mesh_in(GorgeWalls.DIR + "boulder_%d.glb" % i)
		var light := GorgeWalls.light_stone(stone)
		assert_int(_triangles(light)).is_between(100, STONE_BUDGET)
		assert_int(_triangles(light)).is_less(_triangles(stone) / 4)
		var gap := stone.get_aabb().size - light.get_aabb().size
		assert_float(gap.abs()[gap.abs().max_axis_index()]).is_less(SAME_SHAPE)


func test_the_roots_throw_the_shadow_of_their_second_level() -> void:
	var dressing: LandDressing = auto_free(LandDressing.new())
	dressing._height_source = func(_x: float, _z: float) -> float: return 0.0
	var part: MultiMeshInstance3D = auto_free(MultiMeshInstance3D.new())
	part.name = "cedars_0_0"
	var trees: Array[Transform3D] = [Transform3D.IDENTITY, Transform3D(Basis(), Vector3(12, 0, 3))]
	dressing._add_roots(part, trees, ROOTS)
	var found := 0
	for roots: MultiMeshInstance3D in dressing.find_children(
		"cedars_0_0_roots_*", "MultiMeshInstance3D", false, false
	):
		found += 1
		var caster := roots.get_node("Shadow") as MultiMeshInstance3D
		assert_int(roots.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		assert_int(caster.cast_shadow).is_equal(
			GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		)
		assert_int(caster.multimesh.instance_count).is_equal(roots.multimesh.instance_count)
		assert_int(_triangles(caster.multimesh.mesh)).is_less(_triangles(roots.multimesh.mesh) / 10)
		for i in caster.multimesh.instance_count:
			assert_vector(caster.multimesh.get_instance_transform(i).origin).is_equal_approx(
				roots.multimesh.get_instance_transform(i).origin, Vector3.ONE * 0.001
			)
	assert_int(found).is_greater(0)


func _triangles(mesh: Mesh) -> int:
	var total := 0
	for i in mesh.get_surface_count():
		total += (mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return total


func _mesh_in(path: String) -> Mesh:
	var scene: Node = auto_free((load(path) as PackedScene).instantiate())
	return (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
