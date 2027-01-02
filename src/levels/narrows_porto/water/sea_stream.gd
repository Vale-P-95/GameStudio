## How the water of the harbour moves along: to and fro with the swell, toward the beach where it
## breaks, along the beach where it comes in aslant, and in or out with the tide. Who floats or
## wades asks `at`; the shape of the bed and the way of the waves are read once for each metre.
class_name SeaStream
extends RefCounted

const GRAVITY := 9.81
## Shallower than this (m) the sums of a wave no longer hold: it runs as in this much water.
const THIN := 0.15
## No water runs faster than this share of the speed of a wave there: past it, it breaks.
const BORE := 0.85
## The current along a beach, for each unit of slope (Longuet-Higgins, 1970), the slopes of the bed
## it holds for, and its fastest (m/s).
const ALONG := 20.7
const SLOPES := Vector2(0.015, 0.06)
const ALONG_MOST := 0.6
## The tide runs no faster than this (m/s), nor over a flatter bed than this.
const TIDE_MOST := 0.5
const FLATTEST := 0.02

var sea: HarbourSea
## How fast the still sea rises (m/s).
var rises := 0.0

## For each cell of the map already asked: way of the waves (x, y) and slope of the bed (z, w).
var _cells: Dictionary[int, Vector4] = {}
var _level := NAN


func _init(of: HarbourSea) -> void:
	sea = of


## Call once a tick: it learns from it how fast the tide goes.
func watch(delta: float) -> void:
	if is_nan(_level) or absf(sea.level - _level) > TideWorks.ANOTHER_HOUR:
		rises = 0.0
		_cells.clear()
	elif sea.level != _level:
		rises = (sea.level - _level) / delta
	else:
		rises = 0.0
	_level = sea.level


## Speed of the water (m/s, with its rise and fall in y) at a spot where the map is `here`. `top` is
## the share of who asks that is near the surface: only there the waves carry toward the beach, what
## they bring runs back underneath.
func at(spot: Vector2, here: Color, top := 1.0) -> Vector3:
	var still := sea.level - here.a
	var now := HarbourSwell.height(spot, here, sea.time, sea.level, sea.swell)
	if still + now <= 0.0:
		return Vector3.ZERO
	var then := HarbourSwell.height(spot, here, sea.time + 0.05, sea.level, sea.swell)
	var deep := maxf(still, THIN)
	var fast := sqrt(GRAVITY * deep)
	var cell := lie(spot)
	var way := Vector2(cell.x, cell.y)
	var flow := way * clampf(now / deep, -BORE, BORE) * fast
	return Vector3(0.0, (then - now) / 0.05, 0.0) + _flat(flow + steady(here, cell, top))


## The part of it that does not come and go (m/s): what carries a thing away in the end.
func steady(here: Color, cell: Vector4, top := 1.0) -> Vector2:
	var deep := maxf(sea.level - here.a, THIN)
	var fast := sqrt(GRAVITY * deep)
	var way := Vector2(cell.x, cell.y)
	var bed := Vector2(cell.z, cell.w)
	var slope := bed.length()
	var high := here.g * sea.swell
	var share := minf(high / deep, BORE)
	# Stokes: a crest carries a little more than the trough brings back. Breaking, far more.
	var flow := way * 0.5 * share * share * fast * (1.0 + here.b) * (top * 2.0 - 1.0)
	if slope < 0.001:
		return flow
	var up := bed / slope
	var side := Vector2(-up.y, up.x)
	var aslant := clampf(way.dot(side), -1.0, 1.0) * maxf(way.dot(up), 0.0) * 2.0
	var along := ALONG * clampf(slope, SLOPES.x, SLOPES.y) * sqrt(GRAVITY * high * 2.0) * aslant
	flow += side * clampf(along * here.b, -ALONG_MOST, ALONG_MOST)
	# What covers the flat of a beach has to come in over its edge.
	flow += up * clampf(rises / maxf(slope, FLATTEST), -TIDE_MOST, TIDE_MOST)
	return flow


## Hardest the water runs there in a wave (m/s).
func hardest(here: Color) -> float:
	var still := sea.level - here.a
	var high := here.g * sea.swell
	if still + high <= 0.0:
		return 0.0
	var deep := maxf(still, THIN)
	return minf(high / deep, BORE) * sqrt(GRAVITY * deep)


## Way the waves take (x, y) and slope of the bed, uphill (z, w), around a spot.
func lie(spot: Vector2) -> Vector4:
	var cell := Vector2i((spot - HarbourSea.CORNER).floor())
	cell = cell.clamp(Vector2i.ONE * 2, Vector2i.ONE * (HarbourSea.SIDE - 3))
	var key := cell.y * HarbourSea.SIDE + cell.x
	if _cells.has(key):
		return _cells[key]
	var east := sea.map.get_pixel(cell.x + 2, cell.y)
	var west := sea.map.get_pixel(cell.x - 2, cell.y)
	var south := sea.map.get_pixel(cell.x, cell.y + 2)
	var north := sea.map.get_pixel(cell.x, cell.y - 2)
	var way := Vector2(east.r - west.r, south.r - north.r).normalized()
	var found := Vector4(way.x, way.y, (east.a - west.a) * 0.25, (south.a - north.a) * 0.25)
	_cells[key] = found
	return found


static func _flat(flow: Vector2) -> Vector3:
	return Vector3(flow.x, 0.0, flow.y)
