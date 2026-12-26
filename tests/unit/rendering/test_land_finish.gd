extends GdUnitTestSuite
## LandFinish: the shade of the sky comes and goes with the quality of the picture, and leaves the
## compositor as it found it.

var _sky: WorldEnvironment
var _finish: LandFinish
var _terrain: Terrain3D


func before_test() -> void:
	_sky = auto_free(WorldEnvironment.new())
	_sky.environment = Environment.new()
	_terrain = auto_free(Terrain3D.new())
	_terrain.material = Terrain3DMaterial.new()
	_finish = auto_free(LandFinish.new())
	add_child(_finish)


func _shades() -> int:
	if _sky.compositor == null:
		return 0
	return (
		_sky
		. compositor
		. compositor_effects
		. filter(func(one: CompositorEffect) -> bool: return one is SkyShade)
		. size()
	)


func test_high_quality_starts_with_it() -> void:
	_finish.setup(_sky, _terrain, true)
	assert_bool(_finish.is_shown()).is_true()
	assert_int(_shades()).is_equal(1)


func test_low_quality_starts_without() -> void:
	_finish.setup(_sky, _terrain, false)
	assert_bool(_finish.is_shown()).is_false()
	assert_int(_shades()).is_equal(0)


func test_it_follows_the_quality_and_never_doubles() -> void:
	_finish.setup(_sky, _terrain, true)
	_finish.set_shown(true)
	assert_int(_shades()).is_equal(1)
	_finish.set_shown(false)
	assert_int(_shades()).is_equal(0)
	_finish.set_shown(true)
	assert_int(_shades()).is_equal(1)
