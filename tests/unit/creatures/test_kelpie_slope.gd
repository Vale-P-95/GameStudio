## The kelpie on a slope: the node stays level, because the footing leans the trunk, and what
## sits on its back follows the land.
extends GdUnitTestSuite

const STEEP := 0.2


func test_slope_leans_the_back_and_not_the_node() -> void:
	# Arrange: the land falls away in front of it.
	var kelpie: Kelpie = auto_free(Kelpie.new())
	auto_free(kelpie._footing)
	kelpie.ground = func(_x: float, z: float) -> float: return -STEEP * z

	# Act
	for i in 120:
		kelpie._settle(1.0 / 60.0)

	# Assert
	assert_float(kelpie.rotation.x).is_equal(0.0)
	assert_float(kelpie._lean).is_equal_approx(atan(STEEP), 0.01)
