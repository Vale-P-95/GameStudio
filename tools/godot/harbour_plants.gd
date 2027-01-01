## Writes how every plant of the harbour stands on the ground (PlantedGround), as JSON.
##
##   godot --headless --path . res://tools/godot/harbour_plants.tscn -- <file.json> [<map folder>]
## With a folder it also writes the ground seen from above, one value every STEP metres: terreno.bin
## (height, height of the second surface under it, number of the surface) and terreno.json.
extends Node

## By path: tools/ has a .gdignore, so its class names are unknown to the game.
const PlantedGround := preload("res://tools/godot/planted_ground.gd")
const LEVEL := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
const STEP := 0.1
## The stretch of the harbour where plants grow (x, z, width, depth).
const STRETCH := Rect2(-38, -92, 130, 100)
const SKY := 70.0
const NOWHERE := -99.0


func _ready() -> void:
	var level: NarrowsPorto = (load(LEVEL) as PackedScene).instantiate()
	level.with_player = false
	add_child(level)
	var ground := PlantedGround.new()
	ground.take(level)
	for i in 3:
		await get_tree().physics_frame
	var lines: Array[Dictionary] = []
	for plants: ShorePlants in level.find_children("*", "ShorePlants", true, false):
		if PlantedGround.is_rock(plants):
			continue
		for line in ground.measure(plants):
			var at: Vector3 = line["at"]
			line["at"] = [at.x, at.y, at.z]
			line["file"] = plants.planting.resource_path
			line["drops"] = Array(line["drops"]).map(
				func(d: float) -> float: return snappedf(d, 0.01)
			)
			lines.append(line)
	var file := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	file.store_string(JSON.stringify(lines))
	print("piante misurate: ", lines.size())
	if OS.get_cmdline_user_args().size() > 1:
		_map(ground, OS.get_cmdline_user_args()[1])
	get_tree().quit()


func _map(ground: PlantedGround, folder: String) -> void:
	var names: Array[String] = [""]
	var values: PackedFloat32Array = []
	var wide := roundi(STRETCH.size.x / STEP)
	var deep := roundi(STRETCH.size.y / STEP)
	for j in deep:
		for i in wide:
			var at := Vector3(STRETCH.position.x + i * STEP, 0.0, STRETCH.position.y + j * STEP)
			var top := ground.under(at, SKY)
			if top.is_empty():
				values.append_array([NOWHERE, NOWHERE, 0.0])
				continue
			if not names.has(top["name"]):
				names.append(top["name"])
			at.y = top["y"]
			var next := ground.under(at, -0.02)
			values.append_array([top["y"], next.get("y", NOWHERE), float(names.find(top["name"]))])
	var file := FileAccess.open(folder.path_join("terreno.bin"), FileAccess.WRITE)
	file.store_buffer(values.to_byte_array())
	file = FileAccess.open(folder.path_join("terreno.json"), FileAccess.WRITE)
	var about := {"x": STRETCH.position.x, "z": STRETCH.position.y, "step": STEP}
	about.merge({"wide": wide, "deep": deep, "names": names})
	file.store_string(JSON.stringify(about))
