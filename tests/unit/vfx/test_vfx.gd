extends GdUnitTestSuite
## Tests for the environment VFX scripts and scenes in src/vfx/.

const FLICKER_SCRIPT := preload("res://src/vfx/flicker_light.gd")
const RIPPLE_SCENE := "res://src/vfx/water_ripple.tscn"
const SCENES: Array[String] = [
	"res://src/vfx/falling_leaves.tscn",
	"res://src/vfx/drifting_fog.tscn",
	"res://src/vfx/fire.tscn",
	"res://src/vfx/fireflies.tscn",
	"res://src/vfx/water_ripple.tscn",
	"res://src/vfx/vfx_showcase.tscn",
]
const SAMPLE_COUNT := 500
const SAMPLE_STEP := 0.037


func _make_light(min_e: float, max_e: float, seed_value: int) -> FlickerLight:
	var light: FlickerLight = auto_free(FLICKER_SCRIPT.new())
	light.min_energy = min_e
	light.max_energy = max_e
	light.noise_seed = seed_value
	return light


func test_flicker_energy_stays_within_bounds() -> void:
	var light := _make_light(0.9, 1.8, 3)
	var lowest := INF
	var highest := -INF
	for i in SAMPLE_COUNT:
		var e := light.energy_at(i * SAMPLE_STEP)
		lowest = minf(lowest, e)
		highest = maxf(highest, e)
	assert_float(lowest).is_greater_equal(0.9)
	assert_float(highest).is_less_equal(1.8)
	# It actually flickers: the range is used, not a constant.
	assert_float(highest - lowest).is_greater(0.2)


func test_flicker_bounds_hold_when_min_and_max_are_swapped() -> void:
	var light := _make_light(2.0, 1.0, 5)
	for i in SAMPLE_COUNT:
		assert_float(light.energy_at(i * SAMPLE_STEP)).is_between(1.0, 2.0)


func test_flicker_is_deterministic_for_seed_and_time() -> void:
	var a := _make_light(0.9, 1.8, 11)
	var b := _make_light(0.9, 1.8, 11)
	for i in 50:
		var t := i * 0.21
		assert_float(a.energy_at(t)).is_equal(b.energy_at(t))
	assert_float(a.energy_at(4.2)).is_equal(a.energy_at(4.2))


func test_flicker_different_seeds_differ() -> void:
	var a := _make_light(0.9, 1.8, 1)
	var b := _make_light(0.9, 1.8, 2)
	var differences := 0
	for i in 50:
		if not is_equal_approx(a.energy_at(i * 0.3), b.energy_at(i * 0.3)):
			differences += 1
	assert_int(differences).is_greater(25)


func test_flicker_process_keeps_light_energy_in_range() -> void:
	var light := _make_light(0.5, 1.5, 9)
	for i in 100:
		light._process(0.016)
		assert_float(light.light_energy).is_between(0.5, 1.5)


func test_ripple_fades_to_zero_and_frees_itself() -> void:
	var ripple := (load(RIPPLE_SCENE) as PackedScene).instantiate() as WaterRipple
	add_child(ripple)
	var start := ripple.get_alpha()
	assert_float(start).is_equal_approx(ripple.start_alpha, 0.0001)
	ripple.advance(ripple.lifetime * 0.5)
	var middle := ripple.get_alpha()
	assert_float(middle).is_less(start)
	assert_float(middle).is_greater(0.0)
	assert_bool(ripple.is_queued_for_deletion()).is_false()
	ripple.advance(ripple.lifetime * 0.5)
	assert_float(ripple.get_alpha()).is_equal(0.0)
	assert_float(ripple.get_progress()).is_equal(1.0)
	assert_bool(ripple.is_queued_for_deletion()).is_true()
	await get_tree().process_frame
	assert_bool(is_instance_valid(ripple)).is_false()


func test_ripple_spawn_places_it_on_the_surface() -> void:
	var parent: Node3D = auto_free(Node3D.new())
	add_child(parent)
	var ripple := WaterRipple.spawn(parent, Vector3(1.0, 2.0, 3.0))
	assert_object(ripple).is_not_null()
	assert_object(ripple.get_parent()).is_same(parent)
	var expected := Vector3(1.0, 2.0 + ripple.surface_offset, 3.0)
	assert_vector(ripple.global_position).is_equal_approx(expected, Vector3.ONE * 0.0001)


func test_every_vfx_scene_loads_and_instantiates() -> void:
	for path in SCENES:
		var scene := load(path) as PackedScene
		assert_object(scene).override_failure_message("cannot load " + path).is_not_null()
		var node: Node = scene.instantiate()
		assert_object(node).override_failure_message("cannot instantiate " + path).is_not_null()
		add_child(node)
		await get_tree().process_frame
		node.queue_free()
