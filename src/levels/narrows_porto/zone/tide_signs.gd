## What the keeper of the tide shows. In the house, a mark on the rope of a float: it goes up and
## down a board, metre for metre with the sea in the well. Outside, a wicker basket on a mast: it
## goes up before the water shuts the ford, and comes down when the ford is open again.
class_name TideSigns
extends Node3D

## How fast the float comes to a new level when the sea jumps there, and the basket is hauled (m/s).
const FLOAT_PACE := 1.0
const HAUL_PACE := 2.5
const MARK := Vector3(0.5, 0.07, 0.07)
const BASKET := 0.75
const ROPE := 0.05

var _level: Callable
var _zero := Vector3.ZERO
var _low := Vector3.ZERO
var _high := Vector3.ZERO
## Height of the sea (m) from which the ford is not to be tried.
var _warns_at := 0.0
var _mark: MeshInstance3D
var _basket: MeshInstance3D


## `spec` is "segni_della_marea" of the plan; `level` gives the height of the still sea.
func build(spec: Dictionary, surfaces: Dictionary[String, Material], level: Callable) -> void:
	_level = level
	var at: Array = spec["indice"]
	_zero = Vector3(at[0], at[2], at[1])
	_low = NarrowsPorto.point_of(spec["cesto"][0])
	_high = NarrowsPorto.point_of(spec["cesto"][1])
	_warns_at = spec["avviso"]
	var bar := BoxMesh.new()
	bar.size = MARK
	_mark = _part(bar, surfaces["alga"])
	var wicker := SphereMesh.new()
	wicker.radius = BASKET
	wicker.height = BASKET * 1.7
	wicker.radial_segments = 12
	wicker.rings = 6
	_basket = _part(wicker, surfaces["corda"])
	var rope := BoxMesh.new()
	rope.size = Vector3(ROPE, _high.y - _low.y, ROPE)
	_part(rope, surfaces["corda"]).position = (_low + _high) * 0.5
	_mark.position = _mark_at(_level.call())
	_basket.position = _basket_at(_level.call())


func warns() -> bool:
	return _level.call() > _warns_at


## Where the mark and the basket are now (height, m).
func mark_height() -> float:
	return _mark.global_position.y


func basket_height() -> float:
	return _basket.global_position.y


func _physics_process(delta: float) -> void:
	var sea: float = _level.call()
	_mark.position = _mark.position.move_toward(_mark_at(sea), FLOAT_PACE * delta)
	_basket.position = _basket.position.move_toward(_basket_at(sea), HAUL_PACE * delta)


func _mark_at(sea: float) -> Vector3:
	return _zero + Vector3.UP * sea


func _basket_at(sea: float) -> Vector3:
	return _high if sea > _warns_at else _low


func _part(mesh: PrimitiveMesh, surface: Material) -> MeshInstance3D:
	mesh.material = surface
	var part := MeshInstance3D.new()
	part.mesh = mesh
	add_child(part)
	return part
