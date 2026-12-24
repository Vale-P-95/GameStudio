## Zones of the grown hamlet, one JSON file each in `data/zones/`, so that two pieces of work never
## edit the same file. Every list of a zone file (objects, trodden, lanes, paved, lamps, fires,
## smokes, pois, carve, rotten_boards, views...) is appended to the layout list of the same name;
## `kinds` joins the object catalogue.
class_name HollowPlainsZones
extends RefCounted

const DIR := "res://src/levels/hollow_plains/data/zones/"


## The zone files of `dir`, in name order, as { file name: parsed dictionary }.
static func load_all(dir: String = DIR) -> Dictionary:
	var zones := {}
	var names := Array(DirAccess.get_files_at(dir))
	names.sort()
	for file: String in names:
		if not file.ends_with(".json"):
			continue
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(dir + file))
		if parsed is Dictionary:
			zones[file] = parsed
		else:
			push_error("HollowPlainsZones: %s is not a JSON object" % file)
	return zones


## Appends the lists of every zone to `data`, the parsed layout.
static func merge(data: Dictionary, zones: Dictionary) -> void:
	for zone: Dictionary in zones.values():
		for key: String in zone:
			if zone[key] is Array:
				data[key] = (data.get(key, []) as Array) + (zone[key] as Array)


## The catalogue `kinds` with the kinds of every zone added to it.
static func kinds_with(kinds: Dictionary, zones: Dictionary) -> Dictionary:
	var all := kinds.duplicate()
	for zone: Dictionary in zones.values():
		all.merge(zone.get("kinds", {}))
	return all


## Digs or levels the heightmap (one pixel per metre, origin at the centre, heights in metres).
## A spec is { "poly": [[x, z], ...], "depth": metres below the ground, or "y": height to level to,
## "ramp": metres from the border to the full change (0 = a sharp edge for a stone wall) }.
## Specs apply in order.
static func carve(heights: Image, specs: Array) -> void:
	var half := heights.get_width() / 2
	for spec: Dictionary in specs:
		var poly := PackedVector2Array()
		for p: Array in spec["poly"]:
			poly.append(Vector2(float(p[0]), float(p[1])))
		var box := Rect2(poly[0], Vector2.ZERO)
		for p in poly:
			box = box.expand(p)
		var ramp := float(spec.get("ramp", 0.0))
		for z in range(floori(box.position.y), ceili(box.end.y) + 1):
			for x in range(floori(box.position.x), ceili(box.end.x) + 1):
				var at := Vector2(x, z)
				if not Geometry2D.is_point_in_polygon(at, poly):
					continue
				var weight := 1.0
				if ramp > 0.0:
					weight = clampf(_to_border(at, poly) / ramp, 0.0, 1.0)
				var pixel := Vector2i(x + half, z + half)
				var high := heights.get_pixelv(pixel).r
				var goal := float(spec["y"]) if spec.has("y") else high - float(spec["depth"])
				heights.set_pixelv(pixel, Color(lerpf(high, goal, weight), 0.0, 0.0))


static func _to_border(at: Vector2, poly: PackedVector2Array) -> float:
	var near := INF
	for i in poly.size():
		var on := Geometry2D.get_closest_point_to_segment(at, poly[i], poly[(i + 1) % poly.size()])
		near = minf(near, at.distance_to(on))
	return near
