## Leaves and bark share one node: each value they take from it needs a place of its own.
extends GdUnitTestSuite

const SHADERS := [
	"res://assets/art/shaders/storybook_leaves.gdshader",
	"res://assets/art/shaders/storybook_bark.gdshader",
]
const FADE := "res://assets/art/shaders/far_fade.gdshaderinc"


## The engine numbers from 0, shader by shader, the values without `instance_index`: two names
## with one number write over each other without a warning.
func test_leaves_and_bark_do_not_write_over_each_other() -> void:
	var taken: Dictionary[int, String] = {}
	var find := RegEx.create_from_string("instance uniform \\w+ (\\w+)([^;=]*)")
	var slot := RegEx.create_from_string("instance_index\\((\\d+)\\)")
	for path: String in SHADERS + [FADE]:
		var next := 0
		for found in find.search_all(FileAccess.get_file_as_string(path)):
			var fixed := slot.search(found.get_string(2))
			var place := next
			if fixed != null:
				place = int(fixed.get_string(1))
			else:
				next += 1
			(
				assert_bool(taken.has(place))
				. override_failure_message(
					"%s and %s share place %d" % [found.get_string(1), taken.get(place), place]
				)
				. is_false()
			)
			taken[place] = found.get_string(1)
	assert_int(taken.size()).is_equal(3)
