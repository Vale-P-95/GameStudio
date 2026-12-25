class_name DrawnGround
extends RefCounted
## The ground as the eye sees it, for whoever sets feet on it. Physics knows the smooth land; when
## GroundRelief draws stones and ruts on it, it says so here and the feet follow the drawn shape.
## Nobody draws relief: `holds()` is false and nothing changes.
##   if DrawnGround.holds(hit.get("collider")):
##       up = DrawnGround.rest(foot, toes, 0.04)

## The body that a ray hits when it finds the land with relief.
static var _land: Object
## func(spot: Vector2, way: Vector2, size: float) -> float, see rest().
static var _relief: Callable


## From now on `land` is drawn with relief, and `relief` knows its shape.
static func show_on(land: Object, relief: Callable) -> void:
	_land = land
	_relief = relief


## `land` is smooth again.
static func hide_from(land: Object) -> void:
	if _land == land:
		_land = null
		_relief = Callable()


## Whether what a ray has hit is drawn with relief. Floors, planks and rocks are not.
static func holds(collider: Variant) -> bool:
	return _relief.is_valid() and is_instance_valid(_land) and collider == _land


## Metres from the smooth ground up to the drawn one, for a pad of radius `size` that rests on
## `spot` (world x and z) and looks along `way`, a unit vector. Zero far from Wren.
static func rest(spot: Vector2, way: Vector2, size: float) -> float:
	return _relief.call(spot, way, size)
