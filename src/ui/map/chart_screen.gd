## The chart of the land, opened with the "map" action: where Wren is, the places, a destination to
## set and notes to pin. It holds the game while it is open.
##
## Mouse: drag to move, wheel to zoom, click to choose, right click to go there. Keyboard: WASD to
## move. Gamepad: right stick to move, triggers to zoom, X to choose what is under the pointer.
class_name ChartScreen
extends CanvasLayer

const ACTION := &"map"
const PANEL := 296.0
const SAIL := 620.0
const PAD_ZOOM := 1.8
const DEAD := 0.2
const FIRST_ZOOM := 1.45
const WORDS_TIME := 5.0
## How far up a point picked by hand is looked for, and how far down.
const SKY := 90.0
const DEEP := 130.0

var notes := ChartNotes.new()
var view: ChartView

var _player: Node3D
var _picture := ""
var _sea := 0.0
var _root: Control
var _panel: PaperPanel
var _name: Label
var _about: Label
var _go: Button
var _pin: Button
var _drop: Button
var _editor: VBoxContainer
var _field: LineEdit
var _signs: Array[Button] = []
var _sign: StringName = ChartNotes.SIGNS[0]
var _actions: VBoxContainer
var _lists: ScrollContainer
var _list: VBoxContainer
var _keys: Label
var _mouse_before := Input.MOUSE_MODE_CAPTURED
var _slip: PromptSlip
var _slip_left := 0.0
var _edits := -1


## Builds the chart from the file at `path` for `player`. `spots` are the places the land already
## knows ({name: {"punto": [x, y, z]}}), `sea` the height of the water.
func set_up(path: String, player: Node3D, spots: Dictionary, sea: float) -> void:
	_player = player
	_sea = sea
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	_picture = data["picture"]
	view = ChartView.new()
	view.notes = notes
	var rect: Array = data["rect"]
	view.land = Rect2(rect[0], rect[1], rect[2], rect[3])
	view.places = places_of(data["places"], spots)
	notes.open(ChartNotes.path_of(path.get_file().get_basename(), GameSession.active_slot))


