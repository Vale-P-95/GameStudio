extends GdUnitTestSuite

const GATHERING := "res://src/levels/stillmere/data/stillmere_gathering.json"
const PLAINS := "res://src/levels/hollow_plains/data/hollow_plains_gathering.json"
const TOOLS := "res://src/resources/tools/"

var _catalog: ItemCatalog
var _stores: Stores
var _belt: QuickToolBelt


func before_test() -> void:
	_catalog = ItemCatalog.new()
	_stores = Stores.new()
	var slots: Array[QuickToolData] = [_tool("bait"), _tool("bandage"), _tool("herbal_remedy")]
	_belt = QuickToolBelt.new(slots)
	_stores.stock_starter(_catalog)
	_belt.bind_stores(_stores, _catalog)


func test_starter_kit_is_given_once() -> void:
	assert_int(_belt.charges(0)).is_equal(2)
	assert_int(_belt.charges(1)).is_equal(3)
	assert_int(_belt.charges(2)).is_equal(0)
	_belt.spend(0)
	_stores.stock_starter(_catalog)
	assert_int(_belt.charges(0)).is_equal(1)


func test_charges_come_from_the_kit() -> void:
	assert_bool(_belt.spend(2)).is_false()
	_stores.add_material(&"herbs", 2)
	assert_bool(_stores.craft_consumable(_catalog.get_consumable(&"herbal_remedy"))).is_true()
	assert_bool(_belt.spend(2)).is_true()
	assert_int(_stores.kit.get(&"herbal_remedy", 0)).is_equal(0)
	_belt.refund(2)
	assert_int(_belt.charges(2)).is_equal(1)


func test_a_rest_restocks_free_items_but_not_crafted_ones() -> void:
	_belt.spend(0)
	_belt.spend(1)
	_belt.refill()
	assert_int(_belt.charges(1)).is_equal(3)
	assert_int(_belt.charges(0)).is_equal(1)


func test_changing_the_belt_does_not_restock() -> void:
	_belt.spend(1)
	_belt.equip(_belt.tools)
	assert_int(_belt.charges(1)).is_equal(2)


func test_the_plains_points_give_known_items() -> void:
	var gathering: Gathering = auto_free(Gathering.new())
	add_child(gathering)
	gathering.build(PLAINS, func(_x: float, _z: float) -> float: return 0.0, -INF, 2)
	assert_int(gathering.points.size()).is_greater(10)
	for point in gathering.points:
		var known: Resource = _catalog.get_material(point.item_id)
		if known == null:
			known = _catalog.get_consumable(point.item_id)
		assert_object(known).is_not_null()


func test_gathering_points_give_known_items_and_grow_back() -> void:
	var gathering: Gathering = auto_free(Gathering.new())
	add_child(gathering)
	gathering.build(GATHERING, func(_x: float, _z: float) -> float: return 4.0, -1.0, 2)
	assert_int(gathering.points.size()).is_greater(10)
	for point in gathering.points:
		assert_float(point.position.y).is_equal(4.0)
		var known: Resource = _catalog.get_material(point.item_id)
		if known == null:
			known = _catalog.get_consumable(point.item_id)
		assert_object(known).is_not_null()
	var first := gathering.points[0]
	assert_bool(gathering.collect(first, _stores, _catalog)).is_true()
	assert_bool(gathering.collect(first, _stores, _catalog)).is_false()
	assert_int(_stores.materials[first.item_id]).is_equal(first.count)
	gathering.regrow()
	assert_bool(first.taken).is_false()


func test_bench_makes_items_and_keeps_the_chosen_belt() -> void:
	var bench: BenchPanel = auto_free(BenchPanel.new())
	var tools: Array[QuickToolData] = [_tool("bait"), _tool("bandage"), _tool("smoke")]
	tools.append(_tool("herbal_remedy"))
	bench.setup(_stores, _catalog, _belt, tools)
	add_child(bench)
	assert_bool(bench.make(&"herbal_remedy")).is_false()
	_stores.add_material(&"herbs", 2)
	assert_bool(bench.make(&"herbal_remedy")).is_true()
	bench.cycle_slot(0)
	assert_str(String(_belt.tool_at(0).id)).is_equal("smoke")
	assert_str(String(_stores.belt_tools[0])).is_equal("smoke")
	bench.close()
	assert_bool(get_tree().paused).is_false()


func _tool(tool_name: String) -> QuickToolData:
	return load(TOOLS + tool_name + ".tres")
