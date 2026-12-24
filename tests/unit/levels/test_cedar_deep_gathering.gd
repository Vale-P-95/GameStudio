extends GdUnitTestSuite

const GATHERING := "res://src/levels/cedar_deep/data/cedar_deep_gathering.json"
## The two hamlets where the points stand: centre [x, z] by item.
const HAMLETS := {&"honey": Vector2(-115.0, 388.0), &"dried_food": Vector2(68.0, 440.0)}
const HAMLET_RADIUS := 14.0

var _catalog: ItemCatalog
var _stores: Stores
var _gathering: Gathering


func before_test() -> void:
	_catalog = ItemCatalog.new()
	_stores = Stores.new()
	_gathering = auto_free(Gathering.new())
	add_child(_gathering)
	_gathering.build(GATHERING, func(_x: float, _z: float) -> float: return 7.0, -INF, 2)


func test_the_land_declares_its_gathering_list() -> void:
	var world: CedarDeepWorld = auto_free(CedarDeepWorld.new())
	assert_str(world.gathering_path).is_equal(GATHERING)


func test_points_give_honey_and_food_at_their_hamlets() -> void:
	var seen := {}
	for point in _gathering.points:
		# The charcoal burners and the herbalist share the list: not this test's points.
		if not HAMLETS.has(point.item_id):
			continue
		var at := Vector2(point.position.x, point.position.z)
		assert_float(at.distance_to(HAMLETS[point.item_id])).is_less(HAMLET_RADIUS)
		assert_float(point.position.y).is_equal(7.0)
		assert_object(_catalog.get_material(point.item_id)).is_not_null()
		assert_bool(ResourceLoader.exists(GatherPoint.MODELS % point.item_id)).is_true()
		seen[point.item_id] = true
	assert_int(seen.size()).is_equal(HAMLETS.size())


func test_picked_points_fill_the_stores_once_and_grow_back() -> void:
	var expected := {}
	for point in _gathering.points:
		assert_bool(_gathering.collect(point, _stores, _catalog)).is_true()
		assert_bool(_gathering.collect(point, _stores, _catalog)).is_false()
		expected[point.item_id] = int(expected.get(point.item_id, 0)) + point.count
	for item: StringName in expected:
		assert_int(_stores.materials[item]).is_equal(expected[item])
	_gathering.regrow()
	for point in _gathering.points:
		assert_bool(point.taken).is_false()
