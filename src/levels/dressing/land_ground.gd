## The painted ground of a land and what grows on it, driven by its dressing file: storybook
## paint of the terrain (`ground`), paths, thick grass and litter around the viewer
## (`grass_rings`), rock walls (`cliffs`), far horizon (`horizon`) and scattered props (`rules`).
## Every block is optional: a land without them keeps the plain terrain of the blockout.
class_name LandGround
extends RefCounted

## Painted ground above this blend (0-1) carries no grass.
const GRASS_PAINT_LIMIT := 0.6
## Litter (0-1) on open ground, and what the middle of a path adds.
const LITTER := 0.35
## Stones that show in the turf of a hill: strongest paint of their layer.
const TURF_STONES := 0.42
## The rim of a pavement: how much of its last slabs shows through the turf, and of the loose ones
## just outside, from the most overgrown to the cleanest (paint, 0-1).
const FRAY_IN := Vector2(0.52, 0.95)
const FRAY_OUT := Vector2(-0.30, 0.50)
## Grass keeps this far above the water (m).
const SHORE := 0.12
## Side (m) of the cells that know where a brook runs.
const WET_CELL := 0.5

## Reeds stand between these heights over the water (m), densest between the inner two.
const REED_BAND: Array[float] = [-0.75, -0.35, 0.18, 0.42]

## Half width of the painted band and of its soft border by path kind (m), and their layer.
var painted_paths: Dictionary = {}
var path_layer := 1
## Layers that hold no litter (slabs, ploughed soil).
var bare_layers: Array[int] = []
var water_level := -INF
var zones: LandZones
var grass: Array[GrassRing] = []
## Small discs where no grass grows, as (x, z, radius): around things to be seen
## and picked up. Set before the grass there is built.
var clearings: Array[Vector3] = []
var cliffs: CliffDressing
## Places trodden bare, or where water gathers: x, z and radius (m). The grass that follows
## the camera thins out there. To be filled before `build`.
var bare_spots: PackedVector3Array = []
## How far the edges of a painted path wander, against the usual wear, and the share of the
## paint (0-1) that needles and moss cover here and there.
var path_ragged := 1.0
var path_threadbare := 0.0
## Litter (0-1) that lies on a painted path besides the usual one.
var path_litter := 0.0
## Cart roads, as [points, half width (m)]: the ground shader draws their ruts (RoadMap). They
## win over the painted path on the same line. To be filled before `setup`.
var cart_roads: Array = []
## Bands swept clean of litter by who walks and drives there, as [points, half width (m)].
var swept: Array = []
## Wear of the painted edges.
var wear := FastNoiseLite.new()
## Hill whose steep sides are turf, not bare earth: x, z and radius (m). From `ground.turf_hill`.
var turf_hill := Vector3.ZERO

## Cells of WET_CELL metres under running water: no grass and no fallen needles stand up there.
var _wet := {}
var _reed_beds := FastNoiseLite.new()
var _dressing: LandDressing
var _terrain: Terrain3D
var _layout: StillmereLayout
var _rules: Dictionary = {}
var _height_at: Callable


func _init() -> void:
	wear.seed = 606
	wear.frequency = 0.16
	_reed_beds.seed = 909
	_reed_beds.frequency = 0.03


## `rules` is the dressing file of the land; `height_at` a Callable(x, z) -> float.
func setup(
	terrain: Terrain3D, layout: StillmereLayout, rules: Dictionary, height_at: Callable
) -> void:
	_terrain = terrain
	_layout = layout
	_rules = rules
	_height_at = height_at
	if layout.has_water():
		water_level = layout.water_level()
	if rules.has("ground"):
		var hill: Array = rules["ground"].get("turf_hill", [0, 0, 0])
		turf_hill = Vector3(float(hill[0]), float(hill[1]), float(hill[2]))
		TerrainQuality.paint_storybook(terrain, rules["ground"], patches(), _road_map())


## `patches` block of the land (GroundPatches), empty when it has none.
func patches() -> Dictionary:
	return _rules.get("patches", {})


## True when the land has a painted ground: its paths are painted too, not laid as ribbons.
func is_painted() -> bool:
	return _rules.has("ground")


## True when the paths of this kind are painted on the ground.
func paints(kind: String) -> bool:
	return is_painted() and painted_paths.has(kind)


