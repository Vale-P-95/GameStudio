extends GdUnitTestSuite
## Light inside cloth, hide and paper (LightInCloth, KitSheets): off, the kit is the one of always;
## on, no sheet gives back more light than it takes, its sheets follow the place as the wood does,
## and a lamp burns only in the copy the land put it in.

const SHARED := "res://assets/art/shaders/kit_sheet_light.gdshaderinc"
const SHADERS := "res://assets/art/shaders/"
const TODAY := "res://assets/art/shaders/storybook_linen.gdshader"
const LAMP := Vector4(0.2, 0.6, 0.1, 0.7)
const ABOUT := {"look": "hide", "lamp": [0.2, 0.6, 0.1, 0.7]}
const TOLERANCE := 0.0001

var _was_on := false


func before_test() -> void:
	_was_on = LightInCloth.is_on()


func after_test() -> void:
	LightInCloth.use(_was_on)
	KitSurface.set_place_atlas("")
	KitSurface.set_weather(0.0, 0.0)


## One triangle for each name, painted with a material of that name.
func _model(names: Array[String]) -> ArrayMesh:
	var made := ArrayMesh.new()
	for label in names:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3.ZERO, Vector3.RIGHT, Vector3.UP])
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var paint := StandardMaterial3D.new()
		paint.resource_name = label
		paint.albedo_texture = PlaceholderTexture2D.new()
		made.surface_set_material(made.get_surface_count() - 1, paint)
	return made


func _tent(about := ABOUT, inked := true) -> ArrayMesh:
	var made := _model(["M_HP_FloeWood", KitSheets.SHEET_MATERIAL, KitLibrary.SOLID_MATERIAL])
	var today := _model([KitLibrary.SOLID_MATERIAL, "M_HP_FloeWood"])
	KitSheets.dress(made, today, about, "", inked)
	return made


func _lamp(at: Vector3) -> OmniLight3D:
	var made := auto_free(OmniLight3D.new()) as OmniLight3D
	made.position = at
	made.light_color = Color("#FFB060")
	made.light_energy = 2.0
	return made


func test_it_is_off_until_someone_asks() -> void:
	LightInCloth.use(false)
	assert_bool(LightInCloth.is_on()).is_false()
	assert_str(LightInCloth.ARGUMENT).is_not_equal(LightInMatter.ARGUMENT)


func test_off_the_kit_loads_the_model_of_today_and_nothing_else() -> void:
	LightInCloth.use(false)
	for level in 3:
		var name := "floe_small_tent%s" % KitLibrary.LOD_SUFFIXES[level]
		var path := KitLibrary.ROOT + "floe/floe_small_tent/%s.glb" % name
		var mesh := KitLibrary.mesh("floe_small_tent", level)
		assert_object(mesh).is_same(LandDressing.mesh_from_scene(path))
		assert_bool(mesh.has_meta(KitSheets.LAMP)).is_false()
		for i in mesh.get_surface_count():
			var paint := mesh.surface_get_material(i)
			assert_str(paint.resource_name).is_not_equal(KitSheets.SHEET_MATERIAL)


func test_off_the_washing_keeps_its_shader() -> void:
	LightInCloth.use(false)
	var line := _model([KitCloth.CLOTH_MATERIAL])
	KitCloth.dress(line)
	assert_str((line.surface_get_material(0) as ShaderMaterial).shader.resource_path).is_equal(
		TODAY
	)
	LightInCloth.use(true)
	line = _model([KitCloth.CLOTH_MATERIAL])
	KitCloth.dress(line)
	assert_object(line.surface_get_material(0)).is_same(KitSheets.washing())


func test_off_copies_and_lamps_are_those_of_today() -> void:
	LightInCloth.use(false)
	var copies := MultiMesh.new()
	copies.transform_format = MultiMesh.TRANSFORM_3D
	copies.mesh = _model([KitLibrary.SOLID_MATERIAL])
	KitSheets.prepare(copies, [Transform3D.IDENTITY])
	assert_bool(copies.use_custom_data).is_false()
	assert_array(copies.get_meta_list()).is_empty()


func test_no_sheet_makes_light() -> void:
	for look: String in ["canvas", "linen", "hide", "wool", "paper", "washing"]:
		var values := KitSheets.look(look)
		var thick := float(values["layer_thickness"])
		var loose := float(values["loose_light"])
		for red: float in [0.0, 0.02, 0.3, 0.8, 1.0]:
			for blue: float in [0.0, 0.05, 0.5, 1.0]:
				for layers: float in [0.2, 1.0, 3.0, 40.0]:
					var paint := Vector3(red, 0.4, blue)
					var through := KitSheets.crossing(paint, thick, loose, layers)
					assert_bool(through.is_finite()).is_true()
					for i in 3:
						var kept := clampf(paint[i], KitSheets.PAINT_LOW, KitSheets.PAINT_HIGH)
						assert_float(through[i]).is_greater_equal(0.0)
						assert_float(kept + KitSheets.MOST * through[i]).is_less_equal(1.0001)


