extends GdUnitTestSuite
## Quick-tool belt (I-51): charges per rest, spend, refund, refill.


func _tool(charges: int) -> QuickToolData:
	var t := QuickToolData.new()
	t.charges_per_rest = charges
	return t


func test_a_new_belt_starts_full() -> void:
	var belt := QuickToolBelt.new([_tool(3), _tool(2)])
	assert_int(belt.charges(0)).is_equal(3)
	assert_int(belt.charges(1)).is_equal(2)
	assert_int(belt.charges(2)).is_equal(0)
	assert_bool(belt.can_use(2)).is_false()


func test_spending_stops_at_zero_and_a_rest_refills() -> void:
	var belt := QuickToolBelt.new([_tool(2)])
	assert_bool(belt.spend(0)).is_true()
	assert_bool(belt.spend(0)).is_true()
	assert_bool(belt.spend(0)).is_false()
	belt.refill()
	assert_int(belt.charges(0)).is_equal(2)


func test_refund_never_goes_past_the_charges_per_rest() -> void:
	var belt := QuickToolBelt.new([_tool(2)])
	belt.refund(0)
	assert_int(belt.charges(0)).is_equal(2)
	belt.spend(0)
	belt.refund(0)
	assert_int(belt.charges(0)).is_equal(2)
