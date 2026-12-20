extends GdUnitTestSuite

var _caster: PassageCaster
var _flow: FlowComponent
var _health: HealthComponent


func before_test() -> void:
	GameSession.bestiary.load_state({})
	_flow = auto_free(FlowComponent.new())
	_health = auto_free(HealthComponent.new())
	_health.max_health = 100.0
	var origin: Node3D = auto_free(Node3D.new())
	add_child(_flow)
	add_child(_health)
	add_child(origin)
	_health.reset()
	_caster = auto_free(PassageCaster.new())
	_caster.flow = _flow
	_caster.health = _health
	_caster.origin_node = origin
	add_child(_caster)


func test_no_technique_no_cast() -> void:
	assert_bool(_caster.try_cast()).is_false()


func test_granted_passage_fills_the_technique_slot() -> void:
	Events.passage_granted.emit(&"bellow")
	assert_object(_caster.technique).is_not_null()
	assert_str(String(_caster.technique.id)).is_equal("bellow")


func test_flow_pays_first() -> void:
	_caster.technique = GameSession.data.get_passage(&"bellow")
	_flow.add(100.0)
	assert_bool(_caster.try_cast()).is_true()
	assert_float(_flow.current).is_equal(100.0 - _caster.technique.flow_cost)
	assert_float(_health.current).is_equal(100.0)


func test_ink_pays_what_flow_cannot() -> void:
	_caster.technique = GameSession.data.get_passage(&"bellow")
	_flow.add(10.0)
	assert_float(_caster.ink_cost()).is_equal(_caster.technique.flow_cost - 10.0)
	assert_bool(_caster.try_cast()).is_true()
	assert_float(_flow.current).is_equal(0.0)
	assert_float(_health.current).is_equal(100.0 - (_caster.technique.flow_cost - 10.0))


func test_cooldown_blocks_a_second_cast() -> void:
	_caster.technique = GameSession.data.get_passage(&"bellow")
	_flow.add(100.0)
	_caster.try_cast()
	assert_bool(_caster.try_cast()).is_false()
