## The dark of a closed book between two places: covers the screen at once,
## then lifts to show what was built behind it.
class_name ScreenFade
extends CanvasLayer

const LIFT_TIME := 0.7

var _shade: ColorRect


## Covers the whole screen under `tree`, with `text` in the middle if given.
static func cover(tree: SceneTree, text := "") -> ScreenFade:
	var fade := ScreenFade.new()
	fade.layer = 30
	fade.process_mode = Node.PROCESS_MODE_ALWAYS
	fade._shade = ColorRect.new()
	fade._shade.color = UiPalette.SEPIA.darkened(0.7)
	fade._shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fade.add_child(fade._shade)
	if text != "":
		var note := UiKit.label(text, 40, UiKit.title_font(), UiPalette.PAPER)
		note.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		note.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		fade._shade.add_child(note)
	tree.root.add_child(fade)
	return fade


## Lifts once `land`, just opened, has prepared its paints.
func lift_over(land: Node) -> void:
	await PaintWarmup.over(land)
	lift()


## Fades the dark away and frees the layer. Clicks pass through from now on.
func lift() -> void:
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tween := create_tween()
	tween.tween_property(_shade, "modulate:a", 0.0, LIFT_TIME).set_trans(Tween.TRANS_SINE)
	tween.tween_callback(queue_free)
