extends GdUnitTestSuite
## The ground of Stillmere painted from its plate, and the margins of its water (MarshMargins).

const LAYOUT := "res://src/levels/stillmere/data/stillmere_layout.json"
const DRESSING := "res://src/levels/stillmere/data/stillmere_dressing.json"
const CHILDREN: PackedStringArray = [
	"cedar_deep", "eight_vales", "floe", "hollow_plains", "narrows", "scrivenhold"
]


func _margins() -> MarshMargins.Margins:
	var spec: Dictionary = LandDressing.load_rules(DRESSING)["margins"]
	return MarshMargins.Margins.new(null, StillmereLayout.load_file(LAYOUT), spec)


func test_every_layer_of_the_marsh_has_its_painted_files() -> void:
	var world: StillmereWorld = auto_free(StillmereWorld.new())
	assert_str(world.ground_plate).is_equal("stillmere")
	var sizes := GroundPlates.metres("stillmere")
	var layers := world._terrain_layers()
	assert_int(layers.size()).is_equal(sizes.size())
	assert_str(layers[MarshMargins.LAYER_CRACKED][0]).is_equal("cracked")
	assert_str(layers[MarshMargins.LAYER_PEBBLES][0]).is_equal("pebbles")
	for layer: Array in layers:
		assert_bool(sizes.has(layer[0])).is_true()
		for kind: String in GroundPlates.SUFFIXES:
			(
				assert_bool(ResourceLoader.exists(GroundPlates.path("stillmere", layer[0], kind)))
				. is_true()
			)


func test_the_plate_of_the_marsh_stays_in_the_marsh() -> void:
	for land in CHILDREN:
		var script: GDScript = load("res://src/levels/%s/%s_world.gd" % [land, land])
		var world: StillmereWorld = auto_free(script.new())
		assert_str(world.ground_plate).is_not_equal("stillmere")


func test_stones_lie_in_the_bed_of_the_slow_and_not_in_the_meadow() -> void:
	var margins := _margins()
	# The plank bridge crosses the stream here; the pasture lies far from any running water.
	assert_float(margins.stones(Vector2i(-145, 442), -0.3)).is_greater(0.9)
	assert_float(margins.stones(Vector2i(-145, 442), 0.6)).is_equal(0.0)
	assert_float(margins.stones(Vector2i(150, 450), 0.0)).is_equal(0.0)


func test_the_bed_of_the_lake_is_not_cracked() -> void:
	var margins := _margins()
	for x in range(-200, 400, 7):
		assert_float(margins.plates(Vector2i(x, -60), 0.1)).is_equal(0.0)


func test_only_the_big_boulders_stand_in_mud() -> void:
	var dressing: LandDressing = auto_free(LandDressing.new())
	var body := StaticBody3D.new()
	body.name = "mossy_rocks_0_0_hulls"
	body.position = Vector3(10.0, 0.0, 20.0)
	dressing.add_child(body)
	for size: float in [1.2, 3.0]:
		var shape := CollisionShape3D.new()
		shape.transform = Transform3D(Basis().scaled(Vector3.ONE * size), Vector3(size, 0.0, 0.0))
		body.add_child(shape)
	var found := MarshGround.boulders_of(dressing)
	assert_int(found.size()).is_equal(1)
	assert_vector(found[0]).is_equal_approx(Vector3(13.0, 20.0, 3.0), Vector3.ONE * 0.001)
