## Volume sliders and mono output (design/audio/direzione-audio.md, section
## on the mix): one 0..1 value per bus, squared before it becomes gain, silent
## at zero or when its group is muted. Kept in user settings and applied at every start.
class_name AudioVolumes
extends RefCounted

const SECTION := "audio"
const MONO_KEY := "mono"
## Buses with a slider, in menu order. UI follows SFX, MusicDuck follows Music.
const BUSES: Array[StringName] = [
	&"Master",
	&"Music",
	&"SFX",
	&"Steps",
	&"Voice",
	&"Ambience",
	&"Sea",
	&"Gulls",
	&"Wind",
	&"Pines",
	&"Fire",
	&"Creaks",
	&"Laundry",
	&"Rain",
	&"Cellar",
	&"Wreck",
]
## The first of the surrounding sounds in BUSES: it rules them all, the ones after it one each.
const SURROUNDINGS := &"Ambience"
const MASTER := &"Master"
## Added to the name of a bus for the key that keeps its silence.
const MUTED_KEY := "%s_muted"
## Slot of the mono effect on Master (default_bus_layout.tres).
const MONO_EFFECT := 0

## Settings file. Injected so tests can point elsewhere.
var path: String
## Both ears hear the same signal.
var mono := false

var _values: Dictionary[StringName, float] = {}
var _muted: Dictionary[StringName, bool] = {}


func _init(settings_path: String = "user://settings.cfg") -> void:
	path = settings_path
	for bus in BUSES:
		_values[bus] = 1.0


## Slider position of `bus`, 0..1.
func value_of(bus: StringName) -> float:
	return _values.get(bus, 1.0)


## Moves the slider of `bus` and applies it. Unknown buses are ignored.
func set_value(bus: StringName, value: float) -> void:
	if not _values.has(bus):
		push_error("AudioVolumes: no slider for bus %s" % bus)
		return
	_values[bus] = clampf(value, 0.0, 1.0)
	_apply_bus(bus)


## True if the group is silenced, whatever its slider says.
func is_muted(bus: StringName) -> bool:
	return _muted.get(bus, false)


## Silences a group, or lets it be heard again at the level of its slider.
func set_muted(bus: StringName, on: bool) -> void:
	if not _values.has(bus):
		push_error("AudioVolumes: no slider for bus %s" % bus)
		return
	_muted[bus] = on
	_apply_bus(bus)


## Turns mono output on or off.
func set_mono(on: bool) -> void:
	mono = on
	AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index(MASTER), MONO_EFFECT, on)


## Gain of a slider position. Squared, so the change is even along the travel.
static func gain_for(value: float) -> float:
	var clamped := clampf(value, 0.0, 1.0)
	return clamped * clamped


## Writes every value to the audio server.
func apply() -> void:
	for bus in BUSES:
		_apply_bus(bus)
	set_mono(mono)


## Saves the sliders next to the other settings.
func save() -> void:
	var config := ConfigFile.new()
	config.load(path)
	for bus in BUSES:
		config.set_value(SECTION, String(bus), _values[bus])
		config.set_value(SECTION, MUTED_KEY % bus, is_muted(bus))
	config.set_value(SECTION, MONO_KEY, mono)
	config.save(path)


## Reads the saved sliders, if any, and applies them.
func load_saved() -> void:
	var config := ConfigFile.new()
	if config.load(path) == OK:
		for bus in BUSES:
			_values[bus] = clampf(float(config.get_value(SECTION, String(bus), 1.0)), 0.0, 1.0)
			_muted[bus] = bool(config.get_value(SECTION, MUTED_KEY % bus, false))
		mono = bool(config.get_value(SECTION, MONO_KEY, false))
	apply()


func _apply_bus(bus: StringName) -> void:
	var index := AudioServer.get_bus_index(bus)
	if index < 0:
		push_error("AudioVolumes: missing audio bus %s" % bus)
		return
	var gain := gain_for(_values[bus])
	AudioServer.set_bus_mute(index, gain <= 0.0 or is_muted(bus))
	if gain > 0.0:
		AudioServer.set_bus_volume_linear(index, gain)