## Adds to `host` the scattered dressing, the rock walls, the grass and the horizon.
func build(host: Node3D) -> LandDressing:
	var size := _layout.terrain_size()
	var dressing := LandDressing.new()
	dressing.name = "Dressing"
	host.add_child(dressing)
	dressing.build(_rules, _layout, size, _height_at, zones)
	_dressing = dressing
	if _rules.has("horizon"):
		var horizon := HorizonRing.new()
		horizon.name = "Horizon"
		horizon.setup(_rules["horizon"], size * 0.5, _height_at, patches())
		host.add_child(horizon)
	if _rules.has("cliffs"):
		cliffs = CliffDressing.new()
		cliffs.name = "Cliffs"
		host.add_child(cliffs)
		cliffs.build(_rules["cliffs"], patches(), _layout, size, _height_at)
	var meadow: MeadowMap = null
	if LightInMatter.is_on() and _rules.has("grass_rings"):
		meadow = _meadow_map()
		TerrainQuality.shade_under_grass(_terrain, meadow)
	for spec: Dictionary in _rules.get("grass_rings", []):
		var ring := GrassRing.new()
		ring.name = "GrassRing%d" % grass.size()
		var allowed := holds_litter if spec.get("litter", false) else grows_grass
		if spec.get("reeds", false):
			allowed = grows_reeds
		# Pebbles are no grass, and the reeds stand in the water, out of the map.
		var is_grass: bool = not spec.get("litter", false) and not spec.get("reeds", false)
		ring.setup(spec, patches(), _height_at, allowed, zones, meadow if is_grass else null)
		host.add_child(ring)
		grass.append(ring)
	return dressing


## Grass (0-1) stays inside the land and out of the water, and thins out towards roads,
## squares, fields and stream.
func grows_grass(x: float, z: float) -> float:
	if _is_off_land(x, z):
		return 0.0
	var room := 1.0
	for disc in clearings:
		var away := Vector2(x - disc.x, z - disc.y).length()
		room = minf(room, smoothstep(disc.z * 0.55, disc.z, away))
	if room <= 0.0:
		return 0.0
	var spot := Vector3(x, 0.0, z)
	var data := _terrain.data
	# On a steep bank, painted or not, the bare earth shows.
	var slopes := MeadowMap.flat_at(x, z, turf_hill)
	var flat := smoothstep(slopes.x, slopes.y, data.get_normal(spot).y) * (1.0 - bareness(x, z))
	if data.get_control_auto(spot):
		return flat * room
	return flat * room * (1.0 - smoothstep(0.05, GRASS_PAINT_LIMIT, data.get_control_blend(spot)))


## Keeps grass and litter out of the bed of a brook: on a hand of water they stood over the surface
## and hid it. To be called before `build`.
func run_water(brook: Brook) -> void:
	var reach := ceili(brook.course_width * 0.5 / WET_CELL)
	for at in brook.course:
		var middle := Vector2i((at / WET_CELL).floor())
		for j in range(-reach, reach + 1):
			for i in range(-reach, reach + 1):
				if Vector2(i, j).length() * WET_CELL <= brook.course_width * 0.5:
					_wet[middle + Vector2i(i, j)] = true


## The same for the still water of a basin.
func fill_basin(basin: Rect2) -> void:
	var from := Vector2i((basin.position / WET_CELL).floor())
	var to := Vector2i((basin.end / WET_CELL).floor())
	for j in range(from.y, to.y + 1):
		for i in range(from.x, to.x + 1):
			_wet[Vector2i(i, j)] = true


func is_under_water(x: float, z: float) -> bool:
	return _wet.has(Vector2i(floori(x / WET_CELL), floori(z / WET_CELL)))


## 1 in the middle of a bare spot, 0 out of all of them.
func bareness(x: float, z: float) -> float:
	if is_under_water(x, z):
		return 1.0
	var bare := 0.0
	for spot in bare_spots:
		var away := Vector2(x - spot.x, z - spot.y).length()
		bare = maxf(bare, 1.0 - smoothstep(spot.z * 0.7, spot.z, away))
	return bare


## Reeds (0-1) stand in wide beds along the shore, their feet in shallow water or wet mud, away
## from paths and points of interest.
func grows_reeds(x: float, z: float) -> float:
	var half := _layout.terrain_size() * 0.5 - 1.0
	if absf(x) > half or absf(z) > half or not is_finite(water_level):
		return 0.0
	var over := float(_height_at.call(x, z)) - water_level
	if over < REED_BAND[0] or over > REED_BAND[3]:
		return 0.0
	var bed := smoothstep(-0.05, 0.22, _reed_beds.get_noise_2d(x, z))
	if bed <= 0.0 or _dressing.is_kept_clear(x, z):
		return 0.0
	var wet := smoothstep(REED_BAND[0], REED_BAND[1], over)
	return bed * wet * (1.0 - smoothstep(REED_BAND[2], REED_BAND[3], over))


