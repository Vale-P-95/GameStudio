## A small paper card over the game: a title, some text and a few buttons.
## The world waits while it is open. Frees itself when closed.
class_name ChoicePanel
extends CanvasLayer

signal closed

var _column := VBoxContainer.new()
var _was_paused := false


static func create(title: String, text: String) -> ChoicePanel:
	var panel := ChoicePanel.new()
	panel._build(title, text)
	return panel


## Adds a button; pressing it runs `action` and closes the card.
func add_choice(label: String, action := Callable()) -> Button:
	var button := Button.new()
	button.text = label
	button.pressed.connect(
		func() -> void:
			if action.is_valid():
				action.call()
			close()
	)
	_column.add_child(button)
	return button


## The words written on the card, for tests.
func body_text() -> String:
	return (_column.get_node("Body") as RichTextLabel).text


func close() -> void:
	if is_queued_for_deletion():
		return
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 11
	_was_paused = get_tree().paused
	get_tree().paused = true
	for child in _column.get_children():
		if child is Button:
			(child as Button).grab_focus()
			break


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func _build(title: String, text: String) -> void:
	var holder := CenterContainer.new()
	holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(holder)
	var card := PanelContainer.new()
	var style := UiPalette.box(UiPalette.PAPER, UiPalette.SEPIA, 3)
	style.set_content_margin_all(24.0)
	card.add_theme_stylebox_override("panel", style)
	holder.add_child(card)
	_column.custom_minimum_size.x = 620
	_column.add_theme_constant_override("separation", 12)
	card.add_child(_column)
	var head := Label.new()
	head.text = title
	head.add_theme_font_size_override("font_size", 28)
	head.add_theme_color_override("font_color", UiPalette.SEPIA)
	_column.add_child(head)
	var body := RichTextLabel.new()
	body.name = "Body"
	body.bbcode_enabled = true
	body.fit_content = true
	body.add_theme_color_override("default_color", UiPalette.SEPIA)
	body.add_theme_font_size_override("normal_font_size", 20)
	body.text = text
	_column.add_child(body)
