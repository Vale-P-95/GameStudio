extends GdUnitTestSuite
## The playtest stopwatch (I-96, onboarding-15-minuti.md, section 7).

const FOLDER := "user://test_playtest"

var _watch: PlaytestStopwatch


func before_test() -> void:
	_watch = PlaytestStopwatch.new()
	_watch.folder = FOLDER
	_watch.show_clock = false
	add_child(_watch)


func after_test() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(_watch.file_path()))
	_watch.queue_free()


func test_first_events_are_noted_once_and_written_to_disk() -> void:
	_watch.elapsed = 75.0
	Events.page_line_unlocked.emit(&"hodag", &"tracks")
	_watch.elapsed = 90.0
	Events.page_line_unlocked.emit(&"hodag", &"smell")
	assert_float(_watch.events["first_page_line"]).is_equal(75.0)
	var text := FileAccess.get_file_as_string(_watch.file_path())
	var parsed: Dictionary = JSON.parse_string(text)
	assert_float(float(parsed["events"]["first_page_line"])).is_equal(75.0)


func test_a_fight_runs_from_the_first_lock_on_to_the_yield() -> void:
	var creature: Creature = auto_free(Creature.new())
	creature.data = load("res://src/resources/creatures/hodag.tres")
	_watch.elapsed = 500.0
	Events.lock_on_changed.emit(creature)
	_watch.elapsed = 620.0
	Events.creature_yielded.emit(&"hodag")
	assert_float(_watch.fight_time("hodag")).is_equal(120.0)
	assert_float(_watch.fight_time("kappa")).is_equal(-1.0)
