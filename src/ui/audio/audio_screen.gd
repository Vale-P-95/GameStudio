## Volume screen, opened from the book: four sliders and the mono switch
## (design/audio/direzione-audio.md, "Accessibilità"). Changes are heard while
## the slider moves and saved on close.
class_name AudioScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

const LABELS: Dictionary[StringName, String] = {
	&"Music": "UI.AUDIO.MUSIC",
	&"SFX": "UI.AUDIO.EFFECTS",
	&"Ambience": "UI.AUDIO.AMBIENCE",
	&"Voice": "UI.AUDIO.VOICE",
}
const STEP := 0.05

## Injected in tests; GameSession's when left empty.
var volumes: AudioVolumes
## Set by OptionsHub when the screen is one of its tabs.
var hub: OptionsHub

var _was_paused := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if volumes == null:
		volumes = GameSession.audio
	var first := _build()
	_was_paused = get_tree().paused
	get_tree().paused = true
	first.grab_focus.call_deferred()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("bestiary"):
		get_viewport().set_input_as_handled()
		close()


## Saves the values and closes.
func close() -> void:
	volumes.save()
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


func _build() -> HSlider:
	var body := OptionsPage.build(self, &"audio", "UI.AUDIO.TITLE", hub)
	var first: HSlider
	for bus in AudioVolumes.BUSES:
		var slider := MenuSheet.slider_row(
			body, LABELS[bus], Vector3(0.0, 1.0, STEP), volumes.value_of(bus), _set_volume.bind(bus)
		)
		slider.name = String(bus)
		if first == null:
			first = slider
	var mono := MenuSheet.row(body, "UI.AUDIO.MONO", Callable())
	mono.text = MenuSheet.on_off(volumes.mono)
	mono.pressed.connect(
		func() -> void:
			volumes.set_mono(not volumes.mono)
			mono.text = MenuSheet.on_off(volumes.mono)
	)
	OptionsPage.footer(body, close, hub)
	return first


func _set_volume(value: float, bus: StringName) -> void:
	volumes.set_value(bus, value)
