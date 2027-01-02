extends GdUnitTestSuite
## The harbour opened from the menu, as it is played: one pause menu, sounds that start, steps that
## know the ground, the chosen camera and the rest by the fire of the inn.

const SETTLE := 40
## A plank in the middle of the rope bridge, clear of the grass at both ends.
const BRIDGE := Vector3(-5.2, 22.4, -52.0)
## Sand of the reef between the rocks, too high for the prints unless the ground is asked, how far
## she walks on it (m) and the ticks she has.
const REEF_SAND := Vector3(-32.9, 0.6, -6.8)
const WALK := 2.5
const WALK_TICKS := 110


func _tidy(level: Node) -> void:
	get_tree().paused = false
	get_tree().current_scene = null
	level.queue_free()
	await get_tree().process_frame


func test_the_menu_opens_a_harbour_that_can_be_played() -> void:
	var level := PlayKit.open_land(get_tree(), MainMenu.HARBOUR) as NarrowsZone
	for tick in SETTLE:
		await get_tree().physics_frame
	var wren := level.player
	assert_bool(wren.is_on_floor()).is_true()
	assert_int(level.find_children("*", "PauseMenu", false, false).size()).is_equal(1)
	assert_int(level.views.size()).is_equal(CameraSettings.VIEWS.size())
	_hears_its_ground(level)
	_changes_camera(level)
	await _leaves_prints(level)
	await _rests_at_the_inn(level)
	await _tidy(level)


func _hears_its_ground(level: NarrowsZone) -> void:
	var sounding := 0
	for spot: AudioStreamPlayer3D in level.audio.find_children(
		"*", "AudioStreamPlayer3D", true, false
	):
		sounding += int(spot.playing)
	assert_int(sounding).is_greater(20)
	var floors := {
		"Spiaggia": &"wren_step_sand",
		"Banchina": &"wren_step_stone",
		"Promontorio": &"wren_step_grass",
		"Fondo della cava": &"wren_step_gravel",
	}
	for place: String in floors:
		var at := NarrowsPorto.point_of(level.data["luoghi"][place]["punto"])
		var step := PlayerSounds.step_for(level.ground_floor(at), false)
		assert_str(String(step)).override_failure_message(place).is_equal(String(floors[place]))
	assert_str(level.ground_floor(BRIDGE)).is_equal("wood")


func _changes_camera(level: NarrowsZone) -> void:
	var kept := GameSession.camera.path
	var was := GameSession.camera.view
	GameSession.camera.path = create_temp_dir("camera").path_join("s.cfg")
	GameSession.camera.view = 0
	GameSession.camera.step_view(1)
	assert_str(level.view.label).is_equal(level.views[1].label)
	GameSession.camera.path = kept
	GameSession.camera.view = was


## Nobody here tells the sand who walks: the level has to.
func _leaves_prints(level: NarrowsZone) -> void:
	var wren := level.player
	var sand := level.get_node("Sand") as HarbourSand
	wren.read_device_input = false
	wren.global_position = REEF_SAND
	for tick in SETTLE:
		await get_tree().physics_frame
	var before_it := sand.prints_left()
	for tick in WALK_TICKS:
		if wren.global_position.distance_to(REEF_SAND) > WALK:
			break
		wren.camera_rig.yaw = MovementMath.yaw_of(Vector3.RIGHT)
		wren.input.move = Vector2(0.0, -1.0)
		await get_tree().physics_frame
	wren.input.move = Vector2.ZERO
	wren.read_device_input = true
	assert_int(sand.prints_left() - before_it).is_greater(1)


func _rests_at_the_inn(level: NarrowsZone) -> void:
	var inn := level.get_node("HarbourRest") as HarbourRest
	var light := level.current_preset
	level.player.global_position = inn.spot + Vector3.UP * 0.1
	for tick in SETTLE:
		await get_tree().physics_frame
	assert_bool(inn.can_rest()).is_true()
	level.player.health.spend(10.0)
	var herbs := (level.get_node("HerbGarden") as HerbGarden).gathering.points
	assert_array(herbs).is_not_empty()
	herbs[0].set_taken(true)
	# The rest itself, without the save that PlayKit ties to the signal.
	for tie: Dictionary in level.rested.get_connections():
		level.rested.disconnect(tie["callable"])
	inn.rest()
	assert_float(level.player.health.ratio()).is_equal(1.0)
	assert_bool(herbs[0].taken).is_false()
	assert_str(level.current_preset).is_not_equal(light)
