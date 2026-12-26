## Carries a land from one light to another, when the story asks for a different hour or weather.
## The light used to change between two frames. Here the colours of sun, sky, haze and rain slide,
## and if the sun has to jump to another place a cloud passes: its light and its shadows go out
## where they were and come back from the new side, so no shadow races over the ground.
## DayNightCycle writes the light it is going to (`aim`), then shows the mixture (`show`).
class_name LightFade
extends RefCounted

const SECONDS := 5.0
## A sun that turns less than this (degrees) simply slides.
const SLIDES_UNDER := 4.0
const AIR: Array[StringName] = [
	&"ambient_light_color",
	&"ambient_light_energy",
	&"ambient_light_sky_contribution",
	&"fog_light_color",
	&"fog_density",
	&"fog_aerial_perspective",
	&"fog_sun_scatter",
	&"tonemap_exposure",
	&"glow_intensity",
	&"glow_hdr_threshold",
	&"adjustment_brightness",
	&"adjustment_contrast",
	&"adjustment_saturation",
]

## 0 is the old light, 1 the new one.
var share := 0.0
var _sun: DirectionalLight3D
var _env: Environment
## Everything that slides: [object, property or shader parameter].
var _parts: Array[Array] = []
var _from: Array = []
var _to: Array = []
var _from_sun := {}
var _to_sun := {}
var _from_source := Environment.AMBIENT_SOURCE_COLOR
var _to_source := Environment.AMBIENT_SOURCE_COLOR


## Remembers the light that is on now. `paints` maps a ShaderMaterial to the names of the numbers
## and colours that slide with it, `others` an object to its properties.
func _init(
	sun: DirectionalLight3D, env: Environment, paints: Dictionary = {}, others: Dictionary = {}
) -> void:
	_sun = sun
	_env = env
	for property in AIR:
		_parts.append([env, property])
	if env.sky != null and env.sky.sky_material is ShaderMaterial:
		var sky := env.sky.sky_material as ShaderMaterial
		for uniform: Dictionary in sky.shader.get_shader_uniform_list():
			if uniform["type"] in [TYPE_FLOAT, TYPE_COLOR]:
				_parts.append([sky, StringName("shader_parameter/%s" % uniform["name"])])
	for paint: ShaderMaterial in paints:
		for parameter: String in paints[paint]:
			_parts.append([paint, StringName("shader_parameter/%s" % parameter)])
	for object: Object in others:
		for property: String in others[object]:
			_parts.append([object, StringName(property)])
	_from = _values()
	_from_sun = _sun_now()
	_from_source = env.ambient_light_source
	aim()


## The light that is on now is the one to go to.
func aim() -> void:
	_to = _values()
	_to_sun = _sun_now()
	_to_source = _env.ambient_light_source


## Puts back the light it is going to, before someone changes a part of it.
func restore() -> void:
	for i in _parts.size():
		_parts[i][0].set(_parts[i][1], _to[i])
	_write_sun(_to_sun["color"], _to_sun["energy"], _to_sun["turn"])
	_env.ambient_light_source = _to_source


## Goes on by `delta` seconds and shows the mixture. False when the new light is there.
func show(delta: float) -> bool:
	share = minf(share + delta / SECONDS, 1.0)
	if share >= 1.0:
		restore()
		return false
	var mix := smoothstep(0.0, 1.0, share)
	for i in _parts.size():
		# A parameter that nobody set is null on one side: it has nothing to slide from.
		if typeof(_from[i]) == typeof(_to[i]) and _to[i] != null:
			_parts[i][0].set(_parts[i][1], lerp(_from[i], _to[i], mix))
	# One flat colour is a sky that counts for nothing.
	if _from_source != _to_source:
		_env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
		_env.ambient_light_sky_contribution = lerpf(
			_sky_part(_from_source, _from), _sky_part(_to_source, _to), mix
		)
	_show_sun(mix)
	return true


## How much of its light the sun gives while a cloud passes: nothing halfway.
static func cloud(mix: float) -> float:
	return smoothstep(0.0, 1.0, absf(mix * 2.0 - 1.0))


## True while the sun still stands where it was.
func is_before_the_cloud() -> bool:
	return share < 0.5


## True if the sun has to jump, and so a cloud passes.
func has_cloud() -> bool:
	return rad_to_deg(_way(_from_sun).angle_to(_way(_to_sun))) > SLIDES_UNDER


## Where the light comes from. Its roll does not count: nobody sees it, and SteadySun turns it.
static func _way(sun: Dictionary) -> Vector3:
	return (sun["turn"] as Quaternion) * Vector3.BACK


func _show_sun(mix: float) -> void:
	var color := (_from_sun["color"] as Color).lerp(_to_sun["color"], mix)
	var energy := lerpf(_from_sun["energy"], _to_sun["energy"], mix)
	# Leaning without rolling: a roll would cut every edge of the shadows again at each frame.
	var lean := Quaternion(_way(_from_sun), _way(_to_sun))
	var turn := Quaternion.IDENTITY.slerp(lean, mix) * (_from_sun["turn"] as Quaternion)
	if has_cloud():
		energy *= cloud(mix)
		turn = _from_sun["turn"] if is_before_the_cloud() else _to_sun["turn"]
	_write_sun(color, energy, turn)


func _write_sun(color: Color, energy: float, turn: Quaternion) -> void:
	_sun.light_color = color
	_sun.light_energy = energy
	_sun.quaternion = turn


func _sun_now() -> Dictionary:
	return {
		"color": _sun.light_color, "energy": _sun.light_energy, "turn": _sun.quaternion.normalized()
	}


func _values() -> Array:
	return _parts.map(func(part: Array) -> Variant: return part[0].get(part[1]))


func _sky_part(source: Environment.AmbientSource, values: Array) -> float:
	if source == Environment.AMBIENT_SOURCE_COLOR:
		return 0.0
	return values[AIR.find(&"ambient_light_sky_contribution")]
