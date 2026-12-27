## Pools and hummocks of the flat marsh: the land lies a hand's breadth over the lake for hundreds
## of metres, so a noise lowers some patches under the water and lifts others. Roads, points of
## interest and arenas keep their height; boardwalks do not need it.
##
## The pools are shallow (StillmereWater.POOL_MAX): they slow the player a little and never swim.
class_name MarshPools
extends RefCounted

## Ground higher than this over the water is a bank or a hill and stays as it is (m).
const FLAT_UP_TO := 0.95
## Metres in which the pools fade towards what must stay dry and towards the border of an area.
const FADE := 7.0
const DRY_KINDS: PackedStringArray = ["road", "trail", "tracking", "shortcut"]


## Changes `heights` (one float for each metre) in the areas of `spec`: areas ([x0, z0, x1, z1]),
## depth (m under the water), rise (m of the hummocks), metres (size of a pool), wet (0-1, share
## of water), path (m kept on each side of a road), dry ([x, z, radius] under the hamlets).
## Optional: flat_up_to and fade in place of the constants, poi (most metres kept around a point of
## interest) and fens, more specs of the same kind: a village on stilts has water between its posts.
static func carve(heights: Image, layout: StillmereLayout, spec: Dictionary) -> void:
	if spec.is_empty() or not layout.has_water():
		return
	for fen: Dictionary in spec.get("fens", []):
		carve(heights, layout, fen)
	var noise := FastNoiseLite.new()
	noise.seed = int(spec.get("seed", 1))
	noise.frequency = 1.0 / float(spec["metres"])
	noise.fractal_octaves = 3
	noise.domain_warp_enabled = true
	noise.domain_warp_amplitude = float(spec["metres"]) * 0.35
	var water := layout.water_level()
	var bed := water - float(spec["depth"])
	var rise := float(spec["rise"])
	var flat_up_to := float(spec.get("flat_up_to", FLAT_UP_TO))
	var fade := float(spec.get("fade", FADE))
	# The noise lies mostly between -0.5 and 0.5.
	var limit := 0.42 - 0.84 * float(spec["wet"])
	for area: Array in spec["areas"]:
		var box := Rect2i(int(area[0]), int(area[1]), 0, 0)
		box.end = Vector2i(int(area[2]), int(area[3]))
		var dry := _dry_map(box, layout, spec)
		for spot: Array in spec.get("dry", []):
			var centre := _spot(spot)
			_keep(dry, box, centre, centre, float(spot[2]), fade)
		var half := heights.get_width() / 2
		for z in range(box.position.y, box.end.y):
			for x in range(box.position.x, box.end.x):
				var free: float = dry[(z - box.position.y) * box.size.x + x - box.position.x]
				if free <= 0.0:
					continue
				var at := Vector2i(x + half, z + half)
				var high := heights.get_pixelv(at).r
				if high > water + flat_up_to or high < bed:
					continue
				free *= 1.0 - smoothstep(flat_up_to - 0.4, flat_up_to, high - water)
				var wave := noise.get_noise_2d(x, z)
				var pool := smoothstep(limit - 0.05, limit + 0.09, wave) * free
				var mound := smoothstep(-0.02, -0.34, wave - limit + 0.08) * free
				heights.set_pixelv(at, Color(lerpf(high, bed, pool) + rise * mound, 0.0, 0.0))


## The arena pools come from the heightmap as small discs with a steep bank, which at one vertex a
## metre read as squares of water: here their shore wanders and their bank slopes.
static func round_off(heights: Image, layout: StillmereLayout) -> void:
	if not layout.data.get("arenas", {}).has("hodag"):
		return
	var noise := FastNoiseLite.new()
	noise.seed = 208
	noise.frequency = 0.16
	var half := heights.get_width() / 2
	for pool: Dictionary in layout.arena("hodag").get("pools", []):
		var centre := Vector2(float(pool["x"]), float(pool["z"]))
		var radius := float(pool["r"])
		var bed := heights.get_pixelv(Vector2i(centre) + Vector2i(half, half)).r
		var reach := int(ceilf(radius * 1.8))
		var rim := heights.get_pixelv(Vector2i(centre) + Vector2i(half + reach, half)).r
		for z in range(-reach, reach + 1):
			for x in range(-reach, reach + 1):
				var at := Vector2i(centre) + Vector2i(x, z)
				var away := Vector2(x, z).length() * (1.0 + 0.7 * noise.get_noise_2d(at.x, at.y))
				var bank := smoothstep(radius * 0.25, radius * 1.45, away)
				if bank < 1.0:
					var pixel := at + Vector2i(half, half)
					heights.set_pixelv(pixel, Color(lerpf(bed, rim, bank), 0.0, 0.0))


## 1 where the ground may change, 0 where it must not, for every metre of `box`.
static func _dry_map(box: Rect2i, layout: StillmereLayout, spec: Dictionary) -> PackedFloat32Array:
	var path := float(spec["path"])
	var fade := float(spec.get("fade", FADE))
	var most := float(spec.get("poi", INF))
	var map := PackedFloat32Array()
	map.resize(box.get_area())
	for z in box.size.y:
		for x in box.size.x:
			var border := mini(mini(x, box.size.x - 1 - x), mini(z, box.size.y - 1 - z))
			map[z * box.size.x + x] = minf(1.0, border / FADE)
	var paths := layout.paths()
	for key: String in paths:
		var pts: Array = paths[key]["pts"]
		if paths[key]["kind"] not in DRY_KINDS:
			# A boardwalk needs firm ground only where it lands.
			_keep(map, box, _spot(pts[0]), _spot(pts[0]), path, fade)
			_keep(map, box, _spot(pts[-1]), _spot(pts[-1]), path, fade)
			continue
		for i in pts.size() - 1:
			_keep(map, box, _spot(pts[i]), _spot(pts[i + 1]), path, fade)
	for entry: Dictionary in layout.pois():
		var at := Vector2(float(entry["x"]), float(entry["z"]))
		_keep(map, box, at, at, minf(float(entry["r"]) + 1.0, most), fade)
	return map


static func _spot(point: Array) -> Vector2:
	return Vector2(float(point[0]), float(point[1]))


## Nothing changes within `clear` metres of the segment.
static func _keep(
	map: PackedFloat32Array, box: Rect2i, a: Vector2, b: Vector2, clear: float, fade: float
) -> void:
	var reach := Vector2.ONE * (clear + fade)
	var near := Rect2i(Rect2(a.min(b) - reach, (b - a).abs() + reach * 2.0)).intersection(box)
	for z in range(near.position.y, near.end.y):
		for x in range(near.position.x, near.end.x):
			var at := Vector2(x, z)
			var away := at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b))
			var index := (z - box.position.y) * box.size.x + x - box.position.x
			map[index] = minf(map[index], smoothstep(clear, clear + fade, away))
