extends GdUnitTestSuite

const LANDS := [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold"
]
const KINDS := ["bundle", "basket", "long_case", "trunk", "casket", "page_case", "cache"]


func test_every_land_has_its_containers_and_they_open() -> void:
	for land: String in LANDS:
		for kind: String in KINDS:
			var model: ContainerModel = auto_free(ContainerModel.create(land + "_" + kind))
			assert_object(model).is_not_null()
			add_child(model)
			assert_bool(model.can_open()).is_true()
			assert_float(model.open_time()).is_between(1.0, 4.5)


func test_cache_signs_stand_still() -> void:
	for land: String in LANDS:
		var model: ContainerModel = auto_free(ContainerModel.create(land + "_cache_sign"))
		assert_object(model).is_not_null()
		assert_bool(model.can_open()).is_false()


func test_every_surface_has_a_material_of_the_game() -> void:
	for land: String in LANDS:
		for kind: String in KINDS + ["cache_sign"]:
			var model: ContainerModel = auto_free(ContainerModel.create(land + "_" + kind))
			for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
				# The light round the lid is not a surface.
				if mesh.get_parent() is ContainerGlow:
					continue
				for i in mesh.mesh.get_surface_count():
					var material := mesh.get_active_material(i)
					(
						assert_bool(
							(
								material.resource_path.contains("surfaces")
								or material.next_pass != null
							)
						)
						. is_true()
					)


func test_value_trim_shows_only_when_asked() -> void:
	var plain: ContainerModel = auto_free(ContainerModel.create("stillmere_trunk"))
	var copper: ContainerModel = auto_free(ContainerModel.create("stillmere_trunk", &"copper"))
	assert_bool((plain.find_child("Tier_copper", true, false) as Node3D).visible).is_false()
	assert_bool((copper.find_child("Tier_copper", true, false) as Node3D).visible).is_true()
	assert_bool((copper.find_child("Tier_iron", true, false) as Node3D).visible).is_false()
