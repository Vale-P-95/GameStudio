## Every tree, bush and tuft of the harbour in zones stands on what is drawn under it: digging or
## reshaping the ground after the sowing leaves them in the air (31/12/2026, E-296).
## If it fails: tools/blender/narrows_porto_verde/riappoggia.py puts them back.
extends GdUnitTestSuite

## By path: tools/ has a .gdignore, so its class names are unknown to the game.
const PlantedGround := preload("res://tools/godot/planted_ground.gd")
## Loaded in `before`, not preloaded: its meshes weigh gigabytes and must go away with the test.
const LEVEL := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
## Empty space allowed under the foot of a plant (m).
const LOOSE := 0.1
## Share of the foot of a tree that may hang past the edge of its ground, and by how much (m).
const HANGING := 0.25
const FALL := 1.0
const TREES: Array[String] = ["pino", "gomena", "leccio", "corbezzolo"]
## They grow sideways from the cracks of a wall: what is under them says nothing.
const ON_A_WALL: Array[String] = ["WallPlants", "CrackPlants", "Pennyworts"]
const SHOWN := 12

var _lines: Array[Dictionary] = []


func before() -> void:
	var level: NarrowsPorto = (load(LEVEL) as PackedScene).instantiate()
	level.with_player = false
	add_child(level)
	var ground := PlantedGround.new()
	var groups: Array[ShorePlants] = []
	var spots: PackedVector3Array = []
	for plants: ShorePlants in level.find_children("*", "ShorePlants", true, false):
		if not PlantedGround.is_rock(plants) and not ON_A_WALL.has(String(plants.name)):
			groups.append(plants)
			spots.append_array(ground.spots_of(plants))
	ground.take(level, spots)
	for i in 3:
		await get_tree().physics_frame
	for plants in groups:
		_lines.append_array(ground.measure(plants))
	level.free()


func test_no_plant_hangs_in_the_air() -> void:
	assert_int(_lines.size()).is_greater(1000)
	var loose := _lines.filter(func(line: Dictionary) -> bool: return line["gap"] > LOOSE)
	assert_int(loose.size()).override_failure_message(_told(loose)).is_equal(0)


func test_no_tree_leans_out_of_its_ground() -> void:
	var trees := _lines.filter(
		func(line: Dictionary) -> bool: return TREES.has(String(line["kind"]).get_slice("_", 0))
	)
	assert_int(trees.size()).is_greater(0)
	var out := trees.filter(
		func(line: Dictionary) -> bool:
			var drops: PackedFloat32Array = line["drops"]
			var past := Array(drops).filter(func(drop: float) -> bool: return drop > FALL)
			return past.size() > drops.size() * HANGING
	)
	assert_int(out.size()).override_failure_message(_told(out)).is_equal(0)


func _told(lines: Array) -> String:
	var words: PackedStringArray = ["%d piante fuori posto" % lines.size()]
	for line: Dictionary in lines.slice(0, SHOWN):
		words.append("%s %s %s: %.2f m" % [line["group"], line["kind"], line["at"], line["gap"]])
	return "\n".join(words)
