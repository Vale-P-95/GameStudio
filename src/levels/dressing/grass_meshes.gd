## Patches of grass built in code: each mesh is about one square metre of mixed tufts, so a few
## thousand instances make a thick meadow. Vertex colour feeds storybook_grass.gdshader:
## R = height along the blade, G = random per blade, B = ear of the seed heads, A = edge of the
## blade a corner is on: 0.5 in the middle and for all the rest, and each side of it as far as the
## blade is wide there (see EDGE_SPAN), or 0 and 1 while LightInMatter is on.
class_name GrassMeshes
extends RefCounted

## Tufts of a patch by kind: [count, blades, height (m), lean (m), half width (m), bends].
## The kinds without a prefix stand under the player, `mid_` ones past 15 m, `far` past 40 m.
const KINDS := {
	"dry": [[6, 9, 0.20, 0.20, 0.008, 3], [2, 7, 0.40, 0.24, 0.008, 3]],
	"meadow": [[9, 11, 0.34, 0.20, 0.008, 3], [3, 7, 0.52, 0.24, 0.008, 3]],
	"tall": [[7, 10, 0.58, 0.28, 0.009, 3], [4, 9, 0.30, 0.20, 0.009, 3]],
	"mid_dry": [[7, 5, 0.24, 0.20, 0.016, 2]],
	"mid_meadow": [[10, 6, 0.38, 0.22, 0.016, 2]],
	"mid_tall": [[9, 6, 0.55, 0.28, 0.017, 2]],
	# The rice of the terraces from afar: fewer blades, twice as wide.
	"far_tall": [[6, 5, 0.55, 0.28, 0.034, 1]],
	"far": [[11, 5, 0.48, 0.26, 0.036, 1]],
	"barley": [[5, 9, 0.66, 0.30, 0.008, 4], [3, 8, 0.34, 0.22, 0.008, 3]],
	"mid_barley": [[8, 6, 0.62, 0.30, 0.018, 2]],
	"plume": [[2, 9, 0.95, 0.42, 0.010, 3]],
	"wheat": [[4, 8, 0.62, 0.16, 0.010, 2]],
	"reed": [[3, 8, 1.25, 0.34, 0.017, 3]],
	"lavender": [[5, 12, 0.34, 0.20, 0.009, 2]],
	"reeds": [[4, 9, 1.55, 0.42, 0.014, 4], [3, 7, 0.95, 0.46, 0.013, 3]],
	"mid_reeds": [[5, 7, 1.50, 0.44, 0.026, 2]],
	"cattail": [[4, 10, 1.45, 0.24, 0.013, 3]],
	"mid_cattail": [[4, 7, 1.45, 0.24, 0.026, 2]],
	"far_reeds": [[8, 5, 1.55, 0.44, 0.055, 1]],
	"tussock": [[3, 46, 0.62, 0.62, 0.009, 4]],
	"mid_tussock": [[3, 18, 0.62, 0.62, 0.022, 2]],
	"fern": [[3, 11, 0.42, 0.46, 0.030, 3], [3, 8, 0.22, 0.26, 0.022, 2]],
}
## Seed heads per patch by kind: [count, height (m), spikes, width against the finest].
const EARS := {
	"meadow": [2, 0.70, 7, 1.0],
	"tall": [6, 0.92, 7, 1.0],
	"mid_meadow": [1, 0.70, 3, 2.0],
	"mid_tall": [4, 0.92, 3, 2.0],
	"far_tall": [2, 0.92, 2, 4.0],
	"far": [2, 0.85, 2, 3.0],
	"barley": [9, 1.22, 11, 1.7],
	"mid_barley": [6, 1.22, 5, 2.6],
	"plume": [6, 1.65, 9, 1.9],
	"wheat": [11, 0.95, 7, 1.7],
	"reed": [5, 1.75, 8, 2.2],
	"lavender": [46, 0.62, 8, 1.35],
	"reeds": [7, 2.05, 15, 1.9],
	"mid_reeds": [5, 2.05, 8, 2.8],
	"far_reeds": [4, 2.0, 3, 5.0],
	"tussock": [3, 0.95, 7, 1.0],
}
## Kinds that grow as one tight bush: radius (m) that holds the tufts and the ears.
const BUSHES := {
	"lavender": 0.30, "fern": 0.16, "tussock": 0.13, "mid_tussock": 0.13, "cattail": 0.34
}
## Cattails by kind: [stems, height (m), sides of the brown head].
const CATTAILS := {"cattail": [5, 1.75, 7], "mid_cattail": [4, 1.75, 3]}
## Water lilies by kind: [pads, width of a pad (m), flowers].
const LILIES := {"lilies": [13, 0.19, 1], "lilies_bloom": [10, 0.21, 3]}
## Flowers by kind: [stems, height (m), petals, petal length (m), how far they open (0-1)].
const FLOWERS := {
	"daisy": [7, 0.36, 9, 0.034, 0.95],
	"poppy": [5, 0.52, 5, 0.052, 0.62],
	"cornflower": [6, 0.55, 9, 0.034, 0.55],
	"thistle": [4, 0.80, 13, 0.042, 0.28],
}
## Ferns by kind: [plants, fronds, length (m), pairs of leaflets on a frond].
## Fronds with at least this many pairs of leaflets are seen from near.
const LEAFLET_PAIRS := 9
const FERNS := {
	"fern": [1, 9, 0.85, 17],
	"ferns_small": [3, 7, 0.42, 11],
	"mid_fern": [1, 8, 0.85, 5],
}
## Mushrooms by kind: [count, height (m), width of the cap (m)].
const MUSHROOMS := {"mushrooms": [7, 0.13, 0.055]}
## How far apart the cushions of a patch of moss are (m): they overlap in one mat.
const MOSS_STEP := 0.115
## Moss by kind: [cushions, width (m), height against the width, sprigs on a cushion, sides,
## rings].
const MOSS := {
	"moss": [13, 0.15, 0.24, 92, 9, 3],
	"mid_moss": [9, 0.18, 0.24, 0, 11, 4],
	"far_moss": [9, 0.18, 0.24, 0, 6, 2],
}
## Kinds that lay their pieces exactly like another one: its simpler version for the distance.
const SAME_LAY := {"far_moss": "mid_moss"}
## Distance (m) where a patch of the rings gives way to its simpler version.
const SIMPLER := {"mid_moss": ["far_moss", 26.0]}
## Mown straw by kind: [rows, clumps in a row, stems in a clump, height (m), lying stalks, grains,
## stalks combed in one small heap]. A patch is STUBBLE_SIDE wide: laid on a grid of that step
## (`rows` of ScatterSource) its rows run on from one patch to the next.
const STRAW := {
	"stubble": [3, 9, 4, 0.17, 12, 0, 0],
	"loose_straw": [0, 0, 0, 0.0, 46, 16, 0],
	"straw_heap": [0, 0, 0, 0.0, 14, 6, 96],
}
const STUBBLE_SIDE := 1.2
## Levels of a scattered patch: [from (m), one blade kept in, growth of its width]. Each share is a
## multiple of the one before, so the blades that stay are the same; gradual_width in
## gradual.gdshaderinc draws the widths and must follow these numbers.
const THINNER := [[18.0, 2, 1.4], [42.0, 6, 2.3]]
## Triangles under which a patch is left whole.
const SMALL_PATCH := 90
const GOLDEN := 2.39996
## The top of a stand of blades against the mean height of their area: its blades thin out upwards
## like exp(-3.35 height / top) (meadow_light.gdshaderinc). Fitted on the grass of the Plains.
const TOP_BY_MEAN := 2.7
## Blades of a tight bush that count against the light: the others stand right behind them.
const BUSH_SHARE := 0.4
## Half width (m) of a blade whose edges would be written as 0 and 1.
const EDGE_SPAN := 0.07
## Ground a patch covers (m²): its tufts stand within 0.62 m of the middle.
const PATCH_GROUND := 1.2

