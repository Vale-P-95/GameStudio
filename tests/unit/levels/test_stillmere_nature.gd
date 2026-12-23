extends GdUnitTestSuite
## The marsh of Stillmere: pools and hummocks of the flat ground, boardwalks, floating leaves.

const LAYOUT := "res://src/levels/stillmere/data/stillmere_layout.json"
const DRESSING := "res://src/levels/stillmere/data/stillmere_dressing.json"
const LEVELS := "res://src/levels/stillmere/data/stillmere_levels.json"
const SIDE := 200
const FLAT := 0.35
const SPEC := {
	"seed": 5,
	"depth": 0.36,
	"rise": 0.5,
	"metres": 20,
	"wet": 0.5,
	"path": 3.0,
	"areas": [[-80, -80, 80, 80]],
}


func _layout() -> StillmereLayout:
	var layout := StillmereLayout.new()
	layout.data = {
		"terrain": {"size_m": float(SIDE), "water_level_y": 0.0},
		"lake": {"c": [0, 0], "a": 1, "b": 1},
		"paths": {"road": {"kind": "road", "pts": [[-90, 0], [90, 0]]}},
		"pois": [{"id": "P", "x": 40.0, "z": 40.0, "r": 12.0, "kind": "rest"}],
	}
	return layout


func _carved() -> Image:
	var heights := Image.create(SIDE, SIDE, false, Image.FORMAT_RF)
	heights.fill(Color(FLAT, 0.0, 0.0))
	MarshPools.carve(heights, _layout(), SPEC)
	return heights


func _height(heights: Image, x: int, z: int) -> float:
	return heights.get_pixel(x + SIDE / 2, z + SIDE / 2).r


func test_pools_are_shallow_and_leave_dry_land() -> void:
	var heights := _carved()
	var wet := 0
	for z in range(-80, 80):
		for x in range(-80, 80):
			var high := _height(heights, x, z)
			assert_bool(high >= -StillmereWater.POOL_MAX and high < 1.0).is_true()
			wet += int(high < 0.0)
	assert_float(wet / 25600.0).is_between(0.12, 0.6)


func test_roads_points_and_outside_keep_their_height() -> void:
	var heights := _carved()
	for x in range(-85, 85, 5):
		assert_float(_height(heights, x, 0)).is_equal_approx(FLAT, 0.001)
		assert_float(_height(heights, x, 90)).is_equal_approx(FLAT, 0.001)
	assert_float(_height(heights, 45, 45)).is_equal_approx(FLAT, 0.001)


func test_the_areas_of_the_land_spare_the_arenas() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var spec: Dictionary = LandDressing.load_rules(DRESSING)["pools"]
	assert_float(float(spec["depth"])).is_less_equal(StillmereWater.POOL_MAX)
	var heights := Image.create(1536, 1536, false, Image.FORMAT_RF)
	heights.fill(Color(FLAT, 0.0, 0.0))
	MarshPools.carve(heights, layout, spec)
	for poi in layout.pois():
		var at := Vector2i(int(poi["x"]) + 768, int(poi["z"]) + 768)
		assert_float(heights.get_pixelv(at).r).is_equal_approx(FLAT, 0.001)


func test_a_boardwalk_stays_over_water_and_ground() -> void:
	var ground := func(x: float, _z: float) -> float: return 0.6 if x > 20.0 else -0.4
	var line := Boardwalk.line(PackedVector2Array([Vector2.ZERO, Vector2(20, 5), Vector2(40, 0)]))
	var deck := Boardwalk.deck(line, ground, 0.0, 0.35)
	assert_int(deck.size()).is_greater(20)
	for i in deck.size():
		var under := maxf(0.0, ground.call(deck[i].x, deck[i].z))
		assert_float(deck[i].y).is_greater(under + 0.1)
		if i > 0:
			# Even over a one metre bank the deck is a ramp gentler than 20 degrees.
			assert_float(absf(deck[i].y - deck[i - 1].y)).is_less(Boardwalk.LINE_STEP * 0.36)


func test_boards_cover_the_walk_and_carry_the_player() -> void:
	var walk: Node3D = auto_free(Node3D.new())
	var points := PackedVector3Array([Vector3.ZERO, Vector3(0, 0, 10), Vector3(2, 0, 20)])
	Boardwalk.build(walk, points, 1.9)
	var boards := 0
	for node in walk.find_children("*tree_boards*", "MultiMeshInstance3D", true, false):
		boards += (node as MultiMeshInstance3D).multimesh.instance_count
	assert_int(boards).is_between(65, 75)
	assert_array(walk.find_children("Plank*", "StaticBody3D", true, false)).has_size(2)


func test_floating_leaves_lie_on_the_water() -> void:
	var rule := {
		"id": "lilies",
		"shape": "lilies",
		"afloat": true,
		"count": 40,
		"max_h": -0.1,
		"colors": ["#FFFFFF"],
		"grass": {"floats": 1.0},
	}
	var dressing: LandDressing = auto_free(LandDressing.new())
	var bed := func(_x: float, _z: float) -> float: return -0.8
	dressing.build({"seed": 3, "rules": [rule]}, _layout(), 200.0, bed)
	assert_int(dressing.placed("lilies")).is_greater(20)
	for cell: MultiMeshInstance3D in dressing.get_children():
		assert_float(cell.position.y).is_equal_approx(LandDressing.AFLOAT, 0.001)


