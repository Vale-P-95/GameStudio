extends GdUnitTestSuite
## Wren goes through the sea of the new harbour as in harbour_water_bench.gd: into the water, along
## the shore and out again, with rings and splashes at her feet.

const LEVEL := preload("res://src/levels/narrows_porto/narrows_porto.tscn")
const WADE := preload("res://tools/godot/harbour_wade.gd")
## She is through well before this (ticks).
const LONGEST := 2400


func test_she_wades_in_and_out() -> void:
	var port: NarrowsPorto = auto_free(LEVEL.instantiate())
	add_child(port)
	await PhysicsTicks.run(self, 20)
	port.set_physics_process(false)
	var sea: HarbourSea = port.get_node("Sea")
	var steps: Array[bool] = []
	sea.feet.broke_surface.connect(
		func(_at: Vector3, _speed: float, going_in: bool) -> void: steps.append(going_in)
	)
	var wade: RefCounted = WADE.new(port.player)
	var deepest := 0.0
	for i in LONGEST:
		wade.step()
		await get_tree().physics_frame
		deepest = maxf(deepest, sea.level - port.player.global_position.y)
		if wade.is_over():
			break
	assert_bool(wade.is_over()).is_true()
	assert_float(deepest).is_between(0.2, 0.9)
	assert_int(steps.size()).is_greater(6)
