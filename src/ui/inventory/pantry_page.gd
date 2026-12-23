## The notebook's Bench tab (D-057): the pantry and the weapon rack, to read.
## Making and mounting happen at the bench itself, at a rest.
class_name PantryPage
extends VBoxContainer

const PART := "res://src/resources/weapons/parts/%s.tres"

var _stores: Stores
var _catalog: ItemCatalog


func setup(stores: Stores, catalog: ItemCatalog) -> void:
	_stores = stores
	_catalog = catalog


func _ready() -> void:
	add_theme_constant_override("separation", 4)
	_heading(tr("UI.NOTEBOOK.PANTRY"))
	var grid := _grid()
	for material in _catalog.materials():
		var count: int = _stores.materials.get(material.id, 0)
		if count > 0:
			grid.add_child(UiKit.label("%s  × %d" % [tr(material.display_name), count], 28))
	if grid.get_child_count() == 0:
		grid.add_child(UiKit.label(tr("UI.NOTEBOOK.NOTHING"), 28))
	_heading(tr("UI.NOTEBOOK.RACK"))
	var rack := _grid()
	for part in _stores.parts:
		var label := String(part.part_id).capitalize()
		if ResourceLoader.exists(PART % part.part_id):
			label = tr((load(PART % part.part_id) as WeaponPart).display_name)
		rack.add_child(UiKit.label("%s  %d" % [label, part.grade], 28))
	if rack.get_child_count() == 0:
		rack.add_child(UiKit.label(tr("UI.NOTEBOOK.NOTHING"), 28))


func _heading(text: String) -> void:
	add_child(UiKit.label(text, 34, UiKit.title_font()))


func _grid() -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", roundi(UiKit.px(48)))
	add_child(grid)
	return grid
