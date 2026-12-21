## Pure helpers that turn world positions into map positions, shared by the
## round minimap and the notebook map. The map is north-up: world -Z is up
## on the page, +X is right. Height is ignored.
class_name MapProjection
extends RefCounted


## A world position on the ground plane: x stays x, z becomes y.
static func flat(world: Vector3) -> Vector2:
	return Vector2(world.x, world.z)


## Offset in pixels from the minimap centre (the player at `centre`).
static func to_minimap(world: Vector3, centre: Vector3, pixels_per_metre: float) -> Vector2:
	return (flat(world) - flat(centre)) * pixels_per_metre


## Unit direction on the map for a world forward vector; up when flat.
static func heading(forward: Vector3) -> Vector2:
	var dir := Vector2(forward.x, forward.z)
	return dir.normalized() if dir.length_squared() > 0.000001 else Vector2.UP


## World rectangle (ground plane) holding every point plus `padding` metres,
## at least `min_span` metres on each side, centred on the points.
static func fit_rect(points: PackedVector2Array, padding: float, min_span: float) -> Rect2:
	if points.is_empty():
		return Rect2(Vector2.ONE * -min_span * 0.5, Vector2.ONE * min_span)
	var rect := Rect2(points[0], Vector2.ZERO)
	for point in points:
		rect = rect.expand(point)
	rect = rect.grow(padding)
	var centre := rect.get_center()
	var span := Vector2(maxf(rect.size.x, min_span), maxf(rect.size.y, min_span))
	return Rect2(centre - span * 0.5, span)


## Pixels per metre that fit `world_rect` inside `page` without stretching.
static func page_scale(world_rect: Rect2, page: Rect2) -> float:
	if world_rect.size.x <= 0.0 or world_rect.size.y <= 0.0:
		return 1.0
	return minf(page.size.x / world_rect.size.x, page.size.y / world_rect.size.y)


## A world position on the page: `world_rect` fitted and centred in `page`.
static func to_page(world: Vector3, world_rect: Rect2, page: Rect2) -> Vector2:
	var scale := page_scale(world_rect, page)
	var offset := page.get_center() - world_rect.get_center() * scale
	return flat(world) * scale + offset


## The forward direction of `player`: its camera when it has one.
static func forward_of(player: Node3D) -> Vector3:
	if player == null:
		return Vector3.FORWARD
	var rig: Variant = player.get("camera_rig")
	if rig is Node and rig.has_method("forward"):
		return rig.forward()
	return -player.global_transform.basis.z


## A ragged, torn-paper outline around `centre`. Deterministic for a seed,
## so the edge of a known patch never flickers between frames.
static func torn_outline(
	centre: Vector2, radius: float, seed_value: int, points := 56, roughness := 0.16
) -> PackedVector2Array:
	var out := PackedVector2Array()
	var phase := float(posmod(seed_value, 997)) * 0.37
	for i in points:
		var angle := TAU * float(i) / float(points)
		var wave := 0.55 * sin(angle * 3.0 + phase) + 0.3 * sin(angle * 7.0 + phase * 1.7)
		var jitter := float(posmod(hash(seed_value * 131 + i), 1000)) / 1000.0 - 0.5
		var r := radius * (1.0 + roughness * (wave + jitter * 0.9))
		out.append(centre + Vector2(cos(angle), sin(angle)) * r)
	return out


## Merges overlapping outlines into single patches; holes are filled.
static func merge_patches(outlines: Array[PackedVector2Array]) -> Array[PackedVector2Array]:
	var merged: Array[PackedVector2Array] = []
	for outline in outlines:
		var current := outline
		var i := 0
		while i < merged.size():
			var joined := Geometry2D.merge_polygons(current, merged[i])
			var outer := _outers(joined)
			if outer.size() == 1:
				current = outer[0]
				merged.remove_at(i)
				i = 0
			else:
				i += 1
		merged.append(current)
	return merged


## A circle as a polygon, for clipping to the round minimap.
static func circle(centre: Vector2, radius: float, points := 48) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in points:
		var angle := TAU * float(i) / float(points)
		out.append(centre + Vector2(cos(angle), sin(angle)) * radius)
	return out


## The outer boundary when `polygons` is one shape with holes, else all of them.
static func _outers(polygons: Array[PackedVector2Array]) -> Array[PackedVector2Array]:
	if polygons.size() <= 1:
		return polygons
	var largest := 0
	for i in polygons.size():
		if _area(polygons[i]) > _area(polygons[largest]):
			largest = i
	for i in polygons.size():
		if i != largest and not Geometry2D.is_point_in_polygon(polygons[i][0], polygons[largest]):
			return polygons
	return [polygons[largest]]


static func _area(polygon: PackedVector2Array) -> float:
	var total := 0.0
	for i in polygon.size():
		var a := polygon[i]
		var b := polygon[(i + 1) % polygon.size()]
		total += a.x * b.y - b.x * a.y
	return absf(total) * 0.5