## Stands already measured, by kind (see `stand`).
static var _stands: Dictionary[String, Vector2] = {}


## True for the kinds made of standing blades: those that shade each other like a meadow. Flowers,
## ferns, moss, mushrooms and water lilies are not.
static func is_blades(kind: String) -> bool:
	return KINDS.has(kind) and not FERNS.has(kind)


## What a patch of blades is for the light: height (m) of the top of its grass and square metres
## of blade it puts before the light, at size 1. Zero for the kinds that are not blades.
static func stand(kind: String) -> Vector2:
	if not is_blades(kind):
		return Vector2.ZERO
	if not _stands.has(kind):
		var arrays := patch(kind).surface_get_arrays(0)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var area := 0.0
		var heights := 0.0
		for t in range(0, index.size(), 3):
			var a := points[index[t]]
			var b := points[index[t + 1]]
			var c := points[index[t + 2]]
			var piece := (b - a).cross(c - a).length() * 0.5
			area += piece
			heights += piece * (a.y + b.y + c.y) / 3.0
		var in_the_way := area * (BUSH_SHARE if BUSHES.has(kind) else 1.0)
		_stands[kind] = Vector2(TOP_BY_MEAN * heights / area, in_the_way)
	return _stands[kind]


## Mesh of a kind with its simpler version inside, when there is one (see SIMPLER).
static func patch_with_levels(kind: String) -> ArrayMesh:
	if not SIMPLER.has(kind):
		return LodMesh.packed(patch(kind))
	return joined([patch(kind), patch(SIMPLER[kind][0])], [SIMPLER[kind][1]])


