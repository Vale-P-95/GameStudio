extends GdUnitTestSuite
## ContactShadows: the lines cover the screen once, whatever the sun; the code given to the
## shaders; the compositor left as it was.

const SIZE := Vector2i(150, 90)


## The same rule as the shader: which pixel each invocation writes.
func _writes(sunward: Vector3) -> PackedInt32Array:
	var lens := Projection.create_perspective(60.0, float(SIZE.x) / SIZE.y, 0.05, 1000.0)
	var count := PackedInt32Array()
	count.resize(SIZE.x * SIZE.y)
	for block in ContactShadows.blocks_of(lens, sunward.normalized(), SIZE):
		var upright: bool = block["upright"]
		var frame := Vector2i(SIZE.y, SIZE.x) if upright else SIZE
		var sun_at: Vector2 = block["sun"]
		var anchor: float = block["anchor"]
		for line in range(block["first"], block["first"] + block["lines"]):
			for me in ContactShadows.GROUP:
				var along: int = block["start"] + block["onward"] * me
				var away := along + 0.5 - sun_at.x
				if along < 0 or along >= frame.x or away * anchor <= 0.0:
					continue
				var across := floori(sun_at.y + line * away / anchor)
				if across < 0 or across >= frame.y:
					continue
				var aside := across + 0.5 - sun_at.y
				var mine := absf(aside) < absf(away) if upright else absf(aside) <= absf(away)
				if mine and absf(aside * anchor / away - line) <= 0.5:
					count[along * SIZE.x + across if upright else across * SIZE.x + along] += 1
	return count


func test_every_pixel_is_written_once() -> void:
	for sunward: Vector3 in [
		Vector3(0.13, 0.21, -1.0),  # in the picture
		Vector3(0.13, 0.21, 1.0),  # behind the camera
		Vector3(0.9, 0.4, -0.3),
		Vector3(-0.2, 1.0, 0.1),
		Vector3(1.0, 0.0, 0.0),  # exactly to the side
	]:
		var count := _writes(sunward)
		# A pixel cut in two halves by a seam may be written twice, with the same answer.
		assert_int(count.count(0)).is_equal(0)
		assert_int(count.count(1)).is_greater(int(count.size() * 0.995))


func test_the_lines_run_towards_the_sun() -> void:
	var lens := Projection.create_perspective(60.0, 1.5, 0.05, 1000.0)
	for sunward: Vector3 in [Vector3(0.1, 0.2, -1.0), Vector3(0.1, 0.2, 1.0)]:
		for block in ContactShadows.blocks_of(lens, sunward.normalized(), SIZE):
			# In front of the camera the sun is where the lines meet, behind it is the opposite.
			var inwards: bool = signf(block["anchor"]) == -signf(block["onward"])
			assert_bool(inwards).is_equal(sunward.z < 0.0)


func test_an_orthogonal_lens_has_no_lines() -> void:
	var lens := Projection.create_orthogonal(-5.0, 5.0, -5.0, 5.0, 0.1, 100.0)
	assert_array(ContactShadows.blocks_of(lens, Vector3.UP, SIZE)).is_empty()


func test_the_constants_follow_the_order_of_the_shader() -> void:
	var effect := ContactShadows.new()
	effect.steps = 200
	effect.reach = 0.7
	var lens := Projection.create_perspective(60.0, 16.0 / 9.0, 0.05, 1000.0)
	var block := ContactShadows.blocks_of(lens, Vector3(0.3, 0.8, -0.5).normalized(), SIZE)[0]
	var bytes := effect.push_constant(block, lens, SIZE)
	assert_int(bytes.size()).is_equal(ContactShadows.PUSH_BYTES)
	assert_int(bytes.decode_s32(20)).is_equal(block["start"])
	assert_float(bytes.decode_float(32)).is_equal_approx(block["anchor"], 0.001)
	# The groups hold no more than a second stretch of 64.
	assert_int(bytes.decode_s32(48)).is_equal(ContactShadows.GROUP)
	assert_float(bytes.decode_float(52)).is_equal_approx(0.7, 0.0001)


func test_a_light_of_its_own_asks_for_the_shade() -> void:
	var code := "shader_type spatial;\nvoid light() {\n\tDIFFUSE_LIGHT += vec3(ATTENUATION);\n}\n"
	var shaded := ContactShadows.with_shade(code)
	assert_str(shaded).contains(ContactShadows.INCLUDE).contains("vec3(sun_seen)")
	assert_int(shaded.count("ATTENUATION")).is_equal(1)
	assert_str(ContactShadows.with_shade(shaded)).is_equal(shaded)
	var plain := "shader_type spatial;\nvoid fragment() {}\n"
	assert_str(ContactShadows.with_shade(plain)).is_equal(plain)


func test_switching_it_on_and_off_leaves_the_other_effects_alone() -> void:
	var node: WorldEnvironment = auto_free(WorldEnvironment.new())
	node.compositor = Compositor.new()
	var other := CompositorEffect.new()
	node.compositor.compositor_effects = [other]
	ContactShadows.apply(node, ContactShadows.new())
	ContactShadows.apply(node, ContactShadows.new())
	assert_int(node.compositor.compositor_effects.size()).is_equal(2)
	ContactShadows.apply(node, null)
	assert_array(node.compositor.compositor_effects).is_equal([other])
