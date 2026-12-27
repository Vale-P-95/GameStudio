## Containers stand out while closed and go quiet once opened; the caches stay hidden
## (design/mechanics/scrigni-e-ricompense.md, "Farsi notare").
extends GdUnitTestSuite

const LANDS := [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold"
]
const KINDS := ["bundle", "basket", "long_case", "trunk", "casket", "page_case"]


func _glow_of(model: ContainerModel) -> ContainerGlow:
	return model.get_node_or_null("Glow") as ContainerGlow


func test_every_container_is_larger_and_lit() -> void:
	for land: String in LANDS:
		for kind: String in KINDS:
			var id := land + "_" + kind
			var model: ContainerModel = auto_free(ContainerModel.create(id))
			assert_object(_glow_of(model)).override_failure_message(id).is_not_null()
			assert_float(model.scale.x).is_equal_approx(ContainerLook.scale_of(kind), 0.001)
			assert_float(model.scale.x).override_failure_message(id).is_greater(1.0)


func test_the_light_stands_round_the_lid() -> void:
	for land: String in LANDS:
		for kind: String in KINDS:
			var id := land + "_" + kind
			var model: ContainerModel = auto_free(ContainerModel.create(id))
			var around := _glow_of(model).around()
			assert_float(around.position.y).override_failure_message(id).is_greater(0.02)
			assert_float(around.position.y).override_failure_message(id).is_less(0.6)
			assert_float(around.size.x).override_failure_message(id).is_between(0.2, 2.0)


func test_a_cache_keeps_its_size_and_gives_no_light() -> void:
	for land: String in LANDS:
		for kind: String in ["cache", "cache_sign"]:
			var model: ContainerModel = auto_free(ContainerModel.create(land + "_" + kind))
			assert_object(_glow_of(model)).is_null()
			assert_float(model.scale.x).is_equal(1.0)


func test_the_light_goes_out_once_opened() -> void:
	var saved: ContainerModel = auto_free(ContainerModel.create("stillmere_basket"))
	add_child(saved)
	assert_bool(_glow_of(saved).visible).is_true()
	saved.open(true)
	assert_bool(_glow_of(saved).visible).is_false()


func test_a_paint_gets_lighter_and_keeps_its_hue() -> void:
	var brown := Color(0.4, 0.2, 0.1)
	var lit := ContainerLook.lit(brown, 1.5)
	assert_float(lit.r).is_greater(brown.r)
	assert_float(lit.h).is_equal_approx(brown.h, 0.001)
	assert_float(ContainerLook.lit(Color.WHITE, 1.5).r).is_equal(1.0)


func test_the_shared_surface_is_not_touched() -> void:
	var oak := load("res://src/resources/weapons/surfaces/oak.tres") as ShaderMaterial
	var before: Color = oak.get_shader_parameter("colour")
	auto_free(ContainerModel.create("stillmere_long_case"))
	assert_that(oak.get_shader_parameter("colour")).is_equal(before)


func test_what_wren_bumps_into_grows_with_the_model() -> void:
	var row := {"id": "x", "container": "stillmere_basket", "x": 0, "z": 0}
	var spot: WeaponSpot = auto_free(WeaponSpot.create(row, true, 2))
	var shape := spot._body.find_children("*", "CollisionShape3D", true, false)[0]
	var size: Vector3 = ((shape as CollisionShape3D).shape as BoxShape3D).size
	var grown: Vector3 = WeaponSpot.SOLID["basket"] * ContainerLook.scale_of("basket")
	assert_vector(size).is_equal_approx(grown, Vector3.ONE * 0.001)


func test_glints_come_back_in_step_when_the_clock_restarts() -> void:
	# TIME starts again every 3600 seconds.
	assert_float(fmod(3600.0, float(ContainerLook.part("glint")["every_seconds"]))).is_equal(0.0)