## A scattered patch with its thinner levels inside. `finest` 1 or 2 starts from a thinner one:
## the shadow of a bush does not need every leaf.
static func patch_for_scatter(kind: String, finest: int = 0) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.create_from(patch(kind), 0)
	tool.index()
	var whole := tool.commit()
	if whole.surface_get_array_index_len(0) / 3 < SMALL_PATCH:
		return LodMesh.packed(whole)
	if GradualLevels.trial("g"):
		var levels: Array[ArrayMesh] = [whole]
		for step: Array in [[18.0, 2, 1.4], [42.0, 5, 2.1]]:
			levels.append(ThinMesh.of_patch(whole, step[1], step[2]))
		var ends := THINNER.map(func(step: Array) -> float: return step[0])
		return joined(levels.slice(finest), ends.slice(finest))
	return LodMesh.thin_out(whole, THINNER, finest)


## One mesh out of several patches, the finest first; `ends`: where each gives way (m).
static func joined(patches: Array[ArrayMesh], ends: Array) -> ArrayMesh:
	var levels: Array[Mesh] = []
	for source in patches:
		var tool := SurfaceTool.new()
		tool.create_from(source, 0)
		tool.index()
		levels.append(tool.commit())
	var whole := ArrayMesh.new()
	LodMesh.join(whole, levels, ends, "", not GradualLevels.trial("g"))
	return whole


## Mesh of a kind. The same kind always gives the same mesh.
static func patch(kind: String) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(SAME_LAY.get(kind, kind))
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	# UV holds the foot of the blade in the patch (x, z), so that a whole blade gives way together
	# when something treads on it. What sets no foot moves with the middle of the patch.
	surface.set_uv(Vector2.ZERO)
	if FLOWERS.has(kind):
		_add_flowers(surface, rng, FLOWERS[kind])
		return surface.commit()
	if FERNS.has(kind):
		_add_ferns(surface, rng, FERNS[kind])
		return surface.commit()
	if MOSS.has(kind):
		_add_moss(surface, rng, MOSS[kind])
		return surface.commit()
	if MUSHROOMS.has(kind) or STRAW.has(kind):
		if STRAW.has(kind):
			_add_straw(surface, rng, STRAW[kind])
		else:
			_add_mushrooms(surface, rng, MUSHROOMS[kind])
		return surface.commit()
	if LILIES.has(kind):
		_add_lilies(surface, rng, LILIES[kind])
		return surface.commit()
	if CATTAILS.has(kind):
		_add_cattails(surface, rng, CATTAILS[kind])
	var placed := 0
	for group: Array in KINDS[kind]:
		for i in int(group[0]):
			var ring := 0.62 * sqrt((placed + 0.5) / 12.0)
			var angle := GOLDEN * placed + rng.randf_range(-0.4, 0.4)
			var root := Vector3(cos(angle), 0.0, sin(angle)) * minf(ring, BUSHES.get(kind, ring))
			_add_tuft(surface, rng, root, group)
			placed += 1
	if EARS.has(kind):
		for i in int(EARS[kind][0]):
			var spot := Vector3(rng.randf_range(-0.5, 0.5), 0.0, rng.randf_range(-0.5, 0.5))
			if BUSHES.has(kind):
				var out := Vector2.from_angle(GOLDEN * i) * float(BUSHES[kind])
				spot = Vector3(out.x, 0.0, out.y) * sqrt((i + 0.5) / float(EARS[kind][0]))
			_add_ear(surface, rng, spot, EARS[kind])
	surface.index()
	return surface.commit()


## What the sickle leaves: stiff stems cut at one height, in straight rows along X, and stalks
## that lie as they were combed. The cut end takes the ear colour, so wind and tips leave it be.
static func _add_straw(surface: SurfaceTool, rng: RandomNumberGenerator, spec: Array) -> void:
	for row in int(spec[0]):
		for clump in int(spec[1]):
			var x := ((clump + 0.5) / float(spec[1]) - 0.5) * STUBBLE_SIDE + rng.randfn(0.0, 0.012)
			var z := ((row + 0.5) / float(spec[0]) - 0.5) * STUBBLE_SIDE + rng.randfn(0.0, 0.014)
			for i in int(spec[2]):
				var out := Vector3(rng.randfn(0.0, 0.022), 0.0, rng.randfn(0.0, 0.016))
				var foot := Vector3(x, -0.03, z) + out
				var top := (
					foot + out * 0.7 + Vector3.UP * (float(spec[3]) * rng.randf_range(0.93, 1.05))
				)
				var side := Vector3.RIGHT.rotated(Vector3.UP, rng.randf() * PI) * 0.0055
				_add_stalk(
					surface, foot, top, side, Vector3.UP * 1.4 + out * 12.0, rng.randf(), 0.05
				)
	for i in int(spec[4]):
		var at := _around_the_patch(rng)
		var angle := rng.randfn(0.35, 0.32) if int(spec[0]) > 0 else rng.randf() * TAU
		var way := Vector3(cos(angle), rng.randf_range(-0.05, 0.10), sin(angle))
		way *= rng.randf_range(0.07, 0.17)
		var side := Vector3(-way.z, 0.0, way.x).normalized() * 0.0052
		at.y = rng.randf_range(0.015, 0.045)
		_add_stalk(surface, at - way, at + way, side, Vector3.UP, rng.randf(), 0.42)
	for i in int(spec[6]):
		# From the dark bottom of the heap to its lit back, all raked the same way.
		var share := (i + 0.5) / float(spec[6])
		var across := rng.randf_range(-1.0, 1.0)
		var back := 0.20 * share * (1.0 - across * across)
		var at := Vector3(rng.randfn(0.0, 0.10), 0.02 + back, across * 0.24)
		var angle := rng.randfn(0.0, 0.16)
		var way := Vector3(cos(angle), rng.randf_range(-0.10, 0.04), sin(angle))
		way *= rng.randf_range(0.20, 0.36)
		var side := Vector3(-way.z, 0.0, way.x).normalized() * 0.007
		var lit := Vector3(0.0, 1.0, across * 0.8)
		_add_stalk(surface, at - way, at + way, side, lit, rng.randf(), 0.08 + 0.34 * share)
	for i in int(spec[5]):
		var at := _around_the_patch(rng) * 0.7 + Vector3.UP * 0.014
		var way := Vector3.RIGHT.rotated(Vector3.UP, rng.randf() * TAU) * 0.016
		_add_stalk(surface, at - way, at + way, way.cross(Vector3.UP) * 0.5, Vector3.UP, 0.02, 0.30)


