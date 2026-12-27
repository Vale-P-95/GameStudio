## Flat stones laid across the Cedar Run where a trail meets it and nobody has built a bridge
## (plate cedar-deep-1-rocce-terreni). They stand a hand over the water, which is shallow enough to
## wade: no collision, and the ford is as easy to cross as before.
class_name FordStones
extends Node3D

const MODEL := "cd_wet_a"
## Metres between two stones, how far they go from the middle of the stream, and off the line.
const STEP := 0.92
const REACH := 3.3
const OFF_LINE := 0.16
## The model is this tall over its middle at scale 1, and shows this much over the water (m).
const HALF_HEIGHT := 0.19
const OVER_WATER := 0.10
## An object nearer than this (m) means that a bridge or a ford is there already.
const BUILT := 9.0
## Pieces that pass over the trail and help nobody across.
const NO_CROSSING: Array[String] = ["forest_mill_leat", "forest_leat_box"]
const VISIBLE_TO := 110.0
const LOOK := {
	"stone": "#6E6C80",
	"deep": "#33324A",
	"lichen": "#6F8240",
	"dust": "#3A3848",
	"library": "boulder_mossy",
	"library_metres": 1.0,
	"library_depth": 0.04
}


## `points` is the course of the stream; `height_at` a Callable(x, z) -> float.
func build(layout: StillmereLayout, points: Array, height_at: Callable) -> void:
	var paint := LandDressing.stone_material(LOOK)
	for ford: Array in fords(layout, points):
		var spots := _stones(ford, height_at)
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = CliffDressing.mesh_of(MODEL)
		if many.mesh == null:
			return
		many.instance_count = spots.size()
		for i in spots.size():
			many.set_instance_transform(i, spots[i])
		var part := MultiMeshInstance3D.new()
		part.name = "Ford%d" % get_child_count()
		part.multimesh = many
		part.position = Vector3(ford[0].x, 0.0, ford[0].y)
		part.material_override = paint
		part.visibility_range_end = VISIBLE_TO
		add_child(part)


## The stones of one ford, from its middle at height 0.
func _stones(ford: Array, height_at: Callable) -> Array[Transform3D]:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(ford[0].snapped(Vector2.ONE))
	var spots: Array[Transform3D] = []
	var water: float = height_at.call(ford[0].x, ford[0].y) + Brook.DEPTH
	var count := int(REACH / STEP)
	for i in range(-count, count + 1):
		var off := OFF_LINE * (1.0 if i % 2 == 0 else -1.0) + rng.randf_range(-0.07, 0.07)
		var from: Vector2 = ford[1] * STEP * i + ford[1].orthogonal() * off
		var size := rng.randf_range(0.78, 1.0)
		var ground: float = height_at.call(ford[0].x + from.x, ford[0].y + from.y)
		var top := maxf(water + OVER_WATER, ground + 0.07) + rng.randf_range(-0.025, 0.025)
		var turn := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * size)
		spots.append(Transform3D(turn, Vector3(from.x, top - HALF_HEIGHT * size, from.y)))
	return spots


## Where a path crosses the stream with no object of the layout near: [place, way across].
static func fords(layout: StillmereLayout, points: Array) -> Array:
	var found := []
	var paths := layout.paths()
	for key: String in paths:
		var line: Array = paths[key]["pts"]
		for i in line.size() - 1:
			for j in points.size() - 1:
				var a := Vector2(line[i][0], line[i][1])
				var b := Vector2(line[i + 1][0], line[i + 1][1])
				var hit: Variant = Geometry2D.segment_intersects_segment(
					a,
					b,
					Vector2(points[j][0], points[j][1]),
					Vector2(points[j + 1][0], points[j + 1][1])
				)
				if hit == null or not _is_free(layout, found, hit):
					continue
				# People cross where it is shortest, square to the current, however the trail comes in.
				var flow := Vector2(
					points[j + 1][0] - points[j][0], points[j + 1][1] - points[j][1]
				)
				found.append([hit as Vector2, flow.normalized().orthogonal()])
	return found


static func _is_free(layout: StillmereLayout, found: Array, at: Vector2) -> bool:
	for ford: Array in found:
		if at.distance_to(ford[0]) < BUILT:
			return false
	for item: Dictionary in layout.data.get("objects", []):
		if item["k"] in NO_CROSSING:
			continue
		if at.distance_to(Vector2(float(item["x"]), float(item["z"]))) < BUILT:
			return false
	return true
