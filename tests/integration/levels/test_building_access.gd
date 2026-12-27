extends GdUnitTestSuite
## People could use the buildings of every land: each ladder stands on something and leads
## somewhere, nothing blocks a door, no plank lets Wren through. What is meant to be so is in
## `tools/godot/access_audit/eccezioni.json` with its reason; the README there says how to fix or
## explain a finding.

const Access := preload("res://tools/godot/access_audit/access_audit.gd")
const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "floe", "narrows", "scrivenhold"
]


# gdlint:ignore = unused-argument
func test_the_buildings_can_be_used(land: String, test_parameters := _lands()) -> void:
	var world: Node3D = auto_free(
		(load("res://src/levels/%s/%s_world.tscn" % [land, land]) as PackedScene).instantiate()
	)
	add_child(world)
	await await_idle_frame()
	var audit := Access.new(world)
	assert_int(audit.pieces.size()).is_greater(100)
	audit.prepare()
	audit.stage_floors()
	for i in 3:
		await get_tree().physics_frame
	audit.run()
	audit.check_floors()
	var left := Access.unexplained(land, audit.findings)
	assert_array(left.map(Access.line)).is_empty()
	assert_array(Access.unused(land, audit.findings)).is_empty()


## The table of the ladders is read from the models: a changed model needs a new table.
func test_the_ladders_are_those_of_the_models() -> void:
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Access.LADDERS))
	var stale: Array[String] = []
	for piece: String in table:
		if FileAccess.get_sha256("res://" + String(table[piece]["file"])) != table[piece]["sha"]:
			stale.append(piece)
	(
		assert_array(stale)
		. override_failure_message(
			"Run python3 tools/audit/find_ladders.py: these models changed: %s" % [stale]
		)
		. is_empty()
	)


func _lands() -> Array:
	return LANDS.map(func(land: String) -> Array: return [land])
