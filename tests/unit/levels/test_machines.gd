extends GdUnitTestSuite
## The great machines of the lands (design/mechanics/macchine.md): parts, what using them does
## and what the save remembers.

const KINDS: Array[String] = [
	"marsh_stilt_dredger",
	"forest_listening_horn",
	"field_wind_wagon",
	"mountain_tip_bridge",
	"coast_moon_mirror",
	"floe_sledge_house",
	"hold_correcting_engine",
	"hold_archive_carousel",
	"hold_arch_bookhoist",
]


func _machine(kind: String, state: MachineState, stores: Stores) -> Machine:
	var machine := Machine.create(kind, "test_" + kind, state, stores)
	add_child(auto_free(machine))
	machine.set_physics_process(false)
	return machine


func _finish(machine: Machine) -> void:
	for i in 600:
		machine.advance(0.1)


func test_every_machine_has_its_body_and_parts() -> void:
	for kind in KINDS:
		var machine := _machine(kind, MachineState.new(), Stores.new())
		var meshes := machine.find_children("*", "MeshInstance3D", true, false)
		for node in meshes:
			(
				assert_object((node as MeshInstance3D).mesh)
				. override_failure_message(kind)
				. is_not_null()
			)
		var parts: Dictionary = Machine.data()[kind]["parts"]
		for part: String in parts:
			assert_object(machine.find_child(part, true, false)).is_not_null()


func test_the_surfaces_are_made_of_their_matter() -> void:
	var machine := _machine("hold_correcting_engine", MachineState.new(), Stores.new())
	var seen: Dictionary[String, bool] = {}
	for node in machine.find_children("*", "MeshInstance3D", true, false):
		var mesh := (node as MeshInstance3D).mesh
		for i in mesh.get_surface_count():
			var material := mesh.surface_get_material(i) as StandardMaterial3D
			if material != null and material.resource_name.begins_with("m_"):
				seen[material.resource_name] = true
				assert_bool(material.vertex_color_use_as_albedo).is_true()
	assert_array(seen.keys()).contains(["m_stone", "m_iron", "m_brass", "m_glass", "m_ink"])


func test_the_lever_lowers_the_bridge_and_the_save_keeps_it() -> void:
	var state := MachineState.new()
	var machine := _machine("mountain_tip_bridge", state, Stores.new())
	assert_float(machine.value_of("span")).is_equal(-20.0)
	assert_bool(machine.use()).is_true()
	_finish(machine)
	assert_float(machine.value_of("span")).is_equal(0.0)
	var loaded := MachineState.new()
	loaded.load_state(state.save_state())
	var again := _machine("mountain_tip_bridge", loaded, Stores.new())
	assert_float(again.value_of("span")).is_equal(0.0)


func test_the_correcting_engine_erases_the_wall_once() -> void:
	var machine := _machine("hold_correcting_engine", MachineState.new(), Stores.new())
	assert_bool(machine.use()).is_true()
	_finish(machine)
	assert_float(machine.value_of("wall")).is_equal(-2.9)
	assert_bool(machine.use()).is_false()


func test_the_archive_gives_paper_on_the_third_turn_only() -> void:
	var stores := Stores.new()
	var machine := _machine("hold_archive_carousel", MachineState.new(), stores)
	for i in 4:
		machine.use()
		_finish(machine)
	assert_int(stores.materials.get(&"paper", 0)).is_equal(4)
	assert_float(machine.value_of("drum")).is_equal(180.0)


func test_the_dredger_gives_clay_once_until_a_rest() -> void:
	var stores := Stores.new()
	var state := MachineState.new()
	var machine := _machine("marsh_stilt_dredger", state, stores)
	assert_bool(machine.use()).is_true()
	_finish(machine)
	_finish(machine)
	assert_float(machine.value_of("boom")).is_equal(0.0)
	assert_bool(machine.use()).is_false()
	state.rested([machine.key])
	assert_bool(machine.use()).is_true()
	assert_int(stores.materials.get(&"clay", 0)).is_equal(6)


func test_the_mirror_waits_for_the_moon_and_shows_what_is_hidden() -> void:
	var hidden: Node3D = auto_free(Node3D.new())
	hidden.visible = false
	hidden.add_to_group(Machine.MOON_GROUP)
	add_child(hidden)
	var machine := _machine("coast_moon_mirror", MachineState.new(), Stores.new())
	machine.night_probe = func() -> bool: return false
	assert_bool(machine.use()).is_false()
	machine.night_probe = func() -> bool: return true
	assert_bool(machine.use()).is_true()
	assert_bool(hidden.visible).is_true()


func test_the_horn_turns_towards_what_there_is_to_hear() -> void:
	var sound: Node3D = auto_free(Node3D.new())
	add_child(sound)
	sound.global_position = Vector3(10.0, 0.0, 0.0)
	sound.add_to_group(Machine.HINT_GROUP)
	var machine := _machine("forest_listening_horn", MachineState.new(), Stores.new())
	assert_bool(machine.use()).is_true()
	_finish(machine)
	assert_float(machine.value_of("turntable")).is_equal_approx(90.0, 0.1)


func test_the_wind_wagon_rolls_there_and_back() -> void:
	var machine := _machine("field_wind_wagon", MachineState.new(), Stores.new())
	machine.destination = Vector3(20.0, 0.0, 0.0)
	machine.use()
	_finish(machine)
	assert_vector(machine.position).is_equal(Vector3(20.0, 0.0, 0.0))
	machine.use()
	_finish(machine)
	assert_vector(machine.position).is_equal(Vector3.ZERO)
