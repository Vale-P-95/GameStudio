## The paper sounds of the menus (W-15). Each sound plays from the root of the
## tree, so it is not cut when the screen that asked for it closes.
class_name UiSounds
extends RefCounted

const DIR := "res://audio/wren/%s_%02d.wav"


## Plays one take of `sound` ("ui_confirm", "wren_page_turn") on the UI bus.
static func play(from: Node, sound: String) -> void:
	if not from.is_inside_tree():
		return
	var takes := AudioStreamRandomizer.new()
	var take := 1
	while ResourceLoader.exists(DIR % [sound, take]):
		takes.add_stream(-1, load(DIR % [sound, take]))
		take += 1
	if take == 1:
		return
	var player := AudioStreamPlayer.new()
	player.bus = &"UI"
	player.stream = takes
	player.process_mode = Node.PROCESS_MODE_ALWAYS
	player.add_to_group(&"ui_sound")
	player.set_meta(&"sound", sound)
	player.finished.connect(player.queue_free)
	from.get_tree().root.add_child.call_deferred(player)
	player.ready.connect(player.play)


## The confirm sound each time `button` is pressed.
static func click(button: BaseButton) -> void:
	button.pressed.connect(UiSounds.play.bind(button, "ui_confirm"))
	button.focus_entered.connect(UiSounds._moved_to.bind(button))


## The tick of moving through the entries with keys or stick: not heard when a
## screen opens with its first button already chosen.
static func _moved_to(button: BaseButton) -> void:
	for action: StringName in [&"ui_up", &"ui_down", &"ui_left", &"ui_right"]:
		if Input.is_action_just_pressed(action):
			UiSounds.play(button, "ui_scroll")
			return
