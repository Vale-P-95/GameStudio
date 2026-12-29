extends GdUnitTestSuite
## Bookmarks, options tabs and questions of the menus.


func after_test() -> void:
	get_tree().paused = false


func test_bookmarks_offer_only_what_can_be_loaded_and_ask_before_overwriting() -> void:
	var saves := SaveService.new(create_temp_dir("slots"))
	saves.save_slot(1, {})
	var screen: SlotsScreen = auto_free(SlotsScreen.new(SlotsScreen.Mode.NEW))
	screen.saves = saves
	add_child(screen)
	var picked: Array[int] = []
	screen.chosen.connect(func(slot: int) -> void: picked.append(slot))
	screen._pick(0)
	assert_array(picked).is_equal([0])
	screen._pick(1)
	assert_array(picked).is_equal([0])
	var questions := screen.find_children("*", "ConfirmDialog", false, false)
	assert_int(questions.size()).is_equal(1)
	(questions[0] as ConfirmDialog).answer(true)
	assert_array(picked).is_equal([0, 1])


func test_a_question_runs_its_action_only_on_yes() -> void:
	var host: Node = auto_free(Node.new())
	add_child(host)
	var ran: Array[bool] = []
	ConfirmDialog.ask(host, "UI.CONFIRM.QUIT", func() -> void: ran.append(true)).answer(false)
	assert_array(ran).is_empty()
	ConfirmDialog.ask(host, "UI.CONFIRM.QUIT", func() -> void: ran.append(true)).answer(true)
	assert_array(ran).is_equal([true])


func test_every_options_tab_opens_and_leaving_one_closes_the_options() -> void:
	var hub := OptionsHub.new()
	add_child(hub)
	for tab: StringName in OptionsHub.TABS:
		hub.show_tab(tab)
		await await_idle_frame()
		assert_object(hub.screen).is_not_null()
		assert_bool(get_tree().paused).is_true()
	var closed: Array[bool] = []
	hub.closed.connect(func() -> void: closed.append(true))
	hub.screen.call("close")
	assert_array(closed).is_equal([true])
	assert_bool(get_tree().paused).is_false()
	await await_idle_frame()


func test_left_and_right_step_through_a_picture_setting() -> void:
	var screen: GraphicsScreen = auto_free(GraphicsScreen.new())
	screen.settings = GraphicsSettings.new(create_temp_dir("steps").path_join("s.cfg"))
	screen.settings.upscaler = GraphicsSettings.Upscaler.SHARP
	screen.page = &"performance"
	add_child(screen)
	var before := screen.value_text(&"antialiasing")
	screen.cycle(&"antialiasing", -1)
	assert_str(screen.value_text(&"antialiasing")).is_not_equal(before)
	screen.cycle(&"antialiasing", 1)
	assert_str(screen.value_text(&"antialiasing")).is_equal(before)
