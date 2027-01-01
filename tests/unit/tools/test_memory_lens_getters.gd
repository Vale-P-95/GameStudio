extends GdUnitTestSuite
## The lens must not load what it looks at: a model named by path (LazyScene) is read when
## somebody asks for it, and the lens asking would put in memory what the game does not show.

const MemoryLens := preload("res://tools/godot/memory_lens/memory_lens.gd")


class Shelf:
	extends Resource
	var asked := 0
	var kept: Resource = Gradient.new()
	var model: Resource:
		get:
			asked += 1
			return Curve.new()


func test_the_lens_reads_what_is_kept_and_asks_for_nothing() -> void:
	var shelf := Shelf.new()
	var found := MemoryLens.new()._children_of(shelf)
	assert_int(shelf.asked).is_equal(0)
	assert_str(str(found)).contains("Gradient")
	assert_str(str(found)).not_contains("Curve")