func test_more_layers_let_less_light_through() -> void:
	var before := INF
	for layers: float in [1.0, 2.0, 4.0, 8.0]:
		var now := KitSheets.crossing(Vector3(0.6, 0.4, 0.3), 1.8, 0.05, layers).y
		assert_float(now).is_less(before)
		before = now


func test_the_limit_of_the_energy_keeps_the_hue() -> void:
	# A paint so pale that the limit is at work: the channels are scaled together.
	var free := KitSheets.crossing(Vector3(0.6, 0.5, 0.4), 0.9, 0.1)
	var held := KitSheets.crossing(Vector3(0.95, 0.5, 0.4), 0.9, 0.1)
	assert_float(held.y / held.z).is_equal_approx(free.y / free.z, 0.01)


func test_script_and_shader_have_the_same_numbers() -> void:
	var code := FileAccess.get_file_as_string(SHARED)
	assert_str(code).contains("SHEET_MOST = %s;" % KitSheets.MOST)
	assert_str(code).contains(
		"SHEET_PAINT = vec2(%s, %s);" % [KitSheets.PAINT_LOW, KitSheets.PAINT_HIGH]
	)


func test_every_value_of_the_looks_is_known_to_the_shader() -> void:
	for look: String in ["canvas", "linen", "hide", "wool", "paper", "washing"]:
		var path := KitSheets.WASHING_SHADER if look == "washing" else KitSheets.SHADER
		var code := FileAccess.get_file_as_string(path) + FileAccess.get_file_as_string(SHARED)
		var values := KitSheets.look(look)
		assert_dict(values).is_not_empty()
		for value: String in values:
			if value != "lamp_seen":
				assert_str(code).contains(" %s" % value)


func test_no_other_shader_takes_the_place_of_the_lamp() -> void:
	for file in DirAccess.get_files_at(SHADERS):
		if not file.contains(".gdshader") or file.ends_with(".uid"):
			continue
		var path := SHADERS + file
		if path != SHARED:
			var code := FileAccess.get_file_as_string(path)
			assert_str(code).not_contains("instance_index(10)")
			assert_str(code).not_contains("instance_index(11)")


func test_a_companion_wears_the_materials_of_today() -> void:
	var tent := _tent()
	assert_str(tent.surface_get_material(0).resource_name).is_equal("M_HP_FloeWood")
	assert_object((tent.surface_get_material(0) as BaseMaterial3D).albedo_texture).is_not_null()
	var sheet := tent.surface_get_material(1) as ShaderMaterial
	assert_str(sheet.shader.resource_path).is_equal(KitSheets.SHADER)
	assert_object(sheet.next_pass).is_same(LandDressing.ink_material())
	var far := _tent(ABOUT, false).surface_get_material(1)
	assert_object(far.next_pass).is_null()


func test_sheets_with_one_atlas_and_one_look_share_a_material() -> void:
	var today := _model([KitLibrary.SOLID_MATERIAL])
	var first := _model([KitSheets.SHEET_MATERIAL])
	var second := _model([KitSheets.SHEET_MATERIAL])
	var other := _model([KitSheets.SHEET_MATERIAL])
	KitSheets.dress(first, today, {"look": "canvas"}, "", false)
	KitSheets.dress(second, today, {"look": "canvas"}, "", false)
	KitSheets.dress(other, today, {"look": "wool"}, "", false)
	assert_object(first.surface_get_material(0)).is_same(second.surface_get_material(0))
	assert_object(first.surface_get_material(0)).is_not_same(other.surface_get_material(0))


func test_a_sheet_that_is_not_of_the_atlas_keeps_its_own_paint() -> void:
	var today := _model([KitLibrary.SOLID_MATERIAL, "M_own"])
	var own := today.surface_get_material(1) as StandardMaterial3D
	own.albedo_color = Color.RED
	var sail := _model([KitSheets.SHEET_MATERIAL])
	var about := {"look": "canvas", "paint": "M_own", "shader": {"own_reach": 0.2}}
	KitSheets.dress(sail, today, about, "", true)
	KitSurface.set_place_atlas("floe")
	var paint := sail.surface_get_material(0) as ShaderMaterial
	assert_object(paint.get_shader_parameter("albedo_atlas")).is_same(own.albedo_texture)
	assert_vector(paint.get_shader_parameter("paint_gain")).is_equal(Vector3(1.0, 0.0, 0.0))
	assert_float(paint.get_shader_parameter("own_reach")).is_equal(0.2)
	assert_object(paint.next_pass).is_same(LandDressing.ink_material())


