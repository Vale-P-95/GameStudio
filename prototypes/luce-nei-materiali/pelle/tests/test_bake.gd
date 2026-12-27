# PROTOTYPE - NOT FOR PRODUCTION
## Numeric proof of the bake: godot --headless --path . -s tests/test_bake.gd   (exit code 0 = good)
extends SceneTree

const RED := 1.05

var _bad := 0


func _init() -> void:
	_sphere(10.0)
	_sphere(25.0)
	for depth: float in [1.0, 3.0, 6.0]:
		_sheet(depth, false)
	_sheet(3.0, true)
	quit(1 if _bad > 0 else 0)


func _check(what: String, got: float, wanted: float, slack: float) -> void:
	var good := absf(got - wanted) <= slack
	print("%s %s: %.4f, expected %.4f +- %.4f" % ["ok  " if good else "FAIL", what, got, wanted, slack])
	if not good:
		_bad += 1


func _work(arrays: Array) -> SkinBake:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var work := SkinBake.new()
	work.red_length = RED
	work.unit = 1.0
	work.gather(mesh, PackedInt32Array([0]), PackedInt32Array())
	work.run()
	return work


## The bend of a ball is one over its radius.
func _sphere(radius: float) -> void:
	var ball := SphereMesh.new()
	ball.radius = radius
	ball.height = radius * 2.0
	ball.radial_segments = 64
	ball.rings = 32
	var work := _work(ball.get_mesh_arrays())
	var sum := 0.0
	for i in work.curvature.size():
		sum += work.curvature[i]
	_check("bend of a ball of %.0f mm" % radius, sum / work.curvature.size(), 1.0 / radius, 0.06 / radius)


## A wide slab lets through what Burley's formula says. When the two faces hang from different bones
## the depth is not trusted and nothing goes through.
func _sheet(depth: float, joint: bool) -> void:
	var box := BoxMesh.new()
	box.size = Vector3(80.0, 80.0, depth)
	box.subdivide_width = 26
	box.subdivide_height = 26
	var arrays := box.get_mesh_arrays()
	if joint:
		var bones := PackedInt32Array()
		var weights := PackedFloat32Array()
		for p: Vector3 in arrays[Mesh.ARRAY_VERTEX]:
			bones.append_array([0 if p.z > 0.0 else 1, 0, 0, 0])
			weights.append_array([1.0, 0.0, 0.0, 0.0])
		arrays[Mesh.ARRAY_BONES] = bones
		arrays[Mesh.ARRAY_WEIGHTS] = weights
	var work := _work(arrays)
	var far := work._gather_far()
	var sum := 0.0
	var tilt := 0.0
	var count := 0
	for i in work._at.size():
		var p := work._at[i]
		if absf(p.x) < 15.0 and absf(p.y) < 15.0 and absf(work._out[i].z) > 0.9:
			sum += far[i].length()
			tilt += -far[i].normalized().dot(work._out[i])
			count += 1
	var wanted := 0.0 if joint else SkinBake.slab(depth / RED)
	_check("light through %.0f mm%s" % [depth, " across a joint" if joint else ""], sum / count, wanted, 0.08 * wanted + 1e-4)
	if not joint:
		_check("  it comes in from straight behind", tilt / count, 1.0, 0.02)
