## Rings on the water under Wren's feet while she wades (effetti ambientali).
##
## The level writes `Player.water_surface_y` every physics tick (NAN when the
## ground is dry). Each time Wren covers `stride` metres in water, one ring starts
## where she stands: in the water shader where the level has a WaterRippleField,
## else as a WaterRipple laid on the surface. Running throws water up at every ring, and a jump
## or a fall into the water makes one splash as tall as the fall was fast.
class_name WaterWake
extends Node

@export var player: Player
## Metres walked in water between two rings.
@export var stride: float = 0.9
## Shallower than this (metres) the water is a puddle: no rings.
@export var min_depth: float = 0.05
## Deeper than this Wren swims; rings still show, from her chest.
@export var max_depth: float = 1.6
## Slower than this (m/s) Wren wades without splashing.
@export var splash_speed: float = 3.0
## Falling into the water faster than this (m/s) makes a splash.
@export var plunge_speed: float = 2.5

var _travelled := 0.0
var _last := Vector3.INF
var _was_dry := true
## Fastest she fell in the ticks before the water (m/s): the water has already slowed her.
var _fall := 0.0


func _physics_process(_delta: float) -> void:
	if player == null:
		return
	var pos := player.global_position
	var surface := player.water_surface_y
	if not in_water(surface, pos.y, min_depth, max_depth):
		_travelled = 0.0
		_last = Vector3.INF
		_was_dry = true
		_fall = maxf(lerpf(_fall, 0.0, 0.2), -player.velocity.y)
		return
	var fell := maxf(_fall, -player.velocity.y)
	if _was_dry and fell >= plunge_speed:
		_splash(Vector3(pos.x, surface, pos.z), plunge_strength(fell, plunge_speed))
		_ring(Vector3(pos.x, surface, pos.z), 1.6)
	_was_dry = false
	_fall = 0.0
	if _last != Vector3.INF:
		_travelled += Vector2(pos.x - _last.x, pos.z - _last.z).length()
	_last = pos
	if _travelled >= stride:
		_travelled = fmod(_travelled, stride)
		var at := Vector3(pos.x, surface, pos.z)
		_ring(at, 1.0)
		var pace := Vector2(player.velocity.x, player.velocity.z).length()
		if pace >= splash_speed:
			_splash(at, clampf((pace - splash_speed) * 0.08 + 0.1, 0.0, 0.4))


func _ring(at: Vector3, strength: float) -> void:
	var field := WaterRippleField.find(get_tree())
	if field != null:
		field.add(at, strength)
	else:
		WaterRipple.spawn(player.get_parent(), at)


func _splash(at: Vector3, strength: float) -> void:
	WaterSplash.spawn(player.get_parent(), at, player.velocity, strength)


## How big the splash of a fall is, 0..1: a hop at `least` m/s, a high dive at 12.
static func plunge_strength(speed: float, least: float) -> float:
	return clampf(remap(speed, least, 12.0, 0.35, 1.0), 0.0, 1.0)


## True when the feet at `feet_y` are under a surface at `surface_y` by a
## depth between `shallow` and `deep`. NAN surface means dry ground.
static func in_water(surface_y: float, feet_y: float, shallow: float, deep: float) -> bool:
	if is_nan(surface_y):
		return false
	var depth := surface_y - feet_y
	return depth >= shallow and depth <= deep
