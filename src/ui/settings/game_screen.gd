## Options, "Game": the language, where the camera stands behind Wren and what stays on screen.
class_name GameScreen
extends CanvasLayer

signal closed

## Set by OptionsHub before the screen enters the tree.
var hub: OptionsHub

var _was_paused := false
var _language: Button
var _view: Button


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	var body := OptionsPage.build(self, &"game", "UI.OPTIONS.GAME", hub)
	_language = MenuSheet.row(body, "UI.OPTIONS.LANGUAGE", _next_language)
	_show_language()
	_view = MenuSheet.row(body, "UI.OPTIONS.CAMERA_VIEW", _next_view)
	_show_view()
	_add_hud_switch(body, "UI.OPTIONS.HEALTH_BAR", &"vitals")
	_add_hud_switch(body, "UI.OPTIONS.MINIMAP", &"minimap")
	OptionsPage.footer(body, close, hub)
	_was_paused = get_tree().paused
	get_tree().paused = true
	_language.grab_focus.call_deferred()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		close()


func close() -> void:
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


func _add_hud_switch(body: VBoxContainer, label: String, key: StringName) -> void:
	var row := MenuSheet.row(body, label, Callable())
	row.name = String(key)
	row.text = MenuSheet.on_off(GameSession.hud.get(key))
	row.pressed.connect(
		func() -> void:
			GameSession.hud.toggle(key)
			row.text = MenuSheet.on_off(GameSession.hud.get(key))
	)


func _next_language() -> void:
	GameSession.language.cycle()
	_show_language()


func _next_view() -> void:
	GameSession.camera.step_view()
	_show_view()


func _show_view() -> void:
	_view.text = CameraSettings.VIEWS[GameSession.camera.view]


func _show_language() -> void:
	_language.text = GameSession.language.display_name(GameSession.language.current())
