## The conversation box (design/ui-ux/piano-interfaccia.md, section 3): a
## painted sheet at the bottom with portrait and name ribbon, answers on
## slips above it. Runs a Dialogue Manager resource from a cue.
##
## Interact, accept or a click first completes the line, then moves on.
class_name DialogueBalloon
extends CanvasLayer

## Emitted when the conversation is over; the balloon frees itself after.
signal finished
## Emitted for each line shown; `character` is "" for narration.
signal line_shown(character: String)

const PORTRAITS := "res://assets/ui/portraits/%s.png"
## Sheet of the plan (1080p): width and least height.
const SHEET := Vector2(1350, 265)
const _BOTTOM_GAP := 30.0
const _TEXT_WIDTH := 940.0
const _RISE_TIME := 0.25

## 1.0, 1.25 or 1.5 (UiKit.TEXT_SCALES); the sheet grows with it.
var text_scale := 1.0

var _resource: DialogueResource
var _states: Array = []
var _line: DialogueLine
var _sheet: PaperPanel
var _body: Control
var _text: DialogueLabel
var _ribbon: Control
var _speaker: Label
var _portrait: Control
var _picture: TextureRect
var _initial: Label
var _quill: TextureRect
var _next_key: Label
var _answers: VBoxContainer
var _pointer: TextureRect
var _stage: Control
## Mouse mode to give back once the answers are gone, -1 while untouched.
var _mouse_before := -1


## Adds a balloon to `parent` and starts `resource` at `cue`.
static func open(
	parent: Node, resource: DialogueResource, cue: String, states: Array = [], scale := 1.0
) -> DialogueBalloon:
	var balloon := DialogueBalloon.new()
	balloon.text_scale = scale
	parent.add_child(balloon)
	balloon.start(resource, cue, states)
	return balloon


func _init() -> void:
	layer = 12


func _ready() -> void:
	_build()


## Shows the first line of `cue`.
func start(resource: DialogueResource, cue: String, states: Array = []) -> void:
	_resource = resource
	_states = states
	_clear_the_view()
	_stage.hide()
	await _go(cue)


## The HUD steps aside while people talk, and comes back with the balloon gone.
func _clear_the_view() -> void:
	for hud: CanvasLayer in get_tree().get_nodes_in_group(Hud.GROUP):
		if hud.visible:
			hud.hide()
			tree_exiting.connect(hud.show)


## Text of the line on screen, "" between lines. For tests.
func line_text() -> String:
	return "" if _line == null else _text.get_parsed_text()


## The line on screen as the script has it, before the translation; "" between lines.
func line_key() -> String:
	if _line == null:
		return ""
	# The id of a line shown carries its file in front: "file@line".
	return String(_resource.lines[_line.id.split("@")[-1]].text)


## Name on the ribbon, "" for narration. For tests.
func speaker() -> String:
	return _speaker.text if _ribbon.visible else ""


## The answer buttons currently offered.
func answers() -> Array[Button]:
	var buttons: Array[Button] = []
	for slip in _answers.get_children():
		if not slip.is_queued_for_deletion():
			buttons.append(slip.get_child(0) as Button)
	return buttons


## Shows the whole line at once.
func complete() -> void:
	if _text.is_typing:
		_text.skip_typing()


## Completes the line being typed, or moves to the next one.
func advance() -> void:
	if _line == null or not _line.responses.is_empty() and not _text.is_typing:
		return
	if _text.is_typing:
		_text.skip_typing()
		return
	_go(_line.next_id)


func _process(_delta: float) -> void:
	if _line != null:
		_quill.visible = not _text.is_typing and _line.responses.is_empty()
		_next_key.text = HintData.key_label(&"ui_accept")
		if _answers.visible == _text.is_typing:
			_answers.visible = not _text.is_typing
			_focus_first_answer()
	_show_mouse(_line != null and _answers.visible and not answers().is_empty())
	_mark_choice()


func _exit_tree() -> void:
	_show_mouse(false)


## The pointer is there while there is something to click.
func _show_mouse(on: bool) -> void:
	if on and _mouse_before < 0:
		_mouse_before = Input.mouse_mode
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif not on and _mouse_before >= 0:
		Input.mouse_mode = _mouse_before as Input.MouseMode
		_mouse_before = -1


