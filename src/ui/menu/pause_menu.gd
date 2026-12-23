## Esc or Start while playing: resume, options, back to the main menu.
class_name PauseMenu
extends CanvasLayer

const MAIN_MENU := "res://src/ui/menu/main_menu.tscn"

var _column: VBoxContainer
var _first: Button
var _child: CanvasLayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 18
	visible = false
	_column = MenuSheet.build(self, Color(0.06, 0.04, 0.03, 0.55), "UI.PAUSE.TITLE", 520)
	_first = MenuSheet.button(_column, "UI.PAUSE.RESUME", close)
	MenuSheet.button(_column, "UI.MENU.GRAPHICS", _open.bind(GraphicsScreen))
	MenuSheet.button(_column, "UI.MENU.AUDIO", _open.bind(AudioScreen))
	MenuSheet.button(_column, "UI.MENU.CONTROLS", _open.bind(ControlsScreen))
	MenuSheet.button(_column, "UI.PAUSE.MENU", _leave)
	MenuSheet.button(_column, "UI.MENU.QUIT", func() -> void: get_tree().quit())
	_column.add_child(MenuFooter.create(true))


## True while the menu is on screen.
func is_open() -> bool:
	return visible


func open() -> void:
	UiSounds.play(self, "ui_open")
	visible = true
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_first.grab_focus()
	MenuSheet.reveal(_column)


func close() -> void:
	if visible:
		UiSounds.play(self, "ui_close")
	visible = false
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## The book stays shut while the menu is up.
func _input(event: InputEvent) -> void:
	if visible and not is_instance_valid(_child) and event.is_action_pressed("bestiary"):
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	var back := event.is_action_pressed("ui_cancel") and visible
	if not back and not event.is_action_pressed("pause"):
		return
	if not visible:
		# Another screen (book, dialogue, options) already holds the game.
		if get_tree().paused:
			return
		open()
	else:
		close()
	get_viewport().set_input_as_handled()


func _open(screen: Variant) -> void:
	_child = screen.new()
	_child.connect("closed", _first.grab_focus)
	get_tree().root.add_child(_child)


func _leave() -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file(MAIN_MENU)
