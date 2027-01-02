## The shadow of a thing that changes its level is thrown once, if both levels throw the same.
extends GdUnitTestSuite

const BORDER := 20.0

var _land: Node3D
var _camera: Camera3D
var _blend: LevelBlend


func before_test() -> void:
	_land = auto_free(Node3D.new())
	add_child(_land)
	_camera = Camera3D.new()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_land.add_child(_camera)
	_camera.current = true


func test_a_shadow_of_the_same_shape_is_thrown_once_during_the_change() -> void:
	var levels := _pair()
	var shade := levels[1].duplicate() as MeshInstance3D
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	shade.visibility_range_begin = 0.0
	shade.visibility_range_end = BORDER
	_land.add_child(shade)
	await _walk_to(BORDER - 1.0)
	await _walk_to(BORDER + 1.5)
	assert_int(_blend._changing.size()).is_equal(1)
	var switch := _blend._changing[0]
	assert_array(switch.shaded).contains_exactly([levels[1]])
	_blend._go_on(LevelBlend.LARGE_SECONDS)
	assert_array(switch.shaded).is_empty()


func test_a_shadow_of_another_shape_passes_into_the_next() -> void:
	var levels := _pair()
	var shade := levels[0].duplicate() as MeshInstance3D
	shade.mesh = SphereMesh.new()
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_land.add_child(shade)
	await _walk_to(BORDER - 1.0)
	await _walk_to(BORDER + 1.5)
	assert_int(_blend._changing.size()).is_equal(1)
	assert_array(_blend._changing[0].shaded).is_empty()


func _level(begin: float, end: float, at := Vector3.ZERO) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = BoxMesh.new()
	node.position = at
	node.visibility_range_begin = begin
	node.visibility_range_end = end
	_land.add_child(node)
	return node


func _pair() -> Array[MeshInstance3D]:
	var levels: Array[MeshInstance3D] = [_level(0.0, BORDER), _level(BORDER, 60.0)]
	levels[1].set_meta(DrawDistance.DONE, true)
	_camera.position.z = 5.0
	_blend = LevelBlend.new()
	_land.add_child(_blend)
	return levels


## In steps shorter than a cut.
func _walk_to(gap: float) -> void:
	while not is_equal_approx(_camera.position.z, gap):
		_camera.position.z = move_toward(_camera.position.z, gap, 4.0)
		await await_idle_frame()
