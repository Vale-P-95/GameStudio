## A torn slip of parchment with one line on it: prompts, hints and the notes
## that appear over the game (design/ui-ux/piano-interfaccia.md).
class_name PromptSlip
extends PaperPanel

var label: Label


## `size` is the text size in measures of the plan (1080p).
func _init(size: float = 30.0) -> void:
	super(&"slip", Vector2(46, 22))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	label = UiKit.label("", size)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(label)


## Writes `text` and shows the slip; an empty text takes it away.
func write(text: String) -> void:
	label.text = text
	visible = text != ""
	if is_inside_tree():
		reset_size.call_deferred()
