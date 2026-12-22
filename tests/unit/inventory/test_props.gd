extends GdUnitTestSuite

var _state: PropState
var _stores: Stores
var _handler: PropHandler
var _player: Player
var _room: Node3D


func before_test() -> void:
	_state = PropState.new()
	_stores = Stores.new()
	_player = auto_free(load("res://src/gameplay/player/player.tscn").instantiate())
	_player.read_device_input = false
	add_child(_player)
	_handler = auto_free(PropHandler.new())
	_handler.setup(_player, _stores, _state, ItemCatalog.new())
	add_child(_handler)
	_room = auto_free(Node3D.new())
	_room.name = "inn"
	add_child(_room)


func test_taking_a_prop_fills_the_stores_and_it_stays_gone() -> void:
	var herbs := _prop("Herbs_1", "take", &"herbs", 2)
	_handler.register(herbs)
	_handler.take(herbs)
	assert_int(_stores.materials.get(&"herbs", 0)).is_equal(2)
	var again := PropState.new()
	again.load_state(JSON.parse_string(JSON.stringify(_state.save_state())))
	assert_bool(again.taken.has("inn/Herbs_1")).is_true()


func test_coins_go_to_the_purse() -> void:
	var coins := _prop("Coins_1", "take", &"coin", 5)
	_handler.register(coins)
	_handler.take(coins)
	assert_int(_stores.coins).is_equal(5)


func test_a_moved_prop_is_found_where_it_was_left() -> void:
	var jug := _prop("Jug_1", "move")
	jug.position = Vector3(1.0, 0.5, -2.0)
	_state.keep_place(jug)
	var loaded := PropState.new()
	loaded.load_state(JSON.parse_string(JSON.stringify(_state.save_state())))
	jug.position = Vector3.ZERO
	assert_bool(loaded.apply(jug)).is_true()
	assert_vector(jug.position).is_equal_approx(Vector3(1.0, 0.5, -2.0), Vector3.ONE * 0.001)


func test_lifting_and_putting_down() -> void:
	var jug := _prop("Jug_2", "move")
	jug.collision_layer = 32
	_handler.register(jug)
	_handler.lift(jug)
	assert_int(_handler.mode).is_equal(PropHandler.Mode.HOLDING)
	assert_int(jug.collision_layer).is_equal(0)
	_handler.put_down()
	assert_int(jug.collision_layer).is_equal(32)
	assert_bool(jug.freeze).is_false()


func _prop(prop_name: String, action: String, id := &"", amount := 1) -> RigidBody3D:
	var body := RigidBody3D.new()
	body.name = prop_name
	body.freeze = true
	body.set_meta(&"action", action)
	body.set_meta(&"item_id", String(id))
	body.set_meta(&"amount", amount)
	_room.add_child(body, true)
	return auto_free(body)
