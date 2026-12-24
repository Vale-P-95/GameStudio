## Picture options. Each line changes on press and is seen at once; the values
## are saved on close.
class_name GraphicsScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

## Injected in tests; GameSession's when left empty.
var settings: GraphicsSettings

var _was_paused := false
var _rows: Dictionary[StringName, Button] = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if settings == null:
		settings = GameSession.graphics
	var shade := Color(0.06, 0.04, 0.03, 0.93)
	var column := MenuSheet.build(self, shade, "UI.GRAPHICS.TITLE", 760)
	var lines: Dictionary[StringName, String] = {
		&"fullscreen": "UI.GRAPHICS.FULLSCREEN",
		&"window_size": "UI.GRAPHICS.WINDOW",
		&"auto": "UI.GRAPHICS.AUTO",
		&"quality": "UI.GRAPHICS.QUALITY",
		&"render_scale": "UI.GRAPHICS.SCALE",
		&"upscaler": "UI.GRAPHICS.UPSCALER",
		&"antialiasing": "UI.GRAPHICS.AA",
		&"vsync": "UI.GRAPHICS.VSYNC",
		&"max_fps": "UI.GRAPHICS.FPS",
	}
	for key in lines:
		var row := HBoxContainer.new()
		column.add_child(row)
		var label := UiKit.label(lines[key], 30)
		label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(label)
		_rows[key] = MenuSheet.button(row, "", cycle.bind(key))
		_rows[key].custom_minimum_size.x = UiKit.px(220)
	MenuSheet.button(column, "UI.GRAPHICS.DONE", close)
	column.add_child(MenuFooter.create(true))
	MenuSheet.reveal(column)
	_refresh()
	_was_paused = get_tree().paused
	get_tree().paused = true
	_rows[&"fullscreen"].grab_focus.call_deferred()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		close()


## Moves `key` to its next value and applies it.
func cycle(key: StringName) -> void:
	match key:
		&"fullscreen":
			settings.fullscreen = not settings.fullscreen
		&"vsync":
			settings.vsync = not settings.vsync
		&"auto":
			if settings.auto:
				settings.stop_automatic()
			else:
				settings.auto = true
				# Measure afresh: the player may have changed computer or screen.
				settings.auto_step = -1
		_:
			# Choosing by hand ends the automatic choice, from what is on screen.
			if key in [&"quality", &"render_scale"]:
				settings.stop_automatic()
			var count: int = _values(key).size()
			settings.set(key, (int(settings.get(key)) + 1) % count)
	if key in [&"fullscreen", &"window_size", &"vsync", &"max_fps"]:
		settings.apply_window(get_window())
	else:
		settings.apply_picture(get_viewport(), get_tree().current_scene)
	_refresh()


## The text of the button of `key`. For tests.
func value_text(key: StringName) -> String:
	return _rows[key].text


func close() -> void:
	settings.save()
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


func _values(key: StringName) -> Array:
	var values: Array = [tr("UI.GRAPHICS.OFF"), tr("UI.GRAPHICS.ON")]
	match key:
		&"window_size":
			values = GraphicsSettings.SIZES.map(
				func(size: Vector2i) -> String:
					if size == Vector2i.ZERO:
						return tr("UI.GRAPHICS.DEFAULT")
					return "%d × %d" % [size.x, size.y]
			)
		&"quality":
			values = [tr("UI.GRAPHICS.LOW"), tr("UI.GRAPHICS.MEDIUM"), tr("UI.GRAPHICS.HIGH")]
		&"render_scale":
			values = GraphicsSettings.SCALES.map(
				func(share: float) -> String: return "%d%%" % roundi(share * 100.0)
			)
		&"upscaler":
			values = ["SIMPLE", "SHARP", "TEMPORAL"].map(
				func(one: String) -> String: return tr("UI.GRAPHICS.UPSCALER_" + one)
			)
		&"antialiasing":
			values = [tr("UI.GRAPHICS.NONE"), "2×", "4×"]
		&"max_fps":
			values = GraphicsSettings.FPS_LIMITS.map(
				func(limit: int) -> String:
					return tr("UI.GRAPHICS.NONE") if limit == 0 else str(limit)
			)
	return values


func _refresh() -> void:
	for key in _rows:
		_rows[key].text = str(_values(key)[int(settings.get(key))])
	if settings.auto and settings.automatic != null:
		var qualities := _values(&"quality")
		_rows[&"quality"].text = "Auto · %s" % qualities[settings.effective_quality()]
		_rows[&"render_scale"].text = "Auto · %d%%" % roundi(settings.effective_scale() * 100.0)
