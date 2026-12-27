extends GdUnitTestSuite
## Rooms one can walk in: nothing loose before the doors or above the ceiling, the land behind the
## glass, a direction for the relief of the walls (Valerio, 27/12/2026).

const DOOR_CLEAR := 0.9
const ON_THE_FLOOR := 0.2


func _rooms() -> Dictionary:
	return InteriorRoom.load_data()["rooms"]


func test_nothing_loose_stands_before_a_door() -> void:
	var found: Array[String] = []
	var rooms := _rooms()
	for id: String in rooms:
		for exit: Dictionary in rooms[id]["exits"]:
			var door := Vector3(exit["at"][0], exit["at"][1], exit["at"][2])
			for prop: Dictionary in rooms[id]["props"]:
				var away := Vector3(prop["pos"][0], prop["pos"][1], prop["pos"][2]) - door
				if absf(away.y) < ON_THE_FLOOR and Vector2(away.x, away.z).length() < DOOR_CLEAR:
					found.append("%s: %s" % [id, prop["name"]])
	assert_array(found).is_empty()


func test_nothing_loose_is_above_the_ceiling() -> void:
	var found: Array[String] = []
	var rooms := _rooms()
	for id: String in rooms:
		for prop: Dictionary in rooms[id]["props"]:
			if float(prop["pos"][1]) > float(rooms[id]["size"][2]) + 0.3:
				found.append("%s: %s" % [id, prop["name"]])
	assert_array(found).is_empty()


func test_every_land_has_its_view_behind_the_glass() -> void:
	var rooms := _rooms()
	for id: String in rooms:
		var mood := InteriorRoom.mood_of(StringName(id))
		assert_bool(InteriorRoom.VIEWS.has(mood.get("view", ""))).is_true()


func test_windows_show_the_land_and_walls_know_where_the_light_is() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room.with_environment = false
	assert_bool(room.build(&"cd_a_frame", InteriorRoom.load_data())).is_true()
	var lands: Array[int] = []
	for mesh: MeshInstance3D in room.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.get_surface_override_material_count():
			var glass := mesh.get_surface_override_material(i) as ShaderMaterial
			if glass != null and glass.shader.resource_path.ends_with("interior_window.gdshader"):
				lands.append(int(glass.get_shader_parameter(&"land")))
	assert_array(lands).is_not_empty()
	assert_array(lands).contains([InteriorRoom.VIEWS["cedar_deep"][0]])
	var wall := room.find_child("WallBack", true, false) as MeshInstance3D
	var key: Vector4 = wall.get_instance_shader_parameter(&"key_fire")
	assert_float(key.w).is_greater(0.0)
