extends GdUnitTestSuite
## The terraces above the Narrows harbour (design/levels/narrows/terrazze.md): catalogue,
## lift floors and walkable paths, read from the generated layout and heightmap.

const DATA := "res://src/levels/narrows/data/"
const PATHS: Array[String] = ["sail_terrace", "lift_walk", "smoke_terrace", "observatory_walk"]
## Reach of the hoist's top walkway from the lift's centre, towards +X (coast_terraces.py, m).
const WALKWAY_END := 4.2
## Height difference tolerated between a lift stop and the ground next to it (m).
const FLOOR_TOLERANCE := 0.1
## The hero's floor_max_angle (CharacterBody3D default, degrees).
const MAX_SLOPE := 45.0
const SAMPLE_STEP := 0.5


func _layout() -> StillmereLayout:
	return StillmereLayout.load_file(DATA + "narrows_layout.json")


## Heights of the r16 file in metres, row by row from north to south.
func _heights(layout: StillmereLayout) -> PackedFloat32Array:
	var limits := layout.height_range()
	var raw := FileAccess.get_file_as_bytes(DATA + String(layout.data["terrain"]["r16_file"]))
	var heights := PackedFloat32Array()
	heights.resize(raw.size() >> 1)
	for i in heights.size():
		heights[i] = lerpf(limits.x, limits.y, raw.decode_u16(i * 2) / 65535.0)
	return heights


## Bilinear height at world (x, z), one sample per metre, origin at the centre.
func _height_at(heights: PackedFloat32Array, side: int, x: float, z: float) -> float:
	var col := x + side / 2.0
	var row := z + side / 2.0
	var a := int(row) * side + int(col)
	var s := row - floorf(row)
	var t := col - floorf(col)
	var north := lerpf(heights[a], heights[a + 1], t)
	var south := lerpf(heights[a + side], heights[a + side + 1], t)
	return lerpf(north, south, s)


func _is_paved(layout: StillmereLayout, at: Vector2) -> bool:
	for r: Array in layout.data["paved"]:
		if at.x >= r[0] and at.y >= r[1] and at.x <= r[2] and at.y <= r[3]:
			return true
	return false


func test_every_terrace_object_is_in_a_catalogue() -> void:
	var kinds := ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(CedarDeepWorld.OBJECTS_PATH), true)
	kinds.merge(ObjectPlacer.load_kinds(NarrowsWorld.OBJECTS_PATH), true)
	var objects: Array = _layout().data["objects"].filter(
		func(item: Dictionary) -> bool: return String(item["zone"]).begins_with("terrace")
	)
	assert_array(objects).is_not_empty()
	assert_array(ObjectPlacer.missing_kinds(objects, kinds)).is_empty()


func test_lift_stops_match_the_paved_floors_beside_them() -> void:
	var layout := _layout()
	var heights := _heights(layout)
	var side := int(layout.data["terrain"]["size_m"])
	var lift: Dictionary = layout.data["lift"]
	# Boarded from the west at the bottom; left by the walkway to the east at the top.
	var stops := {
		"low": Vector2(float(lift["x"]) - 1.8, float(lift["z"])),
		"high": Vector2(float(lift["x"]) + WALKWAY_END, float(lift["z"])),
	}
	for stop: String in stops:
		var at: Vector2 = stops[stop]
		assert_bool(_is_paved(layout, at)).override_failure_message("%s not paved" % stop).is_true()
		(
			assert_float(_height_at(heights, side, at.x, at.y))
			. override_failure_message("%s stop: ground at %s is not %s m" % [stop, at, lift[stop]])
			. is_equal_approx(float(lift[stop]), FLOOR_TOLERANCE)
		)


func test_terrace_paths_are_walkable() -> void:
	var layout := _layout()
	var heights := _heights(layout)
	var side := int(layout.data["terrain"]["size_m"])
	var paths: Dictionary = layout.data["paths"]
	var steep := PackedStringArray()
	for key: String in PATHS:
		assert_bool(paths.has(key)).override_failure_message("missing path " + key).is_true()
		if not paths.has(key):
			continue
		var pts: Array = paths[key]["pts"]
		var worst := 0.0
		var worst_at := Vector2.ZERO
		for i in pts.size() - 1:
			var from := Vector2(pts[i][0], pts[i][1])
			var to := Vector2(pts[i + 1][0], pts[i + 1][1])
			var count := ceili(from.distance_to(to) / SAMPLE_STEP)
			var run := from.distance_to(to) / count
			for n in count:
				var a := from.lerp(to, float(n) / count)
				var b := from.lerp(to, float(n + 1) / count)
				var rise := (
					_height_at(heights, side, b.x, b.y) - _height_at(heights, side, a.x, a.y)
				)
				var slope := rad_to_deg(atan(absf(rise) / run))
				if slope > worst:
					worst = slope
					worst_at = b
		if worst > MAX_SLOPE:
			steep.append("%s: %.0f deg at %s" % [key, worst, worst_at])
	assert_array(steep).override_failure_message("\n".join(steep)).is_empty()