func _unhandled_input(event: InputEvent) -> void:
	if _line == null or event.is_action("pause"):
		return
	var click := event as InputEventMouseButton
	if (
		event.is_action_pressed("ui_accept")
		or event.is_action_pressed("interact")
		or (click != null and click.pressed and click.button_index == MOUSE_BUTTON_LEFT)
	):
		advance()
	get_viewport().set_input_as_handled()


func _go(id: String) -> void:
	_line = null
	var next: DialogueLine = await _resource.get_next_dialogue_line(id, _states)
	if next == null:
		# The press that closed the box must not also make Wren jump.
		_stage.hide()
		for i in 2:
			await get_tree().physics_frame
		finished.emit()
		queue_free()
		return
	_line = next
	_show_line()


func _show_line() -> void:
	if not _stage.visible:
		_stage.show()
		_rise()
	UiSounds.play(self, "ui_dialogue")
	var spoken := not _line.character.is_empty()
	_ribbon.visible = spoken
	_portrait.visible = spoken
	if spoken:
		_speaker.text = tr(_line.character, "dialogue")
		_show_portrait(_line.character)
	_text.horizontal_alignment = (
		HORIZONTAL_ALIGNMENT_LEFT if spoken else HORIZONTAL_ALIGNMENT_CENTER
	)
	_text.dialogue_line = _line
	_show_answers()
	_fit_sheet()
	_text.type_out()
	line_shown.emit(_line.character)


## The box comes up from below as a conversation opens.
func _rise() -> void:
	var tween := create_tween().set_parallel()
	_stage.modulate.a = 0.0
	tween.tween_property(_stage, "modulate:a", 1.0, _RISE_TIME)
	if GameSession.accessibility.reduce_camera_motion:
		return
	_stage.offset_transform_enabled = true
	_stage.offset_transform_position = Vector2(0.0, UiKit.px(40))
	var rise := tween.tween_property(_stage, "offset_transform_position", Vector2.ZERO, _RISE_TIME)
	rise.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func _show_portrait(character: String) -> void:
	var path := PORTRAITS % character.to_snake_case()
	var found := ResourceLoader.exists(path)
	_picture.texture = load(path) if found else null
	_initial.text = "" if found else _speaker.text.left(1)


func _show_answers() -> void:
	for old in _answers.get_children():
		old.queue_free()
	for response: DialogueResponse in _line.responses:
		if not response.is_allowed:
			continue
		var slip := PaperPanel.new(&"slip", Vector2(36, 14))
		slip.size_flags_horizontal = Control.SIZE_SHRINK_END
		var button := Button.new()
		button.text = response.text
		button.custom_minimum_size.x = UiKit.px(460)
		button.add_theme_font_size_override("font_size", roundi(UiKit.px(32 * text_scale)))
		button.pressed.connect(_choose.bind(response.next_id))
		button.mouse_entered.connect(button.grab_focus)
		UiSounds.click(button)
		slip.add_child(button)
		_answers.add_child(slip)
	_answers.hide()


## The chosen answer is told by shape and light, not by colour alone: the
## quill points at it and the other slips dim.
func _mark_choice() -> void:
	_pointer.visible = false
	for button: Button in answers():
		var slip := button.get_parent() as Control
		var chosen := button.has_focus()
		slip.modulate = Color.WHITE if chosen else Color(0.72, 0.7, 0.68)
		if chosen and _answers.visible:
			var rect := slip.get_global_rect()
			_pointer.visible = true
			_pointer.global_position = Vector2(
				rect.position.x - _pointer.size.x, rect.get_center().y - _pointer.size.y / 2.0
			)


## A hidden button cannot take focus, so this runs once the slips show.
func _focus_first_answer() -> void:
	var buttons := answers()
	if _answers.visible and not buttons.is_empty():
		buttons[0].grab_focus.call_deferred()


func _choose(next_id: String) -> void:
	if _text.is_typing:
		_text.skip_typing()
		return
	_go(next_id)