static func _around_the_patch(rng: RandomNumberGenerator) -> Vector3:
	var spot := Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * STUBBLE_SIDE * 0.55
	return Vector3(spot.x, 0.0, spot.y)


## A stiff stalk, as wide at the cut end as at the foot; `low`: height share of its foot.
static func _add_stalk(
	surface: SurfaceTool,
	from: Vector3,
	to: Vector3,
	side: Vector3,
	way: Vector3,
	tone: float,
	low: float
) -> void:
	surface.set_uv(Vector2((from.x + to.x) * 0.5, (from.z + to.z) * 0.5))
	var normal := way.normalized()
	for corner: Array in [
		[from - side, low, 0.0],
		[from + side, low, 0.0],
		[to + side, 0.42, 1.0],
		[from - side, low, 0.0],
		[to + side, 0.42, 1.0],
		[to - side, 0.42, 1.0],
	]:
		_vertex(surface, corner[0], normal, corner[1], tone, corner[2])


static func _add_tuft(
	surface: SurfaceTool, rng: RandomNumberGenerator, root: Vector3, group: Array
) -> void:
	var size := rng.randf_range(0.72, 1.25)
	var spin := rng.randf() * TAU
	for i in int(group[1]):
		var angle := spin + GOLDEN * i + rng.randf_range(-0.3, 0.3)
		var out := Vector3(cos(angle), 0.0, sin(angle))
		var tall := float(group[2]) * size * rng.randf_range(0.6, 1.1)
		var lean := float(group[3]) * size * rng.randf_range(0.4, 1.25)
		var foot := root + out * rng.randf_range(0.01, 0.06)
		_add_blade(surface, foot, out, tall, lean, float(group[4]), rng.randf(), int(group[5]))


## A blade that rises and then arches over: each bend adds two triangles.
static func _add_blade(
	surface: SurfaceTool,
	foot: Vector3,
	out: Vector3,
	tall: float,
	lean: float,
	width: float,
	tone: float,
	bends: int
) -> void:
	surface.set_uv(Vector2(foot.x, foot.z))
	var side := Vector3(-out.z, 0.0, out.x)
	# Mostly upright normals: the meadow takes the light of the ground it stands on.
	var normal := (Vector3.UP * 1.6 + out * 0.7).normalized()
	var stops: Array[float] = [0.0]
	for i in bends:
		stops.append(pow(float(i + 1) / bends, 0.8))
	var centres: Array[Vector3] = []
	for t in stops:
		var droop := lean * t * t
		centres.append(foot + out * droop + Vector3.UP * tall * (t - 0.22 * t * t * t))
	for i in stops.size() - 1:
		var low := side * width * (1.0 - stops[i] * 0.45)
		var high := side * width * (1.0 - stops[i + 1] * 0.45)
		var tip := i == stops.size() - 2
		var from := _edge(low.length())
		var to := _edge(high.length())
		_vertex(surface, centres[i] - low, normal, stops[i], tone, 0.0, 0.5 - from)
		_vertex(surface, centres[i] + low, normal, stops[i], tone, 0.0, 0.5 + from)
		if tip:
			_vertex(surface, centres[i + 1], normal, stops[i + 1], tone, 0.0)
			continue
		_vertex(surface, centres[i + 1] + high, normal, stops[i + 1], tone, 0.0, 0.5 + to)
		_vertex(surface, centres[i] - low, normal, stops[i], tone, 0.0, 0.5 - from)
		_vertex(surface, centres[i + 1] + high, normal, stops[i + 1], tone, 0.0, 0.5 + to)
		_vertex(surface, centres[i + 1] - high, normal, stops[i + 1], tone, 0.0, 0.5 - to)


