extends GdUnitTestSuite
## The lanterns of the harbour draw their shadows once: nothing in them sways in the wind.

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
## Leaves without TIME: the engine draws them once.
const STILL: Array[Shader] = [
	ShorePlants.STILL_LEAVES, ShorePlants.STILL_FLAT_LEAVES, ShorePlants.STILL_NEEDLES
]

var _level: NarrowsZone


func before() -> void:
	_level = (load(ZONE) as PackedScene).instantiate()
	_level.with_player = false
	get_tree().root.add_child(_level)


func after() -> void:
	_level.free()


func test_plants_in_reach_of_lanterns_cast_only_still_shadows() -> void:
	var lamps := LanternShade.lanterns_of(_level)
	assert_array(lamps).is_not_empty()
	var swaying: Array[String] = []
	var still := 0
	for lamp in lamps:
		var reach := LanternShade.reach_of(lamp)
		for drawn in _plants_drawn():
			if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				continue
			if not drawn.layers & lamp.shadow_caster_mask:
				continue
			if not reach.intersects(drawn.global_transform * drawn.get_aabb()):
				continue
			if _is_still(drawn):
				still += 1
			else:
				swaying.append(str(_level.get_path_to(drawn)))
	assert_array(swaying).is_empty()
	assert_int(still).is_greater(0)


func test_sun_draws_the_plants_and_not_their_still_twins() -> void:
	var sun := _level.sun
	var twins := 0
	for drawn in _plants_drawn():
		if drawn.name.begins_with(LanternShade.TWIN):
			twins += 1
			assert_int(drawn.layers & sun.shadow_caster_mask).is_equal(0)
			(
				assert_int(
					drawn.layers & (_level.get_node("OpenSky") as Light3D).shadow_caster_mask
				)
				. is_equal(0)
			)
		else:
			assert_int(drawn.layers & sun.shadow_caster_mask).is_not_equal(0)
	assert_int(twins).is_greater(0)


func _plants_drawn() -> Array[MeshInstance3D]:
	var all: Array[MeshInstance3D] = []
	for plants: ShorePlants in _level.find_children("*", "ShorePlants", true, false):
		for drawn in plants.get_children():
			if drawn is MeshInstance3D:
				all.append(drawn)
	return all


func _is_still(drawn: MeshInstance3D) -> bool:
	for i in drawn.mesh.get_surface_count():
		var worn := drawn.get_active_material(i) as ShaderMaterial
		if worn != null and not worn.shader in STILL:
			return false
	return true
