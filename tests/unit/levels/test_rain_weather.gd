## The lightning is a second sun: it may cost its light only while it flashes.
extends GdUnitTestSuite

## Longer than the two flashes of a strike (s).
const FLASH_OVER := 0.6

var _flashing: bool


func before_test() -> void:
	_flashing = GameSession.accessibility.reduce_flashing


func after_test() -> void:
	GameSession.accessibility.reduce_flashing = _flashing


func test_the_lightning_is_lit_only_while_it_flashes() -> void:
	GameSession.accessibility.reduce_flashing = false
	var rain := _storm()
	var bolt := rain.get_node("Lightning") as DirectionalLight3D
	assert_bool(bolt.visible).is_false()

	rain._strike()

	assert_bool(bolt.visible).is_true()
	await get_tree().create_timer(FLASH_OVER).timeout
	assert_bool(bolt.visible).is_false()


func test_no_flash_for_who_asked_for_none() -> void:
	GameSession.accessibility.reduce_flashing = true
	var rain := _storm()

	rain._strike()

	assert_bool((rain.get_node("Lightning") as DirectionalLight3D).visible).is_false()


func _storm() -> RainWeather:
	var rain: RainWeather = auto_free(RainWeather.new())
	add_child(rain)
	rain.set_amount(1.0)
	return rain
