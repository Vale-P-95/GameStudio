## The creatures: is each one whole, does it stand on the ground, does it see Wren, reach her,
## strike her and let itself be calmed, and is it where the land wants it.
##
## `run_bench` tries every creature alone on flat empty ground: call it with no land open.
## `run_land` looks at those of an open land, before the playtester takes them away.
## Only measures: how a creature looks and feels stays for the eye.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const Bench := preload("res://tools/godot/playtester/creature_bench.gd")
const LandWatch := preload("res://tools/godot/playtester/creature_land.gd")

const SCENES := "res://src/gameplay/creatures"
const DATA := "res://src/resources/creatures"

var _tree: SceneTree
var _book: FindingBook


func _init(tree: SceneTree, book: FindingBook) -> void:
	_tree = tree
	_book = book


## Tries every creature, or with `only` just those ids. Returns the measures, by creature.
func run_bench(only: PackedStringArray = []) -> Dictionary:
	return await Bench.new(_tree, _book).run(creature_scenes(), creature_data(), only)


## Looks at every creature of `world`, one minute of play each, with nobody near.
func run_land(world: StillmereWorld) -> Dictionary:
	return await LandWatch.new(_tree, _book).run(world)


## The scene of every creature by id; empty for the squonk, which builds itself.
static func creature_scenes() -> Dictionary[String, String]:
	var out: Dictionary[String, String] = {}
	for folder in DirAccess.get_directories_at(SCENES):
		for file in ResourceLoader.list_directory(SCENES.path_join(folder)):
			if file == folder + ".tscn":
				out[folder] = SCENES.path_join(folder).path_join(file)
	if ResourceLoader.exists(SCENES + "/squonk/squonk.gd"):
		out["squonk"] = ""
	return out


## The CreatureData of every creature that has one, by id.
static func creature_data() -> Dictionary[String, CreatureData]:
	var out: Dictionary[String, CreatureData] = {}
	for file in ResourceLoader.list_directory(DATA):
		if file.ends_with(".tres"):
			var data := load(DATA.path_join(file)) as CreatureData
			if data != null:
				out[file.get_basename()] = data
	return out
