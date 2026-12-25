## A yes or no question over everything, with "no" already chosen.
class_name ConfirmDialog
extends CanvasLayer

## Emitted once, with true for "yes".
signal answered(yes: bool)

var _question: String
var _no: Button


func _init(question: String = "") -> void:
	_question = question


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 30
	var column := MenuSheet.build(self, Color(0, 0, 0, 0.9), "", 1100)
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	# Solid, so the words of the page underneath do not show through.
	var solid := ColorRect.new()
	solid.color = Color(MenuStyle.INK_SHADE, 0.97)
	solid.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var root := column.get_parent().get_parent()
	root.add_child(solid)
	root.move_child(solid, 0)
	var label := MenuStyle.label(_question, 48, MenuStyle.CREAM, MenuStyle.title_font())
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(label)
	column.add_child(MenuSheet.spacer(24))
	_no = MenuSheet.button(column, "UI.CONFIRM.NO", answer.bind(false))
	MenuSheet.button(column, "UI.CONFIRM.YES", answer.bind(true))
	column.add_child(MenuSheet.spacer(24))
	column.add_child(MenuFooter.create(true))
	MenuSheet.reveal(column)
	_no.grab_focus.call_deferred()


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		answer(false)


func answer(yes: bool) -> void:
	if is_queued_for_deletion():
		return
	queue_free()
	answered.emit(yes)


## Asks `question` as a child of `parent`; `yes` runs only on "yes", and the
## focus goes back where it was on "no".
static func ask(parent: Node, question: String, yes: Callable) -> ConfirmDialog:
	var back := parent.get_viewport().gui_get_focus_owner()
	var dialog := ConfirmDialog.new(question)
	dialog.answered.connect(
		func(chosen: bool) -> void:
			if chosen:
				yes.call()
			elif is_instance_valid(back):
				back.grab_focus()
	)
	parent.add_child(dialog)
	return dialog
