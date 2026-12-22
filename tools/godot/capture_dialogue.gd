## Plays the Stillmere landing in the dialogue box over a concept picture and
## saves screenshots:
## godot --path . res://tools/godot/capture_dialogue.tscn -- out_dir
extends Control

const BACKGROUND := "res://assets/art/concept/environments/stillmere-the-landing-concept.jpg"
const SCRIPT_PATH := "res://design/narrative/dialogue/vertical_slice.dialogue"


## Stands in for the story state the script writes to.
class SliceStub:
	extends RefCounted
	var pim_guides := false


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://"
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var picture := TextureRect.new()
	picture.texture = load(BACKGROUND)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	picture.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(picture)
	var source := FileAccess.get_file_as_string(SCRIPT_PATH)
	var resource := DialogueManager.create_resource_from_text(source)
	var lang := args[1] if args.size() > 1 else "en"
	TranslationServer.set_locale(lang)
	for scale: float in [1.0, 1.5]:
		var states: Array = [{"Slice": SliceStub.new()}]
		var balloon := DialogueBalloon.open(self, resource, "s1_landing", states, scale)
		# Third line, then the line with the two answers.
		for stop: Array in [[1, "wren"], [2, "line"], [6, "answers"]]:
			while balloon.get_meta(&"at", 0) < stop[0]:
				await _finish_typing(balloon)
				balloon.advance()
				balloon.set_meta(&"at", balloon.get_meta(&"at", 0) + 1)
			await _finish_typing(balloon)
			await _shot(out.path_join("%s-%d.png" % [stop[1], roundi(scale * 100)]))
		balloon.queue_free()
	get_tree().quit()


func _finish_typing(balloon: DialogueBalloon) -> void:
	for _frame in 5:
		await get_tree().process_frame
	balloon.complete()
	for _frame in 3:
		await get_tree().process_frame


func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
