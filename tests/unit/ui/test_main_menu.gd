extends GdUnitTestSuite

const MENU := preload("res://src/ui/menu/main_menu.tscn")


func test_every_land_of_the_menu_exists() -> void:
	assert_bool(ResourceLoader.exists(MainMenu.START_LAND)).is_true()
	for land: Array in MainMenu.TEST_LANDS:
		assert_bool(ResourceLoader.exists(land[1])).is_true()
		assert_str(tr(land[0])).is_not_equal(land[0])


func test_the_menu_offers_only_the_harbour() -> void:
	var menu: MainMenu = auto_free(MENU.instantiate())
	add_child(menu)
	var texts := menu.find_children("*", "Button", true, false).map(
		func(button: Button) -> String: return button.text
	)
	for land: Array in MainMenu.TEST_LANDS:
		assert_array(texts).not_contains([land[0]])
	assert_array(texts).not_contains(["UI.MENU.NEW_GAME", "UI.MENU.LOAD"])


func test_continue_goes_only_to_a_rest_in_the_harbour() -> void:
	var saves := SaveService.new(create_temp_dir("menu_saves"))
	saves.save_slot(1, {"journey": {"land": MainMenu.START_LAND}})
	assert_int(MainMenu.harbour_slot(saves)).is_equal(-1)
	saves.save_slot(2, {"journey": {"land": MainMenu.HARBOUR}})
	assert_int(MainMenu.harbour_slot(saves)).is_equal(2)


func test_the_menu_starts_on_the_harbour() -> void:
	var menu: MainMenu = auto_free(MENU.instantiate())
	add_child(menu)
	await await_idle_frame()
	await await_idle_frame()
	var focused := get_viewport().gui_get_focus_owner() as Button
	assert_object(focused).is_not_null()
	assert_str(focused.text).is_equal("UI.MENU.HARBOUR")
	assert_bool(ResourceLoader.exists(MainMenu.HARBOUR)).is_true()


func test_a_new_game_forgets_what_was_done() -> void:
	var before := GameSession.collect_state()
	GameSession.story.pim_guides = true
	GameSession.bestiary.add_line(&"hodag", &"smell")
	GameSession.new_game()
	assert_bool(GameSession.story.pim_guides).is_false()
	assert_bool(GameSession.bestiary.has_line(&"hodag", &"smell")).is_false()
	GameSession.apply_state(before)


func test_picture_options_are_kept() -> void:
	var path := create_temp_dir("graphics").path_join("settings.cfg")
	var mine := GraphicsSettings.new(path)
	mine.quality = GraphicsSettings.Quality.LOW
	mine.render_scale = 2
	mine.vsync = false
	mine.save()
	var read := GraphicsSettings.new(path)
	read.load_saved()
	assert_int(read.quality).is_equal(GraphicsSettings.Quality.LOW)
	assert_int(read.render_scale).is_equal(2)
	assert_bool(read.vsync).is_false()


func test_who_never_chose_gets_the_picture_the_game_starts_with_now() -> void:
	var path := create_temp_dir("graphics").path_join("old.cfg")
	var config := ConfigFile.new()
	config.set_value(GraphicsSettings.SECTION, "render_scale", 0)
	config.set_value(GraphicsSettings.SECTION, "upscaler", GraphicsSettings.Upscaler.SHARP)
	config.save(path)
	var read := GraphicsSettings.new(path)
	read.load_saved()
	assert_float(GraphicsSettings.SCALES[read.render_scale]).is_equal(0.67)
	assert_int(read.upscaler).is_equal(GraphicsSettings.Upscaler.TEMPORAL)
	# Chosen from now on, the whole picture stays.
	read.render_scale = 0
	read.upscaler = GraphicsSettings.Upscaler.SHARP
	read.save()
	var again := GraphicsSettings.new(path)
	again.load_saved()
	assert_int(again.render_scale).is_equal(0)
	assert_int(again.upscaler).is_equal(GraphicsSettings.Upscaler.SHARP)


func test_a_land_may_ask_for_a_smaller_shadow_map() -> void:
	var settings := GraphicsSettings.new()
	var land: StillmereWorld = auto_free(StillmereWorld.new())
	assert_int(settings.shadow_map_size()).is_equal(4096)
	assert_int(settings.shadow_map_size(land)).is_equal(4096)
	land.shadow_map_size = 2048
	assert_int(settings.shadow_map_size(land)).is_equal(2048)
	settings.quality = GraphicsSettings.Quality.LOW
	assert_int(settings.shadow_map_size()).is_equal(2048)


func test_impossible_values_are_brought_back_in_range() -> void:
	var path := create_temp_dir("graphics").path_join("broken.cfg")
	var config := ConfigFile.new()
	config.set_value(GraphicsSettings.SECTION, "window_size", 99)
	config.set_value(GraphicsSettings.SECTION, "max_fps", -3)
	config.save(path)
	var read := GraphicsSettings.new(path)
	read.load_saved()
	assert_int(read.window_size).is_equal(GraphicsSettings.SIZES.size() - 1)
	assert_int(read.max_fps).is_equal(0)


func test_a_press_moves_to_the_next_value_and_closing_saves() -> void:
	var path := create_temp_dir("graphics").path_join("screen.cfg")
	var screen := GraphicsScreen.new()
	screen.settings = GraphicsSettings.new(path)
	screen.settings.render_scale = 0
	screen.page = &"performance"
	add_child(screen)
	screen.cycle(&"render_scale")
	assert_str(screen.value_text(&"render_scale")).is_equal("85%")
	assert_float(get_viewport().scaling_3d_scale).is_equal_approx(0.85, 0.001)
	screen.close()
	get_viewport().scaling_3d_scale = 1.0
	get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	var read := GraphicsSettings.new(path)
	read.load_saved()
	assert_int(read.render_scale).is_equal(1)


func test_the_pause_menu_stops_and_restarts_the_game() -> void:
	var pause: PauseMenu = auto_free(PauseMenu.new())
	add_child(pause)
	pause.open()
	assert_bool(get_tree().paused).is_true()
	assert_bool(pause.is_open()).is_true()
	pause.close()
	assert_bool(get_tree().paused).is_false()


func test_the_new_hints_are_in_the_catalog_and_leave_on_their_own() -> void:
	for id: StringName in [&"sling", &"sling_ammo", &"passage"]:
		var hint := GameSession.hints.get_hint(id)
		assert_object(hint).is_not_null()
		assert_float(hint.seconds).is_greater(0.0)