## A thin stalk with a feathered head that nods to one side.
static func _add_ear(
	surface: SurfaceTool, rng: RandomNumberGenerator, foot: Vector3, ear: Array
) -> void:
	surface.set_uv(Vector2(foot.x, foot.z))
	var tall := float(ear[1]) * rng.randf_range(0.8, 1.1)
	var bold := float(ear[3])
	var angle := rng.randf() * TAU
	var out := Vector3(cos(angle), 0.0, sin(angle))
	var side := Vector3(-out.z, 0.0, out.x)
	var tone := rng.randf() * 0.6
	var neck := foot + out * 0.07 + Vector3.UP * tall * 0.78
	var normal := (Vector3.UP + out * 0.5).normalized()
	var thin := 0.0035 * bold
	_vertex(surface, foot - side * thin, normal, 0.0, tone, 0.0, 0.5 - _stalk_edge(thin))
	_vertex(surface, foot + side * thin, normal, 0.0, tone, 0.0, 0.5 + _stalk_edge(thin))
	_vertex(surface, neck, normal, 0.8, tone, 0.2)
	var spikes := int(ear[2])
	for i in spikes:
		var t := float(i) / spikes
		var at := neck + out * 0.10 * t + Vector3.UP * tall * 0.22 * t * (1.0 - 0.3 * t)
		var flip := 1.0 if i % 2 == 0 else -1.0
		var wide := 0.020 * bold * (1.0 - 0.5 * t)
		var end := at + side * flip * wide + Vector3.UP * tall * 0.5 / spikes + out * 0.03
		var across := (side * flip * 0.4 + out * 0.6) * 0.007 * bold
		_vertex(surface, at - across, normal, 0.85, tone, 1.0)
		_vertex(surface, at + across, normal, 0.85, tone, 1.0)
		_vertex(surface, end, normal, 1.0, tone, 1.0)


## Straight stems that carry a thick brown head (ear colour) and a thin spike over it.
static func _add_cattails(surface: SurfaceTool, rng: RandomNumberGenerator, spec: Array) -> void:
	var sides := int(spec[2])
	for i in int(spec[0]):
		var out := Vector2.from_angle(GOLDEN * i) * rng.randf_range(0.05, 0.34)
		var foot := Vector3(out.x, 0.0, out.y)
		var tall := float(spec[1]) * rng.randf_range(0.72, 1.12)
		var lean := Vector3(out.x, 0.0, out.y) * rng.randf_range(0.1, 0.55)
		var tone := rng.randf() * 0.6
		var spot := func(t: float) -> Vector3: return foot + lean * t * t + Vector3.UP * tall * t
		var thin := 0.006 if sides > 4 else 0.010
		var wide := 0.021 if sides > 4 else 0.028
		# Radius, share of the height and brown share of each ring, from the ground up.
		var rings := [
			[thin, 0.0, 0.0],
			[thin, 0.76, 0.0],
			[wide * 0.75, 0.772, 1.0],
			[wide, 0.80, 1.0],
			[wide, 0.905, 1.0],
			[wide * 0.7, 0.925, 1.0],
			[thin * 0.6, 0.93, 0.3],
			[thin * 0.2, 1.0, 0.3],
		]
		for r in rings.size() - 1:
			var low: Vector3 = spot.call(rings[r][1])
			var high: Vector3 = spot.call(rings[r + 1][1])
			for k in sides:
				var a := Vector3(cos(TAU * k / sides), 0.0, sin(TAU * k / sides))
				var b := Vector3(cos(TAU * (k + 1) / sides), 0.0, sin(TAU * (k + 1) / sides))
				var brown := minf(rings[r][2], rings[r + 1][2])
				for corner: Array in [
					[low, a, r],
					[low, b, r],
					[high, b, r + 1],
					[low, a, r],
					[high, b, r + 1],
					[high, a, r + 1]
				]:
					var ring: Array = rings[corner[2]]
					var way: Vector3 = corner[1]
					var normal := (way + Vector3.UP * 0.3).normalized()
					var at: Vector3 = corner[0] + way * float(ring[0])
					_vertex(surface, at, normal, 0.45 * float(ring[1]), tone, brown)