## The places of the chart file, each where it says or where the land has its spot. One whose spot
## is missing from this land is left out.
static func places_of(rows: Array, spots: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for row: Dictionary in rows:
		var at: Variant = row.get("at")
		if row.has("spot"):
			if not spots.has(row["spot"]):
				continue
			if at == null:
				at = spots[row["spot"]]["punto"]
		out.append({"name": row["name"], "at": Vector3(at[0], at[1], at[2]), "main": row["main"]})
	return out


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 17
	_build()
	_root.visible = false
	notes.changed.connect(_refresh)
	var over := CanvasLayer.new()
	over.layer = 4
	add_child(over)
	var goal := WaypointSign.new()
	goal.notes = notes
	goal.player = _player
	goal.process_mode = Node.PROCESS_MODE_PAUSABLE
	goal.reached.connect(_on_reached)
	over.add_child(goal)
	_slip = PromptSlip.new(28)
	_slip.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_slip.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_slip.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_slip.offset_bottom = -44
	over.add_child(_slip)
	_say(tr("UI.CHART.HINT").format({"key": HintData.key_label(ACTION)}))


func is_open() -> bool:
	return _root.visible


func open() -> void:
	if is_open() or get_tree().paused:
		return
	if view.picture == null:
		view.picture = load(_picture)
	UiSounds.play(self, "ui_map_unfold")
	_mouse_before = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true
	_root.visible = true
	view.wren_at = MapProjection.flat(_player.global_position)
	view.wren_way = MapProjection.heading(MapProjection.forward_of(_player))
	view.by_pad = GameSession.glyphs.device != InputGlyphs.Device.KEYBOARD
	view.selected = {}
	view.zoom = FIRST_ZOOM
	view.centre_on(view.wren_at)
	_close_editor()
	_fill_lists()
	_refresh()
	if view.by_pad and _list.get_child_count() > 1:
		(_list.find_next_valid_focus() as Control).grab_focus()


func close() -> void:
	if not is_open():
		return
	UiSounds.play(self, "ui_close")
	_root.visible = false
	get_tree().paused = false
	Input.mouse_mode = _mouse_before


## Chooses a place, a note or a point of the ground (see ChartView.what_is_at).
func choose(what: Dictionary) -> void:
	_close_editor()
	view.selected = what
	UiSounds.play(self, "ui_scroll")
	_refresh()


## Chooses it and makes it the destination in one go.
func send_to(what: Dictionary) -> void:
	choose(what)
	toggle_destination()


## Makes what is chosen the destination, or takes it away when it already is.
func toggle_destination() -> void:
	if view.selected.is_empty():
		return
	if _is_destination():
		notes.clear_destination()
		return
	var spot := _chosen_spot()
	notes.set_destination(spot["at"], spot["name"], spot["loose"])
	UiSounds.play(self, "ui_map_pin")


## Writes the note being edited.
func save_note() -> void:
	if _edits >= 0:
		notes.edit(_edits, _sign, _field.text)
	else:
		var index := notes.add(_chosen_spot()["at"], _sign, _field.text)
		if index < 0:
			UiSounds.play(self, "ui_error")
			_close_editor()
			return
		var at := MapProjection.flat(notes.notes[index]["at"])
		view.selected = {"kind": &"note", "index": index, "at": at}
	UiSounds.play(self, "ui_map_pin")
	_close_editor()
	_fill_lists()
	_refresh()


## Opens the lines to write a note where the choice is, or to change the chosen one.
func write_note() -> void:
	if view.selected.is_empty():
		return
	_edits = view.selected["index"] if view.selected["kind"] == &"note" else -1
	_field.text = notes.notes[_edits]["text"] if _edits >= 0 else ""
	_pick_sign(notes.notes[_edits]["sign"] if _edits >= 0 else ChartNotes.SIGNS[0])
	_actions.visible = false
	_editor.visible = true
	_field.grab_focus()
	_field.caret_column = _field.text.length()


func cancel_note() -> void:
	_close_editor()
	_refresh()


func remove_note() -> void:
	if view.selected.get("kind") != &"note":
		return
	var index: int = view.selected["index"]
	view.selected = {}
	notes.remove(index)
	UiSounds.play(self, "ui_close")
	_fill_lists()
	_refresh()


func _process(delta: float) -> void:
	if _slip_left > 0.0 and not get_tree().paused:
		_slip_left -= delta
		if _slip_left <= 0.0:
			_slip.write("")
	if not is_open():
		return
	var way := Vector2.ZERO
	if not _editor.visible:
		way.x = (
			float(Input.is_physical_key_pressed(KEY_D))
			- float(Input.is_physical_key_pressed(KEY_A))
		)
		way.y = (
			float(Input.is_physical_key_pressed(KEY_S))
			- float(Input.is_physical_key_pressed(KEY_W))
		)
	var stick := Vector2(
		Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)
	)
	if stick.length() > DEAD:
		way += stick
	# The game may run slowed down (accessibility): the chart does not.
	var tick := delta / maxf(Engine.time_scale, 0.01)
	if way != Vector2.ZERO:
		view.move_by(-way.limit_length() * SAIL * tick)
	var pull := (
		Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT) - Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT)
	)
	if absf(pull) > DEAD:
		view.zoom_by(pow(PAD_ZOOM, pull * tick), view.free_middle())
	var by_pad := GameSession.glyphs.device != InputGlyphs.Device.KEYBOARD
	if by_pad != view.by_pad:
		view.by_pad = by_pad
		view.queue_redraw()
		_refresh()


func _input(event: InputEvent) -> void:
	var writing := is_open() and _editor.visible
	if not is_open():
		if event.is_action_pressed(ACTION) and not get_tree().paused:
			open()
			if is_open():
				get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		if writing:
			cancel_note()
		else:
			close()
		get_viewport().set_input_as_handled()
		return
	# While a note is being written the letters are for the note.
	if writing and event is InputEventKey:
		return
	if event.is_action_pressed(ACTION):
		close()
		get_viewport().set_input_as_handled()
		return
	var pad := event as InputEventJoypadButton
	if pad != null and pad.pressed and pad.button_index == JOY_BUTTON_X and not writing:
		choose(view.what_is_at(view.free_middle()))
		_go.grab_focus()
		get_viewport().set_input_as_handled()