## Pebbles, twigs and straw (0-1) lie everywhere but on the bare layers; the middle of a path
## holds fewer of them than its edges.
func holds_litter(x: float, z: float) -> float:
	if _is_off_land(x, z) or is_under_water(x, z) or _is_swept(x, z):
		return 0.0
	var spot := Vector3(x, 0.0, z)
	var data := _terrain.data
	if data.get_control_auto(spot):
		return LITTER
	if data.get_control_overlay_id(spot) in bare_layers:
		return 0.0
	var paint := data.get_control_blend(spot)
	return LITTER + 0.35 * sin(PI * paint) + path_litter * paint


func _is_swept(x: float, z: float) -> bool:
	var at := Vector2(x, z)
	for band: Array in swept:
		var points: Array = band[0]
		for i in points.size() - 1:
			var a := Vector2(float(points[i][0]), float(points[i][1]))
			var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
			if at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b)) < float(band[1]):
				return true
	return false


func _is_off_land(x: float, z: float) -> bool:
	var half := _layout.terrain_size() * 0.5 - 1.0
	if absf(x) > half or absf(z) > half:
		return true
	return is_finite(water_level) and float(_height_at.call(x, z)) < water_level + SHORE


## Turf on the hill of the land (`turf_hill`), where the slope alone would lay bare earth: the grass
## layer everywhere, `stones` in small pockets. Call before the other paint.
func paint_turf(stones: int) -> void:
	var middle := Vector2(turf_hill.x, turf_hill.y)
	var reach := ceili(turf_hill.z)
	for x in range(int(middle.x) - reach, int(middle.x) + reach + 1):
		for z in range(int(middle.y) - reach, int(middle.y) + reach + 1):
			var away := middle.distance_to(Vector2(x, z)) / maxf(turf_hill.z, 1.0)
			if away >= 1.0:
				continue
			# The border is ragged: turf gives way to earth in patches.
			if away + wear.get_noise_2d(x * 0.5, z * 0.5) * 0.25 > 0.95:
				continue
			var pocket := smoothstep(0.12, 0.45, wear.get_noise_2d(x + 500.0, z))
			paint_point(Vector2(x, z), stones, pocket * TURF_STONES)


## Paints every path whose kind is in `painted_paths`.
func paint_paths() -> void:
	for line: Array in _painted_lines():
		paint_line(
			line[0],
			float(line[1][0]),
			float(line[1][1]),
			path_layer,
			1.0,
			path_ragged,
			path_threadbare
		)


## A band along `points`: full within `core` metres, gone after `soft` more. `strength` (0-1) is
## the paint at the heart of the line; `ragged` and `threadbare` as for the paths.
func paint_line(
	points: Array,
	core: float,
	soft: float,
	layer: int,
	strength := 1.0,
	ragged := 1.0,
	threadbare := 0.0
) -> void:
	var reach := core + soft
	for i in points.size() - 1:
		var a := Vector2(float(points[i][0]), float(points[i][1]))
		var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
		var low := (a.min(b) - Vector2.ONE * reach).floor()
		var high := (a.max(b) + Vector2.ONE * reach).ceil()
		for x in range(int(low.x), int(high.x) + 1):
			for z in range(int(low.y), int(high.y) + 1):
				var at := Vector2(x, z)
				var away := at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b))
				# Worn edges, never parallel to the road.
				var worn := wear.get_noise_2d(x, z)
				away += worn * minf(core * 0.55, 1.6) * ragged
				var paint := strength * (1.0 - smoothstep(0.0, 0.5, worn) * threadbare)
				if away < reach:
					paint_point(at, layer, paint * (1.0 - smoothstep(core, reach, away)))