func test_sheets_follow_the_atlas_and_the_weather_of_the_place() -> void:
	var sheet := _tent().surface_get_material(1) as ShaderMaterial
	KitSurface.set_place_atlas("floe")
	KitSurface.set_weather(0.3, 0.9)
	assert_str((sheet.get_shader_parameter("albedo_atlas") as Texture2D).resource_path).contains(
		"floe_kit"
	)
	assert_float(sheet.get_shader_parameter("frost")).is_equal_approx(0.9, TOLERANCE)
	assert_float(sheet.get_shader_parameter("grime")).is_equal_approx(0.3, TOLERANCE)


func test_a_lamp_moves_in_a_turned_and_larger_copy() -> void:
	var host := auto_free(Node3D.new()) as Node3D
	var tent := MeshInstance3D.new()
	tent.mesh = _tent()
	tent.transform = Transform3D(
		Basis(Vector3.UP, 1.0).scaled(Vector3.ONE * 1.5), Vector3(4.0, 1.0, 2.0)
	)
	host.add_child(tent)
	var spot := tent.transform * Vector3(LAMP.x, LAMP.y, LAMP.z)
	var near := _lamp(spot + Vector3(0.3, 0.0, 0.0))
	var street := _lamp(spot + Vector3(3.0, 0.0, 0.0))
	var lamps: Array[OmniLight3D] = [street, near]
	assert_array(KitSheets.nest(host, lamps)).is_equal([1])
	assert_vector(near.position).is_equal_approx(spot, Vector3.ONE * TOLERANCE)
	assert_vector(street.position).is_equal(spot + Vector3(3.0, 0.0, 0.0))
	assert_float(street.light_energy).is_equal(2.0)
	assert_that(tent.get_instance_shader_parameter(&"lamp_inside")).is_equal(LAMP)


func test_only_the_copies_with_a_lamp_have_it_lit() -> void:
	var host := auto_free(Node3D.new()) as Node3D
	var spots: Array[Transform3D] = []
	var origin := Vector3(10.0, 0.0, 0.0)
	for i in 3:
		spots.append(Transform3D(Basis.IDENTITY, origin + Vector3(i * 5.0, 0.0, 0.0)))
	var groups: Array[MultiMeshInstance3D] = []
	for level in 2:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = _tent()
		KitSheets.prepare(many, spots, origin)
		assert_bool(many.use_custom_data).is_true()
		many.instance_count = spots.size()
		var group := MultiMeshInstance3D.new()
		group.multimesh = many
		group.position = origin
		host.add_child(group)
		groups.append(group)
	var middle := spots[1] * Vector3(LAMP.x, LAMP.y, LAMP.z)
	var lamps: Array[OmniLight3D] = [_lamp(middle + Vector3(0.0, 0.2, 0.0))]
	assert_array(KitSheets.nest(host, lamps)).is_equal([0])
	for group in groups:
		# Negative: each copy looks at its own number.
		var inside: Vector4 = group.get_instance_shader_parameter(&"lamp_inside")
		assert_float(inside.w).is_equal_approx(-LAMP.w, TOLERANCE)


func test_the_place_around_stays_as_bright_as_the_layout_asks() -> void:
	var lamp := _lamp(Vector3(LAMP.x, LAMP.y, LAMP.z))
	lamp.light_color = Color.WHITE
	var host := auto_free(Node3D.new()) as Node3D
	var tent := MeshInstance3D.new()
	tent.mesh = _tent()
	host.add_child(tent)
	var lamps: Array[OmniLight3D] = [lamp]
	KitSheets.nest(host, lamps)
	var out := lamp.light_color.srgb_to_linear()
	var bright := Vector3(out.r, out.g, out.b).dot(KitSheets.LUMA) * lamp.light_energy
	assert_float(bright).is_equal_approx(2.0, 0.001)
	assert_float(out.r).is_greater(out.b)


func test_a_lamp_behind_a_sheet_has_no_painted_flame() -> void:
	var data := {
		"lamps": [[0.0, 0.0, 0.5, "#FFB45C", 1.0, 6.0]],
		"objects": [{"k": "floe_hide_lantern", "x": 0.0, "z": 0.0, "yaw": 0.0}]
	}
	for on: bool in [false, true]:
		LightInCloth.use(on)
		var host := auto_free(Node3D.new()) as Node3D
		var tent := MeshInstance3D.new()
		tent.mesh = _tent({"look": "hide", "lamp": [0.0, 0.4, 0.0, 0.2]})
		host.add_child(tent)
		var village := VillageLights.build(
			host, data, func(_x: float, _z: float) -> float: return 0
		)
		var lamp := village.find_children("*", "OmniLight3D", false, false)[0] as OmniLight3D
		assert_float(lamp.position.y).is_equal_approx(0.4 if on else 0.5, TOLERANCE)
		assert_array(village._nested).is_equal([0] if on else [])
