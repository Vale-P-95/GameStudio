## Feet that break the surface: one splash and one ring each time, none while they stay under.
extends GdUnitTestSuite

const FRAME := 1.0 / 60.0
const TOP := 0.0

var _feet: WadingFeet
var _seen: Array[bool] = []


func before_test() -> void:
	_seen.clear()
	_feet = auto_free(WadingFeet.new())
	_feet.surface = func(at: Vector3) -> float: return TOP if at.x < 10.0 else NAN
	_feet.rings = auto_free(WaterRippleField.new())
	_feet._last.assign([Vector3.INF])
	_feet._under.assign([false])
	_feet.broke_surface.connect(
		func(_at: Vector3, _speed: float, is_going_in: bool) -> void: _seen.append(is_going_in)
	)


## Moves the foot straight from one height to another in `ticks`.
func _move(from: float, to: float, ticks: int, x := 0.0) -> void:
	for i in ticks + 1:
		_feet.step(0, Vector3(x, lerpf(from, to, float(i) / ticks), 0.0), FRAME)


func test_a_step_goes_in_once_and_comes_out_once() -> void:
	_move(0.2, -0.2, 8)
	_move(-0.2, -0.15, 20)
	_move(-0.15, 0.2, 8)
	assert_array(_seen).is_equal([true, false])
	assert_int(_feet.rings.rings().size()).is_equal(2)


func test_a_foot_held_at_the_surface_does_not_tremble() -> void:
	for i in 40:
		_feet.step(0, Vector3(0.0, 0.01 if i % 2 == 0 else -0.01, 0.0), FRAME)
	assert_array(_seen).is_empty()


func test_dry_sand_and_a_teleport_make_nothing() -> void:
	_move(0.2, -0.2, 8, 20.0)
	_feet.step(0, Vector3(0.0, 3.0, 0.0), FRAME)
	_feet.step(0, Vector3(0.0, -0.3, 0.0), FRAME)
	assert_array(_seen).is_empty()


func test_the_faster_the_foot_the_harder_it_strikes() -> void:
	assert_float(WadingFeet.strength_at(0.1)).is_equal(0.0)
	assert_float(WadingFeet.strength_at(2.0)).is_between(0.2, 0.6)
	assert_float(WadingFeet.strength_at(9.0)).is_equal(1.0)
