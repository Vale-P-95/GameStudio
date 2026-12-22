## Loads the materials and consumables by id. Plain object, like DataRegistry,
## so tests can build one over fixture folders.
class_name ItemCatalog
extends RefCounted

const MATERIALS_DIR := "res://src/resources/materials"
const CONSUMABLES_DIR := "res://src/resources/consumables"

var _materials: Dictionary[StringName, MaterialData] = {}
var _consumables: Dictionary[StringName, ConsumableData] = {}


func _init(
	materials_dir: String = MATERIALS_DIR, consumables_dir: String = CONSUMABLES_DIR
) -> void:
	for res in DataRegistry.load_dir(materials_dir):
		if res is MaterialData:
			var material: MaterialData = res
			_materials[material.id] = material
	for res in DataRegistry.load_dir(consumables_dir):
		if res is ConsumableData:
			var consumable: ConsumableData = res
			_consumables[consumable.id] = consumable


func get_material(id: StringName) -> MaterialData:
	return _materials.get(id)


func get_consumable(id: StringName) -> ConsumableData:
	return _consumables.get(id)


func materials() -> Array[MaterialData]:
	var out: Array[MaterialData] = []
	out.assign(_materials.values())
	return out


func consumables() -> Array[ConsumableData]:
	var out: Array[ConsumableData] = []
	out.assign(_consumables.values())
	return out
