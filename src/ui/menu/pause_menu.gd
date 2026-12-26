## Esc or Start while playing: resume, options, back to the main menu.
class_name PauseMenu
extends CanvasLayer

const MAIN_MENU := "res://src/ui/menu/main_menu.tscn"

var _column: VBoxContainer
var _first: Button
var _child: Node
var _load: Button


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 18
	visible = false
	_column = MenuSheet.build(self, Color(0, 0, 0, 0.5), "UI.PAUSE.TITLE", 620)
	_first = MenuSheet.button(_column, "UI.PAUSE.RESUME", close)
	MenuSheet.button(_column, "UI.MENU.OPTIONS", _open_options)
	_load = MenuSheet.button(_column, "UI.PAUSE.LOAD", _ask.bind("UI.CONFIRM.LOAD", _reload))
	MenuSheet.button(_column, "UI.PAUSE.MENU", _ask.bind("UI.CONFIRM.MENU", _leave))
	MenuSheet.button(_column, "UI.MENU.QUIT", _ask.bind("UI.CONFIRM.QUIT", _quit))
	_column.add_child(MenuSheet.spacer(30))
	_column.add_child(MenuFooter.create(true))


## True while the menu is on screen.
func is_open() -> bool:
	return visible


func open() -> void:
	UiSounds.play(self, "ui_open")
	visible = true
	_load.visible = GameSession.save_service.has_slot(GameSession.active_slot)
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
	# Options or a question on top keep every press.
	if is_instance_valid(_child):
		return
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


func _open_options() -> void:
	var back := get_viewport().gui_get_focus_owner()
	var hub := OptionsHub.new()
	hub.closed.connect(
		func() -> void:
			_column.visible = true
			if is_instance_valid(back):
				back.grab_focus()
	)
	_column.visible = false
	_child = hub
	get_tree().root.add_child(hub)


## Every way out loses what happened since the last reading: ask first.
func _ask(question: String, yes: Callable) -> void:
	_child = ConfirmDialog.ask(self, question, yes)


## Back to the last reading of this game.
func _reload() -> void:
	if not GameSession.load_game():
		return
	get_tree().paused = false
	var land := GameSession.journey.land
	var spot: Variant = GameSession.journey.spot
	if land == "" or not ResourceLoader.exists(land):
		land = MainMenu.START_LAND
		spot = null
	var tree := get_tree()
	var old := tree.current_scene
	tree.root.remove_child(old)
	old.queue_free()
	ScreenFade.cover(tree).lift_over(PlayKit.open_land(tree, land, spot))


func _leave() -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file(MAIN_MENU)


func _quit() -> void:
	get_tree().quit()
