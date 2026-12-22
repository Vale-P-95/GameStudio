extends GdUnitTestSuite
## The conversation box (design/ui-ux/piano-interfaccia.md, section 3).

const SCRIPT := """
~ start
Boatman: Three nights of it.
A page turns.
- Show me the tracks
	Pim: This way.
- Stay inside
	Pim: I will follow.
=> END
"""


func test_lines_names_answers_and_end() -> void:
	var resource := DialogueManager.create_resource_from_text(SCRIPT)
	var balloon := DialogueBalloon.open(self, resource, "start")
	await _until(func() -> bool: return balloon.line_text() != "")
	assert_str(balloon.speaker()).is_equal("Boatman")
	balloon.advance()  # completes the typing
	balloon.advance()
	await _until(func() -> bool: return balloon.line_text() == "A page turns.")
	assert_str(balloon.speaker()).is_empty()
	assert_int(balloon.answers().size()).is_equal(2)
	balloon.advance()  # completes the typing, answers never advance by themselves
	balloon.advance()
	assert_str(balloon.line_text()).is_equal("A page turns.")
	await await_idle_frame()
	assert_object(get_viewport().gui_get_focus_owner()).is_same(balloon.answers()[0])
	balloon.answers()[1].pressed.emit()
	await _until(func() -> bool: return balloon.line_text() == "I will follow.")
	var done := [false]
	balloon.finished.connect(func() -> void: done[0] = true)
	balloon.advance()
	balloon.advance()
	await _until(func() -> bool: return done[0])
	assert_bool(done[0]).is_true()


func _until(condition: Callable) -> void:
	for _frame in 60:
		if condition.call():
			return
		await get_tree().process_frame
	fail("condition not reached")