func _on_reached(title: String) -> void:
	UiSounds.play(self, "ui_map_pin")
	_say(tr("UI.CHART.REACHED").format({"place": tr(title)}))


func _say(text: String) -> void:
	_slip.write(text)
	_slip_left = WORDS_TIME


## The chosen thing as a destination: {"at": Vector3, "name", "loose"}.
func _chosen_spot() -> Dictionary:
	var what := view.selected
	match what["kind"]:
		&"place":
			var place := view.places[what["index"]]
			return {"at": place["at"], "name": place["name"], "loose": false}
		&"note":
			var note := notes.notes[what["index"]]
			var title: String = note["text"]
			return {
				"at": note["at"],
				"name": title if title != "" else "UI.CHART.NOTE",
				"loose": true,
			}
	return {"at": _ground(what["at"]), "name": "UI.CHART.POINT", "loose": true}


func _is_destination() -> bool:
	if notes.destination.is_empty() or view.selected.is_empty():
		return false
	var goal := MapProjection.flat(notes.destination["at"])
	return goal.distance_to(view.selected["at"]) < 0.1


## The highest thing at the ground point `at`, or the sea.
func _ground(at: Vector2) -> Vector3:
	var from := Vector3(at.x, SKY, at.y)
	var query := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * DEEP, 1)
	var hit := _player.get_world_3d().direct_space_state.intersect_ray(query)
	return hit["position"] if not hit.is_empty() else Vector3(at.x, _sea, at.y)


func _refresh() -> void:
	if not is_node_ready() or not is_open():
		return
	view.queue_redraw()
	var what := view.selected
	_actions.visible = not what.is_empty() and not _editor.visible
	_about.visible = what.is_empty()
	_name.visible = not what.is_empty()
	var by_pad := view.by_pad
	_keys.text = tr("UI.CHART.KEYS_PAD" if by_pad else "UI.CHART.KEYS").format(
		{"key": HintData.key_label(ACTION)}
	)
	if what.is_empty():
		return
	var spot := "UI.CHART.POINT"
	if what["kind"] == &"place":
		spot = view.places[what["index"]]["name"]
	elif what["kind"] == &"note":
		var text: String = notes.notes[what["index"]]["text"]
		spot = text if text != "" else "UI.CHART.NOTE"
	_name.text = tr(spot)
	_go.text = tr("UI.CHART.CLEAR" if _is_destination() else "UI.CHART.GO")
	_pin.text = tr("UI.CHART.EDIT" if what["kind"] == &"note" else "UI.CHART.PIN")
	_drop.visible = what["kind"] == &"note"


func _close_editor() -> void:
	_edits = -1
	_editor.visible = false
	if _field.has_focus():
		_field.release_focus()


func _pick_sign(sign_name: StringName) -> void:
	_sign = sign_name
	for i in _signs.size():
		_signs[i].set_pressed_no_signal(ChartNotes.SIGNS[i] == sign_name)
		_signs[i].queue_redraw()


## The places and, over them, the notes: one click finds each on the chart.
func _fill_lists() -> void:
	for child in _list.get_children():
		_list.remove_child(child)
		child.queue_free()
	if not notes.notes.is_empty():
		_list.add_child(UiKit.label(tr("UI.CHART.NOTES"), 28, UiKit.title_font()))
		for i in notes.notes.size():
			var text: String = notes.notes[i]["text"]
			_entry(text if text != "" else tr("UI.CHART.NOTE"), &"note", i)
	_list.add_child(UiKit.label(tr("UI.CHART.PLACES"), 28, UiKit.title_font()))
	for i in view.places.size():
		_entry(tr(view.places[i]["name"]), &"place", i)


func _entry(text: String, kind: StringName, index: int) -> void:
	var button := _button(text, _find.bind(kind, index))
	button.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	button.add_theme_font_size_override("font_size", roundi(UiKit.px(25)))
	_list.add_child(button)


