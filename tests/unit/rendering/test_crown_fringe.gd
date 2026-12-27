extends GdUnitTestSuite
## The tall cedars hang boughs under the edge of the crown, so the bole does not stop on a line.

const FOLDER := "res://assets/art/3d/environments/trees/"
const TALL: Array[String] = [
	"tree_cedar_column_a", "tree_cedar_column_b", "tree_cedar_giant_a", "tree_cedar_giant_b"
]
const LEVELS := 3
## What a level may hang more than it has (share of the triangles of its leaves).
const DEAREST := 0.6


func test_every_level_hangs_boughs_under_the_crown() -> void:
	for model in TALL:
		for level in LEVELS:
			var told := _told("%s%s_LOD%d.glb" % [FOLDER, model, level])
			var extras: Dictionary = told["asset"].get("extras", {})
			(
				assert_bool(extras.has("crown_fringe"))
				. override_failure_message("%s_LOD%d: run crown_fringe.py" % [model, level])
				. is_true()
			)
			if not extras.has("crown_fringe"):
				continue
			var leaves: Dictionary = told["meshes"][0]["primitives"][1]
			var now := int(told["accessors"][int(leaves["indices"])]["count"]) / 3.0
			var before := float(extras["crown_fringe"][1])
			assert_float(now).is_between(before + 1.0, before * (1.0 + DEAREST))


## The header of a .glb, read without the engine importing it.
func _told(path: String) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	file.seek(12)
	var size := file.get_32()
	file.seek(20)
	return JSON.parse_string(file.get_buffer(size).get_string_from_utf8())
