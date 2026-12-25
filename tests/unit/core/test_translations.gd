extends GdUnitTestSuite
## Game texts that are read from data files and must have their Italian line in
## locale/it.po (the English text is the key, docs/tech/localizzazione.md).

const CREATURES_DIR := "res://src/resources/creatures"
const GATHERING := "res://src/levels/%s/data/%s_gathering.json"
const LANDS: Array[String] = ["stillmere", "cedar_deep", "hollow_plains"]

var _italian: Translation = load("res://locale/it.po")


func test_every_creature_page_text_has_italian() -> void:
	var missing: Array[String] = []
	for resource in DataRegistry.load_dir(CREATURES_DIR):
		var data := resource as CreatureData
		if data == null:
			continue
		var said: Array[String] = [data.page_as_found]
		for line in data.page_lines:
			said.append(line.text)
		if data.passage != null:
			said.append_array([data.passage.display_name, data.passage.description])
		_collect_missing(said, missing)
	assert_array(missing).is_empty()


func test_every_gathered_item_and_cobbler_piece_has_italian() -> void:
	var catalog := ItemCatalog.new()
	var said: Array[String] = []
	for land in LANDS:
		var text := FileAccess.get_file_as_string(GATHERING % [land, land])
		for row: Dictionary in (JSON.parse_string(text) as Dictionary)["points"]:
			var id := StringName(row["item"])
			var material := catalog.get_material(id)
			if material != null:
				said.append(material.display_name)
			else:
				said.append(catalog.get_consumable(id).display_name)
	for path in CobblerOrders.OFFERS:
		said.append((load(path) as WeaponPart).display_name)
	var missing: Array[String] = []
	_collect_missing(said, missing)
	assert_array(missing).is_empty()


func _collect_missing(said: Array[String], missing: Array[String]) -> void:
	for text in said:
		if text != "" and String(_italian.get_message(text)) == "" and not text in missing:
			missing.append(text)
