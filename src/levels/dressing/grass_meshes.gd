## Patches of grass built in code: each mesh is about one square metre of mixed tufts, so a few
## thousand instances make a thick meadow. Vertex colour feeds storybook_grass.gdshader:
## R = height along the blade, G = random per blade, B = ear of the seed heads.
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
	"far": [[11, 5, 0.48, 0.26, 0.036, 1]],
	"barley": [[5, 9, 0.66, 0.30, 0.008, 4], [3, 8, 0.34, 0.22, 0.008, 3]],
	"mid_barley": [[8, 6, 0.62, 0.30, 0.018, 2]],
	"plume": [[2, 9, 0.95, 0.42, 0.010, 3]],
	"wheat": [[4, 8, 0.62, 0.16, 0.010, 2]],
	"reed": [[3, 8, 1.25, 0.34, 0.017, 3]],
	"lavender": [[5, 12, 0.34, 0.20, 0.009, 2]],
	"fern": [[3, 11, 0.42, 0.46, 0.030, 3], [3, 8, 0.22, 0.26, 0.022, 2]],
}
## Seed heads per patch by kind: [count, height (m), spikes, width against the finest].
const EARS := {
	"meadow": [2, 0.70, 7, 1.0],
	"tall": [6, 0.92, 7, 1.0],
	"mid_meadow": [1, 0.70, 3, 2.0],
	"mid_tall": [4, 0.92, 3, 2.0],
	"far": [2, 0.85, 2, 3.0],
	"barley": [9, 1.22, 11, 1.7],
	"mid_barley": [6, 1.22, 5, 2.6],
	"plume": [6, 1.65, 9, 1.9],
	"wheat": [11, 0.95, 7, 1.7],
	"reed": [5, 1.75, 8, 2.2],
	"lavender": [46, 0.62, 8, 1.35],
}
## Kinds that grow as one tight bush: radius (m) that holds the tufts and the ears.
const BUSHES := {"lavender": 0.30, "fern": 0.16}
## Flowers by kind: [stems, height (m), petals, petal length (m), how far they open (0-1)].
const FLOWERS := {
	"daisy": [7, 0.36, 9, 0.034, 0.95],
	"poppy": [5, 0.52, 5, 0.052, 0.62],
	"cornflower": [6, 0.55, 9, 0.034, 0.55],
	"thistle": [4, 0.80, 13, 0.042, 0.28],
}
const GOLDEN := 2.39996


## Mesh of a kind. The same kind always gives the same mesh.
static func patch(kind: String) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(kind)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	if FLOWERS.has(kind):
		_add_flowers(surface, rng, FLOWERS[kind])
		return surface.commit()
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
		_vertex(surface, centres[i] - low, normal, stops[i], tone, 0.0)
		_vertex(surface, centres[i] + low, normal, stops[i], tone, 0.0)
		if tip:
			_vertex(surface, centres[i + 1], normal, stops[i + 1], tone, 0.0)
			continue
		_vertex(surface, centres[i + 1] + high, normal, stops[i + 1], tone, 0.0)
		_vertex(surface, centres[i] - low, normal, stops[i], tone, 0.0)
		_vertex(surface, centres[i + 1] + high, normal, stops[i + 1], tone, 0.0)
		_vertex(surface, centres[i + 1] - high, normal, stops[i + 1], tone, 0.0)


## A thin stalk with a feathered head that nods to one side.
static func _add_ear(
	surface: SurfaceTool, rng: RandomNumberGenerator, foot: Vector3, ear: Array
) -> void:
	var tall := float(ear[1]) * rng.randf_range(0.8, 1.1)
	var bold := float(ear[3])
	var angle := rng.randf() * TAU
	var out := Vector3(cos(angle), 0.0, sin(angle))
	var side := Vector3(-out.z, 0.0, out.x)
	var tone := rng.randf() * 0.6
	var neck := foot + out * 0.07 + Vector3.UP * tall * 0.78
	var normal := (Vector3.UP + out * 0.5).normalized()
	var thin := 0.0035 * bold
	_vertex(surface, foot - side * thin, normal, 0.0, tone, 0.0)
	_vertex(surface, foot + side * thin, normal, 0.0, tone, 0.0)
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


static func _vertex(
	surface: SurfaceTool, at: Vector3, normal: Vector3, height: float, tone: float, ear: float
) -> void:
	surface.set_color(Color(height, tone, ear))
	surface.set_normal(normal)
	surface.add_vertex(at)
