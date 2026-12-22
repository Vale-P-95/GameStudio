## Stack of menu screens: only the top one takes focus and clicks, "back"
## closes it and focus returns to where it was.
class_name ScreenStack
extends CanvasLayer

## Emitted when the last screen has been closed.
signal emptied

var _screens: Array[Control] = []
var _focus: Array[Control] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 15


## Shows `screen` above the others and focuses `first` (or its first control).
func push(screen: Control, first: Control = null) -> void:
	var previous: Control = get_viewport().gui_get_focus_owner()
	if not _screens.is_empty():
		_enable(_screens.back(), false)
	_screens.append(screen)
	_focus.append(previous)
	add_child(screen)
	var target := first if first != null else screen.find_next_valid_focus()
	if target != null:
		target.grab_focus()


## Closes the top screen.
func pop() -> void:
	if _screens.is_empty():
		return
	var screen: Control = _screens.pop_back()
	var previous: Control = _focus.pop_back()
	remove_child(screen)
	screen.queue_free()
	if _screens.is_empty():
		emptied.emit()
	else:
		_enable(_screens.back(), true)
	if is_instance_valid(previous) and previous.is_inside_tree():
		previous.grab_focus()


## The screen that takes input, or null.
func top() -> Control:
	return null if _screens.is_empty() else _screens.back()


func _unhandled_input(event: InputEvent) -> void:
	if not _screens.is_empty() and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		pop()


static func _enable(screen: Control, on: bool) -> void:
	screen.focus_behavior_recursive = (
		Control.FOCUS_BEHAVIOR_INHERITED if on else Control.FOCUS_BEHAVIOR_DISABLED
	)
	screen.mouse_behavior_recursive = (
		Control.MOUSE_BEHAVIOR_INHERITED if on else Control.MOUSE_BEHAVIOR_DISABLED
	)
