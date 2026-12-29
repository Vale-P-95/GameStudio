## Picture options, on two pages: the screen, and what weighs on the graphics card.
## Each line changes on press and is seen at once; the values are saved on close.
class_name GraphicsScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

## The lines of each page, by the id of its tab in OptionsHub.
const PAGES: Dictionary[StringName, Dictionary] = {
	&"video":
	{
		&"fullscreen": "UI.GRAPHICS.FULLSCREEN",
		&"window_size": "UI.GRAPHICS.WINDOW",
		&"vsync": "UI.GRAPHICS.VSYNC",
	},
	&"performance":
	{
		&"auto": "UI.GRAPHICS.AUTO",
		&"render_scale": "UI.GRAPHICS.SCALE",
		&"upscaler": "UI.GRAPHICS.UPSCALER",
		&"antialiasing": "UI.GRAPHICS.AA",
		&"quality": "UI.GRAPHICS.QUALITY",
		&"max_fps": "UI.GRAPHICS.FPS",
	},
}

## Which of PAGES it shows.
var page: StringName = &"video"
## Injected in tests; GameSession's when left empty.
var settings: GraphicsSettings
## Set by OptionsHub when the screen is one of its tabs.
var hub: OptionsHub

var _was_paused := false
var _rows: Dictionary[StringName, Button] = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if settings == null:
		settings = GameSession.graphics
	var title := "UI.GRAPHICS.TITLE" if page == &"video" else "UI.OPTIONS.PERFORMANCE"
	var body := OptionsPage.build(self, page, title, hub)
	for key: StringName in PAGES[page]:
		_rows[key] = MenuSheet.row(body, PAGES[page][key], cycle.bind(key))
	OptionsPage.footer(body, close, hub)
	_refresh()
	_was_paused = get_tree().paused
	get_tree().paused = true
	(_rows.values()[0] as Button).grab_focus.call_deferred()


func _input(event: InputEvent) -> void:
	for step: Array in [["ui_left", -1], ["ui_right", 1]]:
		if not event.is_action_pressed(step[0]):
			continue
		var focused := get_viewport().gui_get_focus_owner()
		for key in _rows:
			if _rows[key] == focused:
				get_viewport().set_input_as_handled()
				cycle(key, step[1])
				return


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		close()


## Moves `key` to its next value (the previous with step -1) and applies it.
func cycle(key: StringName, step := 1) -> void:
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
			settings.set(key, posmod(int(settings.get(key)) + step, count))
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
	if page != &"performance":
		return
	if settings.upscaler == GraphicsSettings.Upscaler.TEMPORAL:
		_rows[&"antialiasing"].text = tr("UI.GRAPHICS.AA_TEMPORAL")
	if settings.auto and settings.automatic != null:
		var qualities := _values(&"quality")
		_rows[&"quality"].text = "Auto · %s" % qualities[settings.effective_quality()]
		_rows[&"render_scale"].text = "Auto · %d%%" % roundi(settings.effective_scale() * 100.0)