func test_new_plants_have_a_mesh() -> void:
	for kind in ["reeds", "mid_reeds", "far_reeds", "cattail", "mid_cattail", "tussock", "lilies"]:
		assert_int(GrassMeshes.patch(kind).get_faces().size()).is_greater(60)
	assert_int(TreeLibrary.triangles("tree_alder_a", 0)).is_greater(
		TreeLibrary.triangles("tree_alder_a", 2) * 6
	)


func test_nothing_grows_in_the_stairs_and_in_the_houses() -> void:
	var discs := StillmereLevels.footprints(LEVELS)
	assert_int(discs.size()).is_greater(20)
	var layout := StillmereLayout.load_file(LAYOUT)
	layout.data["trodden"] = discs
	var dressing: LandDressing = auto_free(LandDressing.new())
	dressing.build({"rules": []}, layout, 1536.0, func(_x: float, _z: float) -> float: return 1.0)
	for disc: Array in discs:
		assert_bool(dressing.is_kept_clear(float(disc[0]), float(disc[1]))).is_true()


func test_every_deck_of_the_pier_has_bare_ground_under_it() -> void:
	var lines := StillmereLevels.deck_lines(LEVELS)
	assert_int(lines.size()).is_greater(20)
	for line: Array in lines:
		var from := Vector2(line[0][0], line[0][1])
		var to := Vector2(line[1][0], line[1][1])
		assert_float(from.distance_to(to)).is_between(3.9, 6.1)
		# The village pier runs from west to east.
		if absf(from.y - 72.0) < 0.5 and from.x > -190.0 and from.x < -130.0:
			assert_float(to.y).is_equal_approx(from.y, 0.01)


func test_the_shadow_of_a_wood_comes_from_a_lighter_mesh() -> void:
	var rule := {
		"id": "wood",
		"count": 30,
		"colors": ["#FFFFFF"],
		"cell": 60,
		"bush": {"model": "tree_alder_a", "atlas": "alder", "lod_ends": [30, 80, 400]},
	}
	var dressing: LandDressing = auto_free(LandDressing.new())
	var flat := func(_x: float, _z: float) -> float: return 1.0
	dressing.build({"seed": 3, "rules": [rule]}, _layout(), 200.0, flat)
	assert_int(dressing.get_child_count()).is_greater(2)
	for cell: MultiMeshInstance3D in dressing.get_children():
		var caster := cell.get_node("Shadow") as MultiMeshInstance3D
		assert_int(cell.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		assert_int(caster.cast_shadow).is_equal(
			GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		)
		assert_int(caster.multimesh.instance_count).is_equal(cell.multimesh.instance_count)
		var seen := cell.multimesh.mesh.get_faces().size()
		assert_int(caster.multimesh.mesh.get_faces().size() * 3).is_less(seen)


func test_the_boulders_are_sculpted_mossy_and_solid() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DRESSING))
	var groups := 0
	for rule: Dictionary in data["rules"]:
		if rule.get("shape", "") != "rock":
			continue
		assert_str(String(rule["mesh"])).contains("boulder_")
		assert_bool((rule["stone"] as Dictionary).has("moss")).is_true()
		if String(rule["id"]).begins_with("mossy_rocks"):
			groups += 1
			assert_bool(rule.get("solid", false)).is_true()
			assert_str(String(rule["clusters"]["shared"])).is_equal("mossy")
	assert_int(groups).is_equal(3)


func test_the_far_trees_of_a_wood_are_joined_in_blocks() -> void:
	var rule := {
		"id": "wood",
		"count": 60,
		"colors": ["#FFFFFF", "#D0E0C0"],
		"cell": 20,
		"bush": {"model": "tree_alder_a", "atlas": "alder", "lod_ends": [30, 80, 400]},
	}
	var dressing: LandDressing = auto_free(LandDressing.new())
	var flat := func(_x: float, _z: float) -> float: return 1.0
	dressing.build({"seed": 3, "rules": [rule]}, _layout(), 200.0, flat)
	var near := 0
	var far := 0
	var cells := 0
	for part: MultiMeshInstance3D in dressing.get_children():
		if part.visibility_range_begin > 0.0:
			far += part.multimesh.instance_count
			assert_float(part.visibility_range_begin).is_greater(80.0)
			assert_float(part.visibility_range_end).is_equal(400.0)
			continue
		cells += 1
		near += part.multimesh.instance_count
		var block := part.get_node(part.visibility_parent) as MultiMeshInstance3D
		# No tree changes its look when the block takes over: all of them are past the last level.
		for spot: Transform3D in part.get_meta("spots"):
			var gap := part.position + spot.origin - block.position
			var reach := Vector2(gap.x, gap.z).length()
			assert_float(block.visibility_range_begin - reach).is_greater_equal(79.9)
	assert_int(far).is_equal(near)
	assert_int((dressing.get_child_count() - cells) * 2).is_less(cells)
