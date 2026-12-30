extends GdUnitTestSuite
## Health bar and small map, shown or put away from the options.

const PATH := "user://test_hud_settings.cfg"


func after_test() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func test_a_choice_is_kept() -> void:
	var mine := HudSettings.new(PATH)
	mine.toggle(&"vitals")
	var read := HudSettings.new(PATH)
	read.load_saved()
	assert_bool(read.vitals).is_false()
	assert_bool(read.minimap).is_true()


func test_the_hud_puts_them_away_at_once() -> void:
	var kept := GameSession.hud
	GameSession.hud = HudSettings.new(PATH)
	var hud: Hud = auto_free(Hud.new())
	add_child(hud)
	GameSession.hud.toggle(&"vitals")
	GameSession.hud.toggle(&"minimap")
	var maps := hud.find_children("*", "Minimap", true, false)
	assert_bool((maps[0] as Minimap).visible).is_false()
	var lines := hud.find_children("*", "InkLines", true, false)
	assert_bool((lines[0] as InkLines).is_visible_in_tree()).is_false()
	GameSession.hud = kept
