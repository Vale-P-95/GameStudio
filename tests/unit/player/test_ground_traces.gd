extends GdUnitTestSuite
## Earth under a running foot and wet prints out of the water (GroundTraces and what it uses).

const PACE := 6.0


## A land of one soil, flat at height 0.
class FlatLand:
	extends Node3D
	var terrain := Terrain3D.new()

	func _init(layer: String) -> void:
		terrain.region_size = Terrain3D.SIZE_64
		terrain.assets = Terrain3DAssets.new()
		var asset := Terrain3DTextureAsset.new()
		asset.name = layer
		terrain.assets.set_texture_asset(0, asset)
		terrain.material = Terrain3DMaterial.new()
		add_child(terrain)

	func _ready() -> void:
		var heights := Image.create(64, 64, false, Image.FORMAT_RF)
		terrain.data.import_images([heights, null, null], Vector3.ZERO, 0.0, 1.0)


func _wren_on(layer: String) -> Player:
	var land: FlatLand = auto_free(FlatLand.new(layer))
	add_child(land)
	var player: Player = preload("res://src/gameplay/player/player.tscn").instantiate()
	land.add_child(player)
	player.global_position = Vector3(20.0, 0.0, 20.0)
	return player


func _traces(player: Player) -> GroundTraces:
	return player.get_node("GroundTraces") as GroundTraces


func _seen(traces: GroundTraces, kind: Variant) -> int:
	var count := 0
	for node in traces.find_children("*", "", true, false):
		if is_instance_of(node, kind):
			var burst := node as GPUParticles3D
			count += int(burst.emitting if burst != null else (node as Node3D).visible)
	return count


func test_grass_and_stone_give_nothing() -> void:
	assert_dict(GroundUnderfoot.blend("straw", "hp_paving", 0.5)).is_empty()


func test_half_earth_gives_half_the_dust() -> void:
	var whole := GroundUnderfoot.blend("dirt", "straw", 0.0)
	var half := GroundUnderfoot.blend("straw", "dirt", 0.5)
	assert_float(half["dust"]).is_equal_approx(float(whole["dust"]) * 0.5, 0.001)
	assert_that(half["color"]).is_equal(whole["color"])


func test_gravel_takes_the_colour_of_its_land() -> void:
	var here := GroundUnderfoot.blend("gravel", "", 0.0, "hollow_plains")
	var there := GroundUnderfoot.blend("gravel", "", 0.0, "eight_vales")
	assert_that(here["color"]).is_not_equal(there["color"])


func test_the_soils_are_layers_of_the_lands() -> void:
	var named := ""
	for land: String in [
		"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "scrivenhold"
	]:
		named += FileAccess.get_file_as_string("res://src/levels/%s/%s_world.gd" % [land, land])
	for soil: String in GroundUnderfoot.SOILS:
		assert_str(named).contains('"%s"' % soil)


func test_a_walk_raises_no_dust_and_a_sprint_the_most() -> void:
	var traces: GroundTraces = auto_free(GroundTraces.new())
	assert_float(traces.kick_for(1.8)).is_equal(0.0)
	assert_float(traces.kick_for(4.5)).is_between(0.4, 0.9)
	assert_float(traces.kick_for(PACE)).is_equal_approx(1.0, 0.001)


func test_deeper_water_leaves_more_prints() -> void:
	var traces: GroundTraces = auto_free(GroundTraces.new())
	assert_int(traces.prints_for(0.03)).is_equal(traces.fewest_prints)
	assert_int(traces.prints_for(2.0)).is_equal(traces.most_prints)


func test_a_print_holds_and_then_dries() -> void:
	assert_float(WetPrint.left_after(0.1)).is_equal(1.0)
	assert_float(WetPrint.left_after(0.6)).is_between(0.1, 0.9)
	assert_float(WetPrint.left_after(1.0)).is_equal(0.0)


func test_the_sole_is_apart_from_the_corners() -> void:
	assert_float(WetPrint.pressed(Vector2(0.0, 0.05))).is_equal(1.0)
	assert_float(WetPrint.pressed(Vector2(0.0, -0.1))).is_equal(1.0)
	assert_float(WetPrint.pressed(Vector2(0.095, 0.17))).is_equal(0.0)


func test_both_sides_of_a_skeleton_are_told_apart() -> void:
	assert_bool(FootContacts.is_left("DEF-toe.L")).is_true()
	assert_bool(FootContacts.is_left("DEF-toe.R")).is_false()


func test_running_on_earth_kicks_it_up() -> void:
	var player := _wren_on("dirt")
	await await_idle_frame()
	player.set_physics_process(false)
	player.velocity = Vector3(0.0, 0.0, -PACE)
	var traces := _traces(player)
	traces.step(player.global_position, true)
	assert_int(_seen(traces, GPUParticles3D)).is_equal(2)
	assert_int(_seen(traces, WetPrint)).is_equal(0)


func test_running_on_grass_kicks_nothing() -> void:
	var player := _wren_on("straw")
	await await_idle_frame()
	player.set_physics_process(false)
	player.velocity = Vector3(0.0, 0.0, -PACE)
	_traces(player).step(player.global_position, true)
	assert_int(_seen(_traces(player), GPUParticles3D)).is_equal(0)


func test_wet_boots_print_for_a_few_steps_and_then_raise_dust_again() -> void:
	var player := _wren_on("silt")
	await await_idle_frame()
	player.set_physics_process(false)
	var traces := _traces(player)
	traces.set_physics_process(false)
	player.velocity = Vector3(0.0, 0.0, -PACE)
	player.water_surface_y = 1.0
	traces._physics_process(0.016)
	player.water_surface_y = NAN
	traces._physics_process(0.016)
	for i in traces.most_prints:
		assert_int(_seen(traces, GPUParticles3D)).is_equal(0)
		traces.step(player.global_position, i % 2 == 0)
	assert_int(_seen(traces, WetPrint)).is_equal(traces.most_prints)
	traces.step(player.global_position, true)
	assert_int(_seen(traces, GPUParticles3D)).is_equal(2)
	assert_int(_seen(traces, WetPrint)).is_equal(traces.most_prints)