## Round pads with a notch that lie on the water, their rim a little raised, and open flowers
## between them (ear colour, heart in the tip colour).
static func _add_lilies(surface: SurfaceTool, rng: RandomNumberGenerator, spec: Array) -> void:
	const RIM := 14
	for i in int(spec[0]):
		var away := 0.27 * sqrt(float(i)) * rng.randf_range(0.85, 1.15)
		var way := Vector2.from_angle(GOLDEN * i + rng.randf_range(-0.2, 0.2)) * away
		# Each pad has its own height, so those that overlap do not fight.
		var middle := Vector3(way.x, 0.004 + 0.004 * (i % 4), way.y)
		var size := float(spec[1]) * rng.randf_range(0.55, 1.2)
		var turn := rng.randf() * TAU
		var tone := rng.randf()
		var rim: Array[Vector3] = []
		for k in RIM + 1:
			var a := turn + 0.16 + (TAU - 0.32) * k / RIM
			var reach := size * (1.0 + 0.04 * sin(a * 5.0 + tone * 9.0))
			rim.append(
				middle + Vector3(cos(a) * reach, 0.007 + 0.006 * sin(a * 3.0), sin(a) * reach)
			)
		for k in RIM:
			var inner := [middle.lerp(rim[k], 0.86), middle.lerp(rim[k + 1], 0.86)]
			# Each sector is lit a little apart: the veins of the leaf.
			var shade := 0.60 if k % 2 == 0 else 0.68
			var tilt := (Vector3.UP * 5.0 + (rim[k] - middle) / size).normalized()
			for corner: Array in [
				[middle, 0.42],
				[inner[0], shade],
				[inner[1], shade],
				[inner[0], shade],
				[rim[k], 0.95],
				[rim[k + 1], 0.95],
				[inner[0], shade],
				[rim[k + 1], 0.95],
				[inner[1], shade],
			]:
				_vertex(surface, corner[0], tilt, corner[1], tone, 0.0)
	for i in int(spec[2]):
		var at := Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(0.25, 0.8)
		var head := Vector3(at.x, 0.035, at.y)
		_add_petals(surface, rng, head, Vector3.UP, [0, 0, 11, 0.10, 0.92])
		_add_petals(surface, rng, head + Vector3.UP * 0.012, Vector3.UP, [0, 0, 8, 0.085, 0.62])


## Ferns: fronds that rise from one root and arch over, each a rib with leaflets that shorten
## towards the tip. The colour goes from the root to the tip like in a blade.
static func _add_ferns(surface: SurfaceTool, rng: RandomNumberGenerator, spec: Array) -> void:
	for plant in int(spec[0]):
		var away := Vector3.ZERO
		if int(spec[0]) > 1:
			away = (
				Vector3(cos(GOLDEN * plant), 0.0, sin(GOLDEN * plant)) * rng.randf_range(0.2, 0.5)
			)
		var spin := rng.randf() * TAU
		for i in int(spec[1]):
			var angle := spin + TAU * i / int(spec[1]) + rng.randf_range(-0.25, 0.25)
			var length := float(spec[2]) * rng.randf_range(0.72, 1.15)
			_add_frond(surface, rng, away, angle, length, int(spec[3]))


static func _add_frond(
	surface: SurfaceTool,
	rng: RandomNumberGenerator,
	foot: Vector3,
	angle: float,
	length: float,
	pairs: int
) -> void:
	var out := Vector3(cos(angle), 0.0, sin(angle))
	var side := Vector3(-out.z, 0.0, out.x)
	var rise := rng.randf_range(0.62, 0.95)
	var tone := rng.randf()
	var spot := func(t: float) -> Vector3:
		var up := rise * (1.15 * t - 0.85 * t * t * t)
		return foot + (out * (0.25 * t + 0.62 * t * t) + Vector3.UP * up) * length
	var half := length * 0.21
	var step := 0.84 / pairs
	for i in pairs:
		var t := 0.14 + step * i
		var at: Vector3 = spot.call(t)
		var next: Vector3 = spot.call(minf(t + step * 1.05, 1.0))
		var along := (next - at).normalized()
		var normal := (side.cross(along) * -1.0).normalized()
		if normal.y < 0.0:
			normal = -normal
		# Short at the foot, longest at a third, then down to a point.
		var reach := half * minf(1.0, 0.45 + t * 2.0) * (1.0 - pow(t, 2.2))
		for flip: float in [-1.0, 1.0]:
			var tip := (
				at + (side * flip + along * 0.55).normalized() * reach - normal * reach * 0.22
			)
			var lit := (normal * 1.5 + Vector3.UP + side * flip * 0.35).normalized()
			var foot_tone := 0.25 + 0.5 * t
			var tip_tone := 0.55 + 0.45 * t
			if pairs < LEAFLET_PAIRS:
				_vertex(surface, at, lit, foot_tone, tone, 0.0)
				_vertex(surface, next, lit, foot_tone, tone, 0.0)
				_vertex(surface, tip, lit, tip_tone, tone, 0.0)
				continue
			# Near ones are lance shaped: a narrow foot, a belly, a point that bends down.
			var belly := at.lerp(tip, 0.42) + normal * reach * 0.07
			var wide := along * maxf(at.distance_to(next) * 0.52, reach * 0.13)
			for edge: float in [-1.0, 1.0]:
				_vertex(surface, at, lit, foot_tone, tone, 0.0)
				_vertex(surface, belly + wide * edge, lit, tip_tone - 0.12, tone, 0.0)
				_vertex(surface, tip, lit, tip_tone, tone, 0.0)
	var low: Vector3 = spot.call(0.0)
	var high: Vector3 = spot.call(0.6)
	_vertex(surface, low - side * 0.007, Vector3.UP, 0.05, tone, 0.0)
	_vertex(surface, low + side * 0.007, Vector3.UP, 0.05, tone, 0.0)
	_vertex(surface, high, Vector3.UP, 0.5, tone, 0.0)


