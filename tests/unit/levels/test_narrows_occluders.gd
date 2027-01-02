extends GdUnitTestSuite
## Which shapes of the harbour hide what stands behind them (harbour_occluders.gd).

const HarbourOccluders := preload("res://src/levels/narrows_porto/harbour_occluders.gd")


func _box(title: String, size: Vector3, holder: Node = self) -> MeshInstance3D:
	var drawn := MeshInstance3D.new()
	drawn.name = title
	drawn.mesh = BoxMesh.new()
	(drawn.mesh as BoxMesh).size = size
	holder.add_child(drawn)
	return auto_free(drawn)


## More railings than there is room for, each longer than the wall.
func test_a_full_wall_comes_before_a_longer_railing() -> void:
	var holder: Node3D = auto_free(Node3D.new())
	add_child(holder)
	var meshes: Array = []
	@warning_ignore("integer_division")
	for i in HarbourOccluders.ALL / 12 + 1:
		meshes.append(_box("Railing%d" % i, Vector3(30.0, 0.5, 0.1)))
	meshes.append(_box("Wall", Vector3(6.0, 4.0, 0.3)))
	var told := HarbourOccluders.add(holder, meshes)
	assert_int(told["triangoli"]).is_less_equal(HarbourOccluders.ALL)
	assert_int(told["lasciati_fuori"]).is_greater(0)
	assert_str(str(holder.get_child(0).name)).is_equal("Wall")


## Between small shapes there are gaps too narrow for the engine: what one saw there vanished.
func test_a_small_shape_hides_nothing() -> void:
	var holder: Node3D = auto_free(Node3D.new())
	add_child(holder)
	var told := HarbourOccluders.add(holder, [_box("Crate", Vector3(3.0, 3.0, 3.0))])
	assert_int(told["occlusori"]).is_equal(0)
	assert_int(told["lasciati_fuori"]).is_equal(1)


func test_what_a_shape_covers_is_its_widest_side() -> void:
	var wall := _box("Wall", Vector3(6.0, 4.0, 0.5))
	var shape := HarbourOccluders.simple(wall.mesh.get_faces(), HarbourOccluders.HEAVIEST)
	assert_float(HarbourOccluders.covered_by(shape, Transform3D.IDENTITY)).is_equal_approx(
		24.0, 0.01
	)
	var turned := Transform3D(Basis(Vector3.UP, PI / 2.0).scaled(Vector3.ONE * 2.0), Vector3.ONE)
	assert_float(HarbourOccluders.covered_by(shape, turned)).is_equal_approx(96.0, 0.01)


## The house of the crane turns: its roof would go on hiding where it was.
func test_what_stands_on_a_moving_body_hides_nothing() -> void:
	var holder: Node3D = auto_free(Node3D.new())
	add_child(holder)
	var house: AnimatableBody3D = auto_free(AnimatableBody3D.new())
	add_child(house)
	var meshes := [
		_box("Roof", Vector3(4.0, 4.0, 4.0), house), _box("Wall", Vector3(4.0, 4.0, 0.3))
	]
	assert_int(HarbourOccluders.add(holder, meshes)["occlusori"]).is_equal(1)
	assert_str(str(holder.get_child(0).name)).is_equal("Wall")
