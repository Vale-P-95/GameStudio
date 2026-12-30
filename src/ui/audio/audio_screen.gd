## Volume screen, opened from the book: a slider and a silence switch for each
## group of sounds, and the mono switch
## (design/audio/direzione-audio.md, "Accessibilità"). Changes are heard while
## the slider moves and saved on close.
class_name AudioScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

const LABELS: Dictionary[StringName, String] = {
	&"Master": "UI.AUDIO.MASTER",
	&"Music": "UI.AUDIO.MUSIC",
	&"Sea": "UI.AUDIO.SEA",
	&"Gulls": "UI.AUDIO.GULLS",
	&"Steps": "UI.AUDIO.STEPS",
	&"SFX": "UI.AUDIO.EFFECTS",
	&"Ambience": "UI.AUDIO.AMBIENCE",
	&"Wind": "UI.AUDIO.WIND",
	&"Pines": "UI.AUDIO.PINES",
	&"Fire": "UI.AUDIO.FIRE",
	&"Creaks": "UI.AUDIO.CREAKS",
	&"Laundry": "UI.AUDIO.LAUNDRY",
	&"Rain": "UI.AUDIO.RAIN",
	&"Cellar": "UI.AUDIO.CELLAR",
	&"Wreck": "UI.AUDIO.WRECK",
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
		if bus == AudioVolumes.SURROUNDINGS:
			MenuSheet.section(body, "UI.AUDIO.SURROUNDINGS")
		var slider := MenuSheet.slider_row(
			body, LABELS[bus], Vector3(0.0, 1.0, STEP), volumes.value_of(bus), _set_volume.bind(bus)
		)
		slider.name = String(bus)
		_add_silence(slider, bus)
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


## Turns a group off and on: with the mouse on its button, or with a press while its slider is
## chosen, since left and right move the slider.
func _add_silence(slider: HSlider, bus: StringName) -> void:
	var switch := Button.new()
	switch.name = "Silence"
	switch.focus_mode = Control.FOCUS_NONE
	switch.add_theme_font_size_override("font_size", roundi(UiKit.px(28)))
	switch.custom_minimum_size.x = UiKit.px(120)
	switch.text = MenuSheet.on_off(not volumes.is_muted(bus))
	switch.pressed.connect(
		func() -> void:
			volumes.set_muted(bus, not volumes.is_muted(bus))
			switch.text = MenuSheet.on_off(not volumes.is_muted(bus))
	)
	UiSounds.click(switch)
	slider.get_parent().add_child(switch)
	slider.gui_input.connect(
		func(event: InputEvent) -> void:
			if event.is_action_pressed("ui_accept"):
				slider.accept_event()
				switch.pressed.emit()
	)


func _set_volume(value: float, bus: StringName) -> void:
	volumes.set_value(bus, value)