## Soft cushions of moss: lumpy domes, dark at the rim and lit on top, with short sprigs that
## break the outline.
static func _add_moss(surface: SurfaceTool, rng: RandomNumberGenerator, spec: Array) -> void:
	var sides := int(spec[4])
	var rings := int(spec[5])
	for i in int(spec[0]):
		var at := Vector3(cos(GOLDEN * i), 0.0, sin(GOLDEN * i)) * MOSS_STEP * sqrt(float(i))
		var size := float(spec[1]) * rng.randf_range(0.5, 1.2)
		var tall := size * float(spec[2]) * rng.randf_range(0.8, 1.3)
		var tone := rng.randf() * 0.55
		var phase := rng.randf() * TAU
		var spot := func(a: float, ring: float) -> Vector3:
			var lump := 1.0 + 0.14 * sin(a * 3.0 + phase) + 0.09 * sin(a * 5.0 - phase)
			# The lumps grow from the top, where all the sides meet, to the rim.
			var bump := (
				1.0
				+ (
					(0.16 * sin(a * 4.0 + ring * 7.0 + phase) + 0.10 * sin(a * 7.0 - ring * 5.0))
					* ring
				)
			)
			var reach := sin(ring * PI * 0.5) * size * lump
			return (
				at
				+ Vector3(
					cos(a) * reach, cos(ring * PI * 0.5) * tall * bump - 0.012, sin(a) * reach
				)
			)
		for r in rings:
			for k in sides:
				var from := TAU * k / sides
				var to := TAU * (k + 1) / sides
				var low := (r + 1) / float(rings)
				var high := r / float(rings)
				var corners := [[from, low], [to, low], [to, high]]
				if r > 0:
					corners.append_array([[from, low], [to, high], [from, high]])
				for corner: Array in corners:
					var point: Vector3 = spot.call(corner[0], corner[1])
					var away := point - at
					var normal := Vector3(away.x, tall + away.y * 0.5, away.z).normalized()
					# Light and dark tufts on the cushion, the same for the triangles that share a
					# corner.
					var fleck := 0.13 * sin(point.x * 173.0 + phase) * sin(point.z * 191.0 - phase)
					var share := 0.08 + 0.44 * (1.0 - float(corner[1])) + fleck
					_vertex(surface, point, normal, maxf(share, 0.02), tone, 0.0)
		for k in int(spec[3]):
			var ring := sqrt(rng.randf())
			var angle := rng.randf() * TAU
			var foot: Vector3 = spot.call(angle, ring)
			var stray := Vector3(rng.randf_range(-0.5, 0.5), 0.0, rng.randf_range(-0.5, 0.5))
			var out := (foot - at + (Vector3.UP * 0.7 + stray) * size).normalized()
			var side := out.cross(Vector3.UP).normalized() * 0.007
			var share := 0.12 + 0.4 * (1.0 - ring)
			_vertex(surface, foot - side, out, share, tone, 0.0)
			_vertex(surface, foot + side, out, share, tone, 0.0)
			_vertex(
				surface,
				foot + out * rng.randf_range(0.015, 0.036),
				out,
				rng.randf_range(0.55, 0.95),
				tone,
				0.0
			)


## A family of mushrooms: pale stems (root and body colours) under domes (ear colour).
static func _add_mushrooms(surface: SurfaceTool, rng: RandomNumberGenerator, spec: Array) -> void:
	for i in int(spec[0]):
		var foot := Vector3(cos(GOLDEN * i), 0.0, sin(GOLDEN * i)) * (0.05 + 0.045 * i)
		var size := rng.randf_range(0.45, 1.15)
		var tall := float(spec[1]) * size
		var wide := float(spec[2]) * size
		var lean := Vector3(rng.randf_range(-0.25, 0.25), 1.0, rng.randf_range(-0.25, 0.25))
		var neck := foot + lean * tall * 0.8
		var tone := rng.randf() * 0.6
		for k in 7:
			var a := Vector3(cos(TAU * k / 7.0), 0.0, sin(TAU * k / 7.0))
			var b := Vector3(cos(TAU * (k + 1) / 7.0), 0.0, sin(TAU * (k + 1) / 7.0))
			_vertex(surface, foot + a * wide * 0.26, a, 0.3, tone, 0.0)
			_vertex(surface, foot + b * wide * 0.26, b, 0.3, tone, 0.0)
			_vertex(surface, neck, (a + b).normalized(), 0.5, tone, 0.0)
			var top := neck + Vector3.UP * wide * 0.75
			var ring := Vector3.UP * wide * 0.5
			var rim := [neck + a * wide, neck + b * wide]
			var brow := [neck + a * wide * 0.66 + ring, neck + b * wide * 0.66 + ring]
			for corner: Array in [
				[rim[0], a, 1.0],
				[rim[1], b, 1.0],
				[brow[1], b + Vector3.UP, 1.0],
				[rim[0], a, 1.0],
				[brow[1], b + Vector3.UP, 1.0],
				[brow[0], a + Vector3.UP, 1.0],
				[brow[0], a + Vector3.UP, 1.0],
				[brow[1], b + Vector3.UP, 1.0],
				[top, Vector3.UP, 0.8],
				[rim[0], Vector3.DOWN, 0.1],
				[neck, Vector3.DOWN, 0.1],
				[rim[1], Vector3.DOWN, 0.1],
			]:
				var way := (corner[1] as Vector3).normalized()
				_vertex(surface, corner[0], way, 0.7, tone, float(corner[2]))


