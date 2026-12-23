extends GdUnitTestSuite
## The lowest of the Eight Vales: layout, catalogue, light and dressing files agree with each other.

const DATA := "res://src/levels/eight_vales/data/"


func _layout() -> StillmereLayout:
	return StillmereLayout.load_file(DATA + "eight_vales_layout.json")


func test_layout_is_consistent() -> void:
	var layout := _layout()
	assert_object(layout).is_not_null()
	assert_array(layout.validate()).is_empty()
	assert_bool(layout.has_water()).is_false()


func test_every_object_is_in_a_catalogue() -> void:
	var kinds := ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(EightValesWorld.OBJECTS_PATH), true)
	assert_array(ObjectPlacer.missing_kinds(_layout().data["objects"], kinds)).is_empty()


func test_every_kit_piece_exists() -> void:
	var kinds := ObjectPlacer.load_kinds(EightValesWorld.OBJECTS_PATH)
	for kind: String in kinds:
		var info: Dictionary = kinds[kind]
		if info.has("kit"):
			var piece := String(info["kit"])
			var path := "%s%s/%s.glb" % [EightValesWorld.ASSET_DIR, piece, piece]
			assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()


func test_every_painted_path_kind_is_known() -> void:
	var paths := _layout().paths()
	var built := ["stones", "steps", "bridge"]
	for key: String in paths:
		var kind := String(paths[key]["kind"])
		assert_bool(EightValesWorld.PAINTED_PATHS.has(kind) or kind in built).is_true()


func test_rest_cycles_through_every_preset() -> void:
	var lighting := StillmereLighting.load_file(DATA + "eight_vales_light_presets.json")
	var current := "vale_morning"
	for i in lighting.presets.size():
		current = lighting.next_preset(current)
	assert_str(current).is_equal("vale_morning")


func test_dressing_lines_exist() -> void:
	var rules := LandDressing.load_rules(DATA + "eight_vales_dressing.json")
	var lines: Dictionary = _layout().data["lines"]
	for rule: Dictionary in rules["rules"]:
		assert_bool(rule.has("bush") or rule.has("grass") or rule.has("stone")).is_true()
		if rule.has("near"):
			assert_bool(lines.has(rule["near"]["line"])).is_true()


func test_the_climb_never_goes_under_the_clouds() -> void:
	for poi: Dictionary in _layout().pois():
		if poi["phase"] != "F":
			assert_float(float(poi["y"])).is_greater(EightValesWorld.CLOUD_LEVEL)


func test_a_waterfall_reaches_its_foot() -> void:
	var fall: Waterfall = auto_free(Waterfall.new())
	fall.setup(4.0, 9.0, 5.0)
	var sheet := (fall.get_node("Sheet0") as MeshInstance3D).get_aabb()
	assert_float(sheet.position.y).is_less_equal(-9.0)
	assert_float(sheet.end.y).is_greater_equal(0.0)
	assert_object(fall.get_node_or_null("Rainbow")).is_not_null()


## Stairs, bridges and stepping stones are built objects: a ribbon under them showed as flat
## blue patches between the steps of the gorge.
func test_built_paths_have_no_ribbon_under_them() -> void:
	var world: EightValesWorld = auto_free(EightValesWorld.new())
	for kind: String in ["steps", "bridge", "stones"]:
		assert_bool(world._needs_ribbon(kind)).override_failure_message(kind).is_false()