## Covers a polygon with one layer, over whatever was painted before.
func paint_area(points: Array, layer: int) -> void:
	var shape := PackedVector2Array()
	for point: Array in points:
		shape.append(Vector2(float(point[0]), float(point[1])))
	var box := Rect2(shape[0], Vector2.ZERO)
	for point in shape:
		box = box.expand(point)
	for x in range(ceili(box.position.x), floori(box.end.x) + 1):
		for z in range(ceili(box.position.y), floori(box.end.y) + 1):
			var spot := Vector3(x, 0.0, z)
			# An area may run off the edge of the land, as a road may.
			if (
				_terrain.data.has_regionp(spot)
				and Geometry2D.is_point_in_polygon(Vector2(x, z), shape)
			):
				_terrain.data.set_control_blend(spot, 0.0)
				paint_point(Vector2(x, z), layer, 1.0)


## Lets the turf into the straight border of the pavements painted by `paint_area` with `layers`: it
## creeps between the last slabs, and a few of them lie in the grass outside. Call after all the
## areas; a side where two pavements or a pavement and a road meet stays whole.
func fray_edges(areas: Array[Rect2], layers: Array[int]) -> void:
	var data := _terrain.data
	var rims: Dictionary[Vector2i, Vector2] = {}
	for area in areas:
		var low := Vector2i(area.position.floor()) - Vector2i.ONE
		var high := Vector2i(area.end.ceil()) + Vector2i.ONE
		for x in range(low.x, high.x + 1):
			for z in range(low.y, high.y + 1):
				var inside := _paved_with(x, z, layers)
				if inside < 0 or not data.has_regionp(Vector3(x, 0.0, z)):
					continue
				for side: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
					var next := Vector2i(x, z) + side
					var spot := Vector3(next.x, 0.0, next.y)
					if data.has_regionp(spot) and data.get_control_auto(spot):
						rims[Vector2i(x, z)] = Vector2(inside, 1.0)
						rims[next] = Vector2(inside, 0.0)
	for at in rims:
		var span := FRAY_IN if rims[at].y > 0.5 else FRAY_OUT
		var worn := clampf(0.5 + wear.get_noise_2d(at.x * 2.3, at.y * 2.3) * 1.3, 0.0, 1.0)
		var paint := lerpf(span.x, span.y, worn)
		if rims[at].y > 0.5:
			data.set_control_blend(Vector3(at.x, 0.0, at.y), paint)
		elif paint > 0.0:
			paint_point(Vector2(at), int(rims[at].x), paint)


## The layer of `layers` that wholly covers a ground vertex, or -1.
func _paved_with(x: int, z: int, layers: Array[int]) -> int:
	var spot := Vector3(x, 0.0, z)
	var data := _terrain.data
	if not data.has_regionp(spot) or data.get_control_auto(spot):
		return -1
	if data.get_control_blend(spot) < 1.0:
		return -1
	var layer := data.get_control_overlay_id(spot)
	return layer if layer in layers else -1


## Blends `layer` over layer 0 at one ground vertex; the strongest paint wins.
func paint_point(at: Vector2, layer: int, strength: float) -> void:
	var data := _terrain.data
	var spot := Vector3(at.x, 0.0, at.y)
	if not data.has_regionp(spot):  # a road may run off the edge of the land
		return
	if not data.get_control_auto(spot) and data.get_control_blend(spot) > strength:
		return
	data.set_control_auto(spot, false)
	data.set_control_base_id(spot, 0)
	data.set_control_overlay_id(spot, layer)
	data.set_control_blend(spot, strength)


## Hands the painted control map to the renderer. Call once, after all the paint.
func finish_paint() -> void:
	_terrain.data.update_maps(Terrain3DRegion.TYPE_CONTROL)


func _painted_lines() -> Array:
	var lines := []
	var paths := _layout.paths()
	for key: String in paths:
		var band: Array = painted_paths.get(paths[key]["kind"], [])
		if not band.is_empty():
			lines.append([paths[key]["pts"], band])
	return lines


## The grass of the land as the light sees it: the same rules as `grows_grass`, all at once.
func _meadow_map() -> MeadowMap:
	var discs := clearings.map(
		func(disc: Vector3) -> Array: return [Vector2(disc.x, disc.y), disc.z, 0.55]
	)
	for spot in bare_spots:
		discs.append([Vector2(spot.x, spot.y), spot.z, 0.7])
	var map := MeadowMap.new(_rules["grass_rings"], _layout.terrain_size())
	map.turf_hill = turf_hill
	map.read_ground(_terrain.data, discs, water_level + SHORE)
	return map


func _road_map() -> Image:
	var lines := _painted_lines().map(func(line: Array) -> Array: return [line[0], line[1][0]])
	return RoadMap.build(cart_roads + lines, _layout.terrain_size())