## A clump of stems, each with a few leaves and one open flower. The heart of the flower takes
## the tip colour of the material and the petals the ear colour.
static func _add_flowers(surface: SurfaceTool, rng: RandomNumberGenerator, spec: Array) -> void:
	for i in int(spec[0]):
		var angle := GOLDEN * i + rng.randf_range(-0.4, 0.4)
		var out := Vector3(cos(angle), 0.0, sin(angle))
		var side := Vector3(-out.z, 0.0, out.x)
		var foot := out * rng.randf_range(0.02, 0.16)
		var tall := float(spec[1]) * rng.randf_range(0.7, 1.12)
		var head := foot + out * tall * 0.18 + Vector3.UP * tall
		var normal := (Vector3.UP + out * 0.4).normalized()
		_vertex(surface, foot - side * 0.005, normal, 0.1, 0.5, 0.0)
		_vertex(surface, foot + side * 0.005, normal, 0.1, 0.5, 0.0)
		_vertex(surface, head, normal, 0.5, 0.5, 0.0)
		for leaf in 4:
			var turn := GOLDEN * leaf + angle
			var away := Vector3(cos(turn), 0.0, sin(turn))
			var at := foot.lerp(head, 0.08 + 0.17 * leaf)
			_add_leaf(surface, at, away, tall * (0.24 - 0.04 * leaf), rng.randf())
		_add_petals(surface, rng, head, (Vector3.UP + out * 0.8).normalized(), spec)


static func _add_leaf(
	surface: SurfaceTool, at: Vector3, away: Vector3, length: float, tone: float
) -> void:
	var side := Vector3(-away.z, 0.0, away.x) * length * 0.13
	var middle := at + away * length * 0.5 + Vector3.UP * length * 0.42
	var tip := at + away * length + Vector3.UP * length * 0.36
	var normal := (Vector3.UP * 1.4 + away * 0.6).normalized()
	for corner: Vector3 in [middle - side, middle + side]:
		_vertex(surface, at, normal, 0.2, tone, 0.0)
		_vertex(surface, corner, normal, 0.4, tone, 0.0)
		_vertex(surface, tip, normal, 0.5, tone, 0.0)


static func _add_petals(
	surface: SurfaceTool, rng: RandomNumberGenerator, head: Vector3, facing: Vector3, spec: Array
) -> void:
	var across := facing.cross(Vector3.RIGHT).normalized()
	var beside := facing.cross(across)
	var count := int(spec[2])
	var length := float(spec[3])
	var open := float(spec[4])
	var half := length * minf(0.62, 2.6 / count)
	for i in count:
		var angle := TAU * i / count
		var out := across * cos(angle) + beside * sin(angle)
		var side := across * -sin(angle) + beside * cos(angle)
		var rise := facing * sqrt(1.0 - open * open)
		var reach := length * rng.randf_range(0.85, 1.12)
		var wide := head + (out * open + rise) * reach * 0.68
		var tip := head + (out * open + rise * 0.9) * reach
		var normal := (facing + out * 0.5).normalized()
		var tone := rng.randf()
		_vertex(surface, head, normal, 1.0, tone, 0.15)
		_vertex(surface, wide - side * half, normal, 1.0, tone, 1.0)
		_vertex(surface, wide + side * half, normal, 1.0, tone, 1.0)
		_vertex(surface, wide - side * half, normal, 1.0, tone, 1.0)
		_vertex(surface, tip, normal, 1.0, tone, 1.0)
		_vertex(surface, wide + side * half, normal, 1.0, tone, 1.0)


## How far from 0.5 the two edges of a blade are written, for its half width (m) there.
static func _edge(half_width: float) -> float:
	return 0.5 if LightInMatter.is_on() else minf(half_width / EDGE_SPAN, 1.0) * 0.5


## The same for the stalk of an ear: LightInMatter leaves it out.
static func _stalk_edge(half_width: float) -> float:
	return 0.0 if LightInMatter.is_on() else _edge(half_width)


static func _vertex(
	surface: SurfaceTool,
	at: Vector3,
	normal: Vector3,
	height: float,
	tone: float,
	ear: float,
	edge := 0.5
) -> void:
	surface.set_color(Color(height, tone, ear, edge))
	surface.set_normal(normal)
	surface.add_vertex(at)