## Grows the sheet upwards when the text needs more than two lines.
func _fit_sheet() -> void:
	var font_size := roundi(UiKit.px(34 * text_scale))
	_text.add_theme_font_size_override("normal_font_size", font_size)
	var wrapped := UiKit.body_font().get_multiline_string_size(
		_text.get_parsed_text(), HORIZONTAL_ALIGNMENT_LEFT, UiKit.px(_TEXT_WIDTH), font_size
	)
	var height := maxf(SHEET.y, wrapped.y / UiKit.UNIT + 140.0)
	var top := _stage.size.y / UiKit.UNIT - height - _BOTTOM_GAP
	_sheet.position = Vector2((_stage.size.x / UiKit.UNIT - SHEET.x) / 2.0 + 80, top) * UiKit.UNIT
	_sheet.size = Vector2(SHEET.x, height) * UiKit.UNIT
	_sheet.queue_redraw()
	var left := _sheet.position.x
	var sheet_top := _sheet.position.y
	_portrait.position = Vector2(left - UiKit.px(40), sheet_top - UiKit.px(4))
	_ribbon.position = Vector2(left + UiKit.px(220), sheet_top - UiKit.px(28))
	_answers.position = Vector2(left + UiKit.px(700), sheet_top - UiKit.px(400))
	_answers.size = Vector2(UiKit.px(620), UiKit.px(365))


func _build() -> void:
	_stage = Control.new()
	_stage.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_stage)
	_stage.resized.connect(
		func() -> void:
			if _line != null:
				_fit_sheet()
	)
	_sheet = PaperPanel.new(&"sheet", Vector2(40, 40))
	_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage.add_child(_sheet)
	_body = Control.new()
	_body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sheet.add_child(_body)
	_text = DialogueLabel.new()
	_text.scroll_active = false
	_text.fit_content = true
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_text.add_theme_color_override("default_color", UiKit.INK)
	_text.add_theme_font_override("normal_font", UiKit.body_font())
	_text.position = Vector2(UiKit.px(250), UiKit.px(48))
	_text.size.x = UiKit.px(_TEXT_WIDTH)
	_body.add_child(_text)
	_quill = _art("quill", Vector2(62, 80))
	_quill.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_quill.offset_left = -UiKit.px(90)
	_quill.offset_top = -UiKit.px(80)
	_quill.offset_right = -UiKit.px(28)
	_quill.offset_bottom = 0.0
	_body.add_child(_quill)
	_next_key = UiKit.label("", 24, null, UiKit.INK_SOFT)
	_next_key.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_next_key.set_anchors_preset(Control.PRESET_FULL_RECT)
	_next_key.offset_right = -UiKit.px(16)
	_next_key.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_quill.add_child(_next_key)
	_portrait = _art("portrait_ring", Vector2(270, 285))
	_stage.add_child(_portrait)
	_picture = TextureRect.new()
	_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_picture.position = Vector2(UiKit.px(24), UiKit.px(22))
	_picture.size = Vector2(UiKit.px(222), UiKit.px(222))
	_portrait.add_child(_picture)
	_initial = UiKit.label("", 100, UiKit.title_font(), UiKit.INK_SOFT)
	_initial.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_initial.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_initial.size = Vector2(UiKit.px(270), UiKit.px(270))
	_portrait.add_child(_initial)
	_ribbon = _art("ribbon_name", Vector2(400, 90))
	_stage.add_child(_ribbon)
	_speaker = UiKit.label("", 34, UiKit.title_font(), UiKit.RIBBON_INK)
	_speaker.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_speaker.position = Vector2(0, UiKit.px(12))
	_speaker.size = Vector2(UiKit.px(400), UiKit.px(50))
	_speaker.clip_text = true
	_ribbon.add_child(_speaker)
	_answers = VBoxContainer.new()
	_answers.alignment = BoxContainer.ALIGNMENT_END
	_answers.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage.add_child(_answers)
	_pointer = _art("quill", Vector2(74, 95))
	_pointer.hide()
	_stage.add_child(_pointer)


static func _art(piece: String, measure: Vector2) -> TextureRect:
	var rect := TextureRect.new()
	rect.texture = UiKit.art(piece)
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.size = measure * UiKit.UNIT
	return rect
