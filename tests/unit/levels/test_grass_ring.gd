## The cells of a grass ring are filled in slices, and nobody can tell.
extends GdUnitTestSuite

const DRESSING := "res://src/levels/hollow_plains/data/hollow_plains_dressing.json"


func test_a_cell_filled_in_slices_is_the_same_as_a_whole_one() -> void:
	var whole: Array[Vector2] = []
	var sliced: Array[Vector2] = []
	var one := _ring(_noting(whole))
	one._fill_next()
	var other := _ring(_noting(sliced))
	var slices := 0
	while other.cell_count() == 0:
		other._fill_next(Time.get_ticks_usec() + 20)
		slices += 1
	assert_int(slices).is_greater(1)
	assert_array(sliced).is_equal(whole)
	assert_int(other.patch_count()).is_equal(one.patch_count())


func test_a_cell_is_not_seen_until_it_is_full() -> void:
	var ring := _ring(_everywhere)
	assert_bool(ring._fill_next(1)).is_false()
	assert_int(ring.cell_count()).is_equal(0)
	assert_bool((ring.get_child(0) as Node3D).visible).is_false()
	ring._fill_next()
	assert_int(ring.cell_count()).is_equal(1)
	assert_bool((ring.get_child(0) as Node3D).visible).is_true()


func test_a_cell_left_behind_half_filled_is_used_again() -> void:
	var ring := _ring(_everywhere)
	ring.finish()
	var before := ring.cell_count()
	var holders := ring.get_child_count()
	ring.follow(Vector3(35.0, 0.0, -80.0))
	ring._fill_next(1)
	ring.follow(Vector3(-350.0, 0.0, 80.0))
	ring.finish()
	assert_int(ring.cell_count()).is_equal(before)
	assert_int(ring.get_child_count()).is_equal(holders)


## Grass everywhere, with a note of every point asked for.
func _noting(points: Array[Vector2]) -> Callable:
	return func(x: float, z: float) -> float:
		points.append(Vector2(x, z))
		return 1.0


func _ring(allowed: Callable) -> GrassRing:
	var rules := LandDressing.load_rules(DRESSING)
	var ring: GrassRing = auto_free(GrassRing.new())
	ring.setup(rules["grass_rings"][1], rules["patches"], _flat, allowed)
	ring.follow(Vector3.ZERO)
	return ring


func _flat(_x: float, _z: float) -> float:
	return 0.0


func _everywhere(_x: float, _z: float) -> float:
	return 1.0
