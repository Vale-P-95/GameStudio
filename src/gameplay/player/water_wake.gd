## Rings on the water under Wren's feet while she wades (effetti ambientali).
##
## The level writes `Player.water_surface_y` every physics tick (NAN when the
## ground is dry). Each time Wren covers `stride` metres in water, one ring starts
## where she stands: in the water shader where the level has a WaterRippleField,
## else as a WaterRipple laid on the surface.
class_name WaterWake
extends Node

@export var player: Player
## Metres walked in water between two rings.
@export var stride: float = 0.9
## Shallower than this (metres) the water is a puddle: no rings.
@export var min_depth: float = 0.05
## Deeper than this Wren swims; rings still show, from her chest.
@export var max_depth: float = 1.6

var _travelled := 0.0
var _last := Vector3.INF


func _physics_process(_delta: float) -> void:
	if player == null:
		return
	var pos := player.global_position
	var surface := player.water_surface_y
	if not in_water(surface, pos.y, min_depth, max_depth):
		_travelled = 0.0
		_last = Vector3.INF
		return
	if _last != Vector3.INF:
		_travelled += Vector2(pos.x - _last.x, pos.z - _last.z).length()
	_last = pos
	if _travelled >= stride:
		_travelled = fmod(_travelled, stride)
		var at := Vector3(pos.x, surface, pos.z)
		var field := WaterRippleField.find(get_tree())
		if field != null:
			field.add(at)
		else:
			WaterRipple.spawn(player.get_parent(), at)


## True when the feet at `feet_y` are under a surface at `surface_y` by a
## depth between `shallow` and `deep`. NAN surface means dry ground.
static func in_water(surface_y: float, feet_y: float, shallow: float, deep: float) -> bool:
	if is_nan(surface_y):
		return false
	var depth := surface_y - feet_y
	return depth >= shallow and depth <= deep
