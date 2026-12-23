extends GdUnitTestSuite
## In deep water Wren swims with her head out: she never walks on the bottom of the lake
## (design/mechanics/meccaniche-di-gioco.md, "Nuoto").

const SCENE := "res://src/levels/stillmere/stillmere_world.tscn"


func test_wren_stays_afloat_in_the_deep_basin() -> void:
	var world: StillmereWorld = auto_free((load(SCENE) as PackedScene).instantiate())
	world.with_player = true
	add_child(world)
	await PhysicsTicks.run(self, 5)
	get_tree().paused = false
	var basin: Dictionary = world.layout.arena("tarantasio")["basin"]
	var at := Vector3(float(basin["x"]), 0.0, float(basin["z"]))
	assert_float(world.height_at(at.x, at.z)).is_less(-StillmereWater.DEEP_MIN)
	var wren := world.player as Player
	wren.read_device_input = false
	wren.global_position = at
	await PhysicsTicks.run(self, 90)
	var depth := world.layout.water_level() - wren.global_position.y
	assert_float(depth).is_equal_approx(StillmereWater.DEEP_MIN, 0.1)
	assert_bool(wren.is_on_floor()).is_true()
