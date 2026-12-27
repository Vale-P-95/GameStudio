extends GdUnitTestSuite
## Velatura: the weights fit the layers of the network, the constants fit the shader, and the
## compositor is left as it was.

const FOLDER := "res://src/rendering/velatura/"


func test_the_weights_are_as_many_as_the_layers_ask() -> void:
	var net: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(FOLDER + "velatura_net.json")
	)
	# The first step reads the baked light too, as one layer more.
	var layers := {"x": Velatura.SEEN_LAYERS + 1}
	var wanted := 0
	for step: Dictionary in net["passes"]:
		var side := 1 if step["name"] in ["k0", "out"] else 3
		var into: int = layers[step["input"]]
		var out := int(step["layers"])
		layers[step["name"]] = out
		wanted += out * 4 + into * 4 * out * 4 * side * side
	assert_int(int(net["floats"])).is_equal(wanted)
	var weights := FileAccess.get_file_as_bytes(FOLDER + "velatura_weights.bin")
	assert_int(weights.size()).is_equal(wanted * 4)


func test_each_step_reads_what_an_earlier_one_wrote() -> void:
	var net: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(FOLDER + "velatura_net.json")
	)
	var made: Array[String] = ["x", "known", ""]
	for step: Dictionary in net["passes"]:
		assert_array(made).contains([step["input"], step["skip"]])
		made.append(step["name"])
	assert_str(made[-1]).is_equal("out")


func test_the_constants_bring_a_point_back_to_the_land() -> void:
	var lens := Projection.create_perspective(60.0, 1.5, 0.05, 1000.0)
	var eye := Transform3D(Basis(Vector3.UP, 0.7), Vector3(10.0, 2.0, -5.0))
	var bytes := Velatura.new().frame_constants(lens.inverse(), eye, Vector2i(150, 100))
	assert_int(bytes.size()).is_equal(Velatura.FRAME_BYTES)
	var values := bytes.to_float32_array()
	var back: Array[Projection] = [Projection.IDENTITY, Projection.IDENTITY]
	for index in 32:
		back[index / 16][index / 4 % 4][index % 4] = values[index]
	var clip := lens * Vector4(1.0, 2.0, -12.0, 1.0)
	var seen := back[0] * (clip / clip.w)
	var spot := back[1] * (seen / seen.w)
	var wanted := eye * Vector3(1.0, 2.0, -12.0)
	assert_vector(Vector3(spot.x, spot.y, spot.z)).is_equal_approx(wanted, Vector3.ONE * 0.05)
	assert_float(values[39]).is_equal_approx(lens[1][1], 0.001)
	assert_int(bytes.decode_s32(160)).is_equal(150)


func test_the_other_effects_stay_when_it_comes_and_goes() -> void:
	var node: WorldEnvironment = auto_free(WorldEnvironment.new())
	node.environment = Environment.new()
	node.compositor = Compositor.new()
	var other := CompositorEffect.new()
	node.compositor.compositor_effects = [other]
	Velatura.apply(node, Velatura.new())
	Velatura.apply(node, Velatura.new())
	assert_array(node.compositor.compositor_effects).has_size(3)
	Velatura.apply(node, null)
	assert_array(node.compositor.compositor_effects).contains_exactly([other])


func test_it_steps_aside_in_a_room() -> void:
	var node: WorldEnvironment = auto_free(WorldEnvironment.new())
	node.environment = Environment.new()
	var effect := Velatura.new()
	Velatura.apply(node, effect)
	assert_bool(effect.is_outdoors()).is_true()
	node.environment = Environment.new()
	assert_bool(effect.is_outdoors()).is_false()