func _find(kind: StringName, index: int) -> void:
	var row: Array[Dictionary] = view.places if kind == &"place" else notes.notes
	var at := MapProjection.flat(row[index]["at"])
	choose({"kind": kind, "index": index, "at": at})
	view.centre_on(at)


func _button(text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.pressed.connect(action)
	button.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	button.add_theme_color_override("font_hover_color", ChartView.MADDER)
	return button


func _build() -> void:
	_root = Control.new()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.theme = UiKit.build_theme()
	add_child(_root)
	view.covered = PANEL
	view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	view.picked.connect(choose)
	view.sent.connect(send_to)
	_root.add_child(view)
	_panel = PaperPanel.new(&"page", Vector2(64, 70))
	_panel.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	_panel.offset_left = -PANEL
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_root.add_child(_panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 6)
	_panel.add_child(column)
	column.add_child(UiKit.label(tr("UI.CHART.TITLE"), 40, UiKit.title_font()))
	_about = _wrapped(tr("UI.CHART.ABOUT"), 24)
	column.add_child(_about)
	_name = _wrapped("", 32)
	_name.add_theme_color_override("font_color", ChartView.MADDER)
	_name.max_lines_visible = 3
	column.add_child(_name)
	_actions = VBoxContainer.new()
	column.add_child(_actions)
	_go = _button("", toggle_destination)
	_pin = _button("", write_note)
	_drop = _button(tr("UI.CHART.REMOVE"), remove_note)
	for button: Button in [_go, _pin, _drop]:
		_actions.add_child(button)
	column.add_child(_build_editor())
	var line := TextureRect.new()
	line.texture = UiKit.art("divider")
	line.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	line.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	line.custom_minimum_size.y = 14
	column.add_child(line)
	_lists = ScrollContainer.new()
	_lists.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_lists.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_lists.follow_focus = true
	column.add_child(_lists)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 0)
	_lists.add_child(_list)
	_keys = _wrapped("", 20)
	_keys.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_keys)


func _build_editor() -> Control:
	_editor = VBoxContainer.new()
	_editor.visible = false
	_field = LineEdit.new()
	_field.max_length = ChartNotes.LONGEST
	_field.placeholder_text = tr("UI.CHART.WRITE")
	_field.add_theme_font_override("font", UiKit.hand_font())
	_field.add_theme_font_size_override("font_size", roundi(UiKit.px(34)))
	_field.add_theme_color_override("font_color", UiKit.INK)
	_field.add_theme_color_override("caret_color", UiKit.INK)
	_field.add_theme_color_override("font_placeholder_color", Color(UiKit.INK, 0.5))
	for state: String in ["normal", "focus"]:
		var box := UiPalette.box(Color(1.0, 0.98, 0.9, 0.55), Color(UiKit.INK, 0.6), 1)
		box.set_content_margin_all(5.0)
		_field.add_theme_stylebox_override(state, box)
	_field.text_submitted.connect(func(_text: String) -> void: save_note())
	_editor.add_child(_field)
	var row := HBoxContainer.new()
	_editor.add_child(row)
	for sign_name in ChartNotes.SIGNS:
		var button := Button.new()
		button.toggle_mode = true
		button.custom_minimum_size = Vector2(38, 34)
		button.tooltip_text = tr("UI.CHART.SIGN_" + String(sign_name).to_upper())
		button.pressed.connect(_pick_sign.bind(sign_name))
		button.draw.connect(_draw_sign_button.bind(button, sign_name))
		row.add_child(button)
		_signs.append(button)
	var ends := HBoxContainer.new()
	ends.add_theme_constant_override("separation", 22)
	_editor.add_child(ends)
	ends.add_child(_button(tr("UI.CHART.SAVE"), save_note))
	ends.add_child(_button(tr("UI.CHART.CANCEL"), cancel_note))
	return _editor


func _draw_sign_button(button: Button, sign_name: StringName) -> void:
	var middle := button.size * 0.5
	if sign_name == _sign:
		button.draw_circle(middle, 14.0, Color(ChartView.MADDER, 0.9), false, 1.8, true)
	ChartView.draw_sign(button, sign_name, middle, 8.0)


func _wrapped(text: String, height: float) -> Label:
	var label := UiKit.label(text, height)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return label
