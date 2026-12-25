extends GdUnitTestSuite
## The places of the lands that do something for Wren (design/mechanics/luoghi-con-funzione.md):
## prices, exchanges, the lookout, the fishing holes and the data of every land.

const FILES: Array[String] = [
	"res://src/levels/scrivenhold/data/scrivenhold_services.json",
	"res://src/levels/floe/data/floe_services.json",
]
const DESIGN := "res://design/mechanics/data/armi-oggetti.json"

var _catalog: ItemCatalog


func before() -> void:
	_catalog = ItemCatalog.new()


func _read(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))


func test_prices_are_those_of_the_design() -> void:
	var economy: Dictionary = _read(DESIGN)["economy"]
	var prices: Dictionary = ServiceOffers.data()["prices"]
	for id: String in prices:
		var key := id if economy["prices"].has(id) else "material_" + id
		assert_float(prices[id]).override_failure_message(id).is_equal(economy["prices"][key])
	var ratio := 1.0 / float(ServiceOffers.data()["sell_pieces"])
	assert_float(ratio).is_equal_approx(economy["sell_ratio"], 0.001)


func test_every_row_names_things_that_exist() -> void:
	for path in FILES:
		var data := _read(path)
		for row: Dictionary in data.get("counters", []):
			for id: String in row.get("buy", []):
				assert_bool(_exists(id)).override_failure_message(id).is_true()
				assert_int(ServiceOffers.price_of(StringName(id))).is_greater(0)
			for recipe: Dictionary in row.get("make", []):
				assert_bool(_exists(recipe["item"])).is_true()
				for id: String in recipe["cost"]:
					assert_bool(_exists(id)).override_failure_message(id).is_true()
		for row: Dictionary in data.get("fishing", []):
			assert_bool(_exists(row["item"])).is_true()


func test_every_line_is_translated() -> void:
	for path in FILES:
		var text := FileAccess.get_file_as_string(path)
		var finder := RegEx.create_from_string("UI\\.[A-Z_.]+")
		for found in finder.search_all(text):
			var key := found.get_string()
			for language: String in ["en", "it"]:
				var po := FileAccess.get_file_as_string("res://locale/%s.po" % language)
				assert_bool(po.contains('msgid "%s"' % key)).override_failure_message(key).is_true()


func _exists(id: String) -> bool:
	var named := StringName(id)
	return _catalog.get_material(named) != null or _catalog.get_consumable(named) != null


func test_buying_takes_the_coins_or_nothing() -> void:
	var stores := Stores.new()
	stores.add_coins(5)
	var offers := ServiceOffers.of_counter({"buy": ["common_ink"]}, stores)
	assert_bool(ServiceOffers.take(offers[0], stores, _catalog)).is_true()
	assert_int(stores.coins).is_equal(1)
	assert_int(stores.materials[&"common_ink"]).is_equal(1)
	assert_bool(ServiceOffers.take(offers[0], stores, _catalog)).is_false()
	assert_int(stores.coins).is_equal(1)


func test_four_pieces_sell_for_the_price_of_one() -> void:
	var stores := Stores.new()
	stores.add_material(&"ox_horn", 5)
	stores.add_material(&"reed", 9)
	var offers := ServiceOffers.of_counter({"sell": true}, stores)
	assert_int(offers.size()).is_equal(1)
	assert_bool(ServiceOffers.take(offers[0], stores, _catalog)).is_true()
	assert_int(stores.coins).is_equal(8)
	assert_int(stores.materials[&"ox_horn"]).is_equal(1)
	assert_bool(ServiceOffers.can_take(offers[0], stores)).is_false()


func test_nothing_bought_can_be_sold_at_a_gain() -> void:
	var stores := Stores.new()
	var lot := int(ServiceOffers.data()["sell_pieces"])
	for id: String in ServiceOffers.data()["prices"]:
		if _catalog.get_material(StringName(id)) == null:
			continue
		stores.add_material(StringName(id), lot)
	for offer in ServiceOffers.of_counter({"sell": true}, stores):
		assert_int(offer.coins).is_less(ServiceOffers.price_of(offer.item) * offer.count)


func test_the_foundry_makes_a_batch() -> void:
	var row: Dictionary = {}
	for counter: Dictionary in _read(FILES[0])["counters"]:
		if counter.has("make"):
			row = counter
	var stores := Stores.new()
	var offers := ServiceOffers.of_counter(row, stores)
	assert_bool(ServiceOffers.take(offers[0], stores, _catalog)).is_false()
	for id in offers[0].cost:
		stores.add_material(id, offers[0].cost[id])
	assert_bool(ServiceOffers.take(offers[0], stores, _catalog)).is_true()
	var item := offers[0].item
	assert_int(stores.kit.get(item, 0) + stores.spares.get(item, 0)).is_equal(offers[0].count)


func test_the_lookout_writes_only_from_the_top() -> void:
	var lookout := Lookout.new()
	lookout.knowledge = MapKnowledge.new()
	lookout.shows = [&"a", &"b"]
	lookout.position = Vector3(0, 15, 0)
	add_child(auto_free(lookout))
	assert_bool(lookout.look_from(Vector3(0, 3, 0))).is_false()
	assert_bool(lookout.look_from(Vector3(30, 16, 0))).is_false()
	assert_bool(lookout.look_from(Vector3(5, 15.2, 0))).is_true()
	assert_bool(lookout.knowledge.is_known(&"b")).is_true()
	assert_bool(lookout.look_from(Vector3(5, 15.2, 0))).is_false()


func test_what_the_lookout_shows_is_on_the_map() -> void:
	var data := _read(FILES[0])
	var marks: Array = data["marks"].map(func(row: Dictionary) -> String: return row["id"])
	for lookout: Dictionary in data["lookouts"]:
		assert_array(marks).contains(lookout["shows"])


func test_a_fishing_hole_gives_again_after_a_rest() -> void:
	var state := MachineState.new()
	var stores := Stores.new()
	var row := {"id": "test_hole", "item": "dried_food", "count": 1}
	var hole := FishingHole.create(row, state, stores)
	add_child(auto_free(hole))
	assert_bool(hole.pull()).is_true()
	assert_bool(hole.pull()).is_false()
	state.rested([hole.key])
	assert_bool(hole.pull()).is_true()
	assert_int(stores.materials[&"dried_food"]).is_equal(2)


func test_the_hoist_goes_up_and_can_be_sent_for() -> void:
	var state := MachineState.new()
	var hoist := Machine.create("hold_arch_bookhoist", "test_hoist", state, Stores.new())
	add_child(auto_free(hoist))
	hoist.set_physics_process(false)
	var low := hoist.get_node("Call0") as Station
	var high := hoist.get_node("Call1") as Station
	assert_bool(low.visible).is_false()
	assert_bool(high.visible).is_true()
	assert_bool(hoist.use()).is_true()
	assert_bool(low.visible).is_true()
	for i in 80:
		hoist.advance(0.1)
	var platform := hoist.find_child("platform", true, false) as Node3D
	assert_float(platform.position.y).is_equal_approx(4.8, 0.01)
	assert_bool(hoist.moving()).is_false()
