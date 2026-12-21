extends GdUnitTestSuite

const STATE_SCRIPT := preload("res://src/levels/stillmere/stillmere_arena_state.gd")


func test_inkwells_start_alive() -> void:
	var state: StillmereArenaState = auto_free(STATE_SCRIPT.new())
	assert_str(String(state.inkwell_state("S06i"))).is_equal("alive")


func test_setting_quiet_emits_once() -> void:
	var state: StillmereArenaState = auto_free(STATE_SCRIPT.new())
	var seen: Array = []
	state.inkwell_changed.connect(func(id: String, st: StringName) -> void: seen.append([id, st]))
	state.set_inkwell_state("S06i", StillmereArenaState.QUIET)
	state.set_inkwell_state("S06i", StillmereArenaState.QUIET)
	assert_array(seen).has_size(1)
	assert_str(String(state.inkwell_state("S06i"))).is_equal("quiet")


func test_state_round_trips_through_save() -> void:
	var state: StillmereArenaState = auto_free(STATE_SCRIPT.new())
	state.set_inkwell_state("S08f", StillmereArenaState.QUIET)
	var saved := state.save_state()
	var other: StillmereArenaState = auto_free(STATE_SCRIPT.new())
	other.load_state(saved)
	assert_str(String(other.inkwell_state("S08f"))).is_equal("quiet")
	assert_str(String(other.inkwell_state("S10i"))).is_equal("alive")
