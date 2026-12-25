## Every ground painted from a plate must be complete and of one size: Terrain3D keeps the layers
## of a land in one array and shows none when they differ.
extends GdUnitTestSuite

## No layer may be larger: six of them take less video memory than five of the old 4096 ones.
const LARGEST := 2048


func test_layers_of_a_land_share_one_shape() -> void:
	for land in DirAccess.get_directories_at(GroundPlates.DIR):
		var layers := GroundPlates.metres(land)
		var shapes := {}
		for layer: String in layers:
			for kind: String in GroundPlates.SUFFIXES:
				var texture: Texture2D = load(GroundPlates.path(land, layer, kind))
				var shape := [texture.get_size(), texture.get_image().get_format()]
				shapes[shape] = true
				assert_int(texture.get_width()).is_less_equal(LARGEST)

		assert_dict(layers).override_failure_message(land).is_not_empty()
		assert_int(shapes.size()).override_failure_message("%s: %s" % [land, shapes]).is_equal(1)


func test_every_layer_of_the_hollow_plains_is_painted() -> void:
	var world: HollowPlainsWorld = auto_free(HollowPlainsWorld.new())
	var names := world._terrain_layers().map(func(layer: Array) -> String: return layer[0])

	assert_array(GroundPlates.metres(world.ground_plate).keys()).contains_exactly_in_any_order(
		names
	)


func test_apply_sizes_the_layer_and_takes_off_the_tint() -> void:
	var asset := Terrain3DTextureAsset.new()
	asset.name = "straw"
	asset.albedo_color = Color.RED
	var assets := Terrain3DAssets.new()
	assets.set_texture_asset(0, asset)

	GroundPlates.apply(assets, "hollow_plains")

	var metres: float = GroundPlates.metres("hollow_plains")["straw"]
	assert_float(assets.get_texture_asset(0).uv_scale).is_equal_approx(1.0 / metres, 0.001)
	assert_that(assets.get_texture_asset(0).albedo_color).is_equal(Color.WHITE)
