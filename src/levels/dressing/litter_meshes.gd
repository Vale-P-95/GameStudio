## Small things that lie on the ground, built in code: pebbles, twigs, loose straw and fallen
## leaves. Each mesh is a patch about one metre wide. Vertex colour feeds
## storybook_litter.gdshader: R = kind, G = random tone, B = height.
class_name LitterMeshes
extends RefCounted

const KINDS: PackedStringArray = [
	"pebbles", "stones", "twigs", "straw", "leaves", "needles", "cones", "duff", "fronds"
]
const STONE := 0.0
const WOOD := 1.0 / 3.0
const STRAW := 2.0 / 3.0
const LEAF := 1.0


## Mesh of a kind. The same kind always gives the same mesh.
static func patch(kind: String) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(kind)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	match kind:
		"pebbles":
			for i in 15:
				_add_stone(surface, rng, _spot(rng, 0.6), 0.010 + 0.030 * pow(rng.randf(), 2.5))
		"stones":
			for i in 4:
				_add_stone(surface, rng, _spot(rng, 0.45), rng.randf_range(0.03, 0.085), 2)
		"twigs":
			for i in 3:
				_add_branch(surface, rng, _spot(rng, 0.3), rng.randf_range(0.35, 0.75))
		"straw":
			_add_straw(surface, rng)
		"leaves":
			for i in 16:
				_add_leaf(surface, rng, _spot(rng, 0.6))
		"needles":
			_add_needles(surface, rng)
		"duff":
			_add_duff(surface, rng)
		"fronds":
			for i in 3:
				_add_frond(surface, rng, _spot(rng, 0.45), rng.randf_range(0.34, 0.62))
		"cones":
			for i in 3:
				_add_cone(surface, rng, _spot(rng, 0.5))
	return surface.commit()


static func _spot(rng: RandomNumberGenerator, reach: float) -> Vector3:
	var way := Vector2.from_angle(rng.randf() * TAU) * reach * sqrt(rng.randf())
	return Vector3(way.x, 0.0, way.y)


## A rounded stone of eight faces, each cut in four `cuts` times, half sunk in the ground.
static func _add_stone(
	surface: SurfaceTool, rng: RandomNumberGenerator, at: Vector3, size: float, cuts := 1
) -> void:
	var shape := Vector3(1.0, rng.randf_range(0.45, 0.75), rng.randf_range(0.6, 0.9)) * size
	var turn := Basis(Vector3.UP, rng.randf() * TAU)
	var tone := rng.randf()
	var bumps := {}
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			var faces := [[Vector3(x, 0, 0), Vector3.UP, Vector3(0, 0, z)]]
			for cut in cuts:
				faces = _cut_in_four(faces)
			for face: Array in faces:
				var tip := []
				for way: Vector3 in face:
					var key := Vector3i((way * 50.0).round())
					if not bumps.has(key):
						bumps[key] = rng.randf_range(0.82, 1.18)
					tip.append(turn * (way * shape * bumps[key]))
				var normal: Vector3 = (tip[1] - tip[0]).cross(tip[2] - tip[0]).normalized()
				if normal.dot(tip[0] + tip[1] + tip[2]) < 0.0:
					normal = -normal
				for corner: Vector3 in tip:
					# Half way between a facet and a ball.
					var round_way := (normal + corner.normalized()).normalized()
					var high := clampf(corner.y / size + 0.35, 0.0, 1.0)
					_vertex(surface, at + corner, round_way, STONE, tone, high)


## The triangles of a ball, each cut in four.
static func _cut_in_four(faces: Array) -> Array:
	var finer := []
	for face: Array in faces:
		var mids := []
		for i in 3:
			mids.append((face[i] + face[(i + 1) % 3]).normalized())
		finer.append([face[0], mids[0], mids[2]])
		finer.append([mids[0], face[1], mids[1]])
		finer.append([mids[2], mids[1], face[2]])
		finer.append([mids[0], mids[1], mids[2]])
	return finer


## A crooked branch with two or three forks, lying on the ground.
static func _add_branch(
	surface: SurfaceTool, rng: RandomNumberGenerator, at: Vector3, length: float
) -> void:
	var angle := rng.randf() * TAU
	var spot := at + Vector3.UP * 0.012
	var tone := rng.randf()
	var thick := length * 0.018
	for i in 5:
		var way := Vector3(cos(angle), rng.randf_range(-0.05, 0.14), sin(angle))
		var next := spot + way * length * 0.2
		next.y = maxf(next.y, 0.008)
		_add_stick(surface, spot, next, thick, thick * 0.8, tone)
		if i in [1, 2, 3]:
			var fork := angle + rng.randf_range(0.5, 0.9) * (1.0 if i % 2 == 0 else -1.0)
			var reach := length * rng.randf_range(0.14, 0.3)
			var end := next + Vector3(cos(fork), rng.randf_range(0.1, 0.4), sin(fork)) * reach
			_add_stick(surface, next, end, thick * 0.65, thick * 0.2, tone)
		thick *= 0.8
		spot = next
		angle += rng.randf_range(-0.4, 0.4)


## A stick of three sides.
static func _add_stick(
	surface: SurfaceTool, from: Vector3, to: Vector3, wide: float, thin: float, tone: float
) -> void:
	var way := (to - from).normalized()
	var side := way.cross(Vector3.UP).normalized()
	var up := side.cross(way)
	for i in 3:
		var a := side * cos(TAU * i / 3.0) + up * sin(TAU * i / 3.0)
		var b := side * cos(TAU * (i + 1) / 3.0) + up * sin(TAU * (i + 1) / 3.0)
		_vertex(surface, from + a * wide, a, WOOD, tone, 0.5 + 0.5 * a.y)
		_vertex(surface, from + b * wide, b, WOOD, tone, 0.5 + 0.5 * b.y)
		_vertex(surface, to + a * thin, a, WOOD, tone, 0.5 + 0.5 * a.y)
		_vertex(surface, from + b * wide, b, WOOD, tone, 0.5 + 0.5 * b.y)
		_vertex(surface, to + b * thin, b, WOOD, tone, 0.5 + 0.5 * b.y)
		_vertex(surface, to + a * thin, a, WOOD, tone, 0.5 + 0.5 * a.y)


## A sheaf blown flat: long stalks that lie more or less the same way.
static func _add_straw(surface: SurfaceTool, rng: RandomNumberGenerator) -> void:
	for i in 34:
		var angle := rng.randfn(0.0, 0.42)
		var way := Vector3(cos(angle), 0.0, sin(angle))
		var length := rng.randf_range(0.18, 0.48)
		var middle := _spot(rng, 0.38) + Vector3.UP * rng.randf_range(0.006, 0.05)
		var side := Vector3(-way.z, 0.0, way.x) * rng.randf_range(0.0025, 0.005)
		var from := middle - way * length * 0.5
		var to := middle + way * length * 0.5 + Vector3.UP * rng.randf_range(-0.01, 0.05)
		var tone := rng.randf()
		var high := clampf(middle.y * 20.0, 0.0, 1.0)
		for corner: Vector3 in [from - side, from + side, to]:
			_vertex(surface, corner, Vector3.UP, STRAW, tone, high)


## What a conifer drops: single needles in every direction and a few small dead sprays, a rib
## with needles on both sides. They take the straw colour.
static func _add_needles(surface: SurfaceTool, rng: RandomNumberGenerator) -> void:
	for i in 56:
		var angle := rng.randf() * TAU
		var way := Vector3(cos(angle), 0.0, sin(angle)) * rng.randf_range(0.03, 0.075)
		var side := Vector3(-way.z, 0.0, way.x) * 0.07
		var foot := _spot(rng, 0.65) + Vector3.UP * rng.randf_range(0.006, 0.02)
		var tone := rng.randf()
		for corner: Vector3 in [foot - side, foot + side, foot + way]:
			_vertex(surface, corner, Vector3.UP, STRAW, tone, 0.6)
	for i in 4:
		var turn := (
			Basis(Vector3.UP, rng.randf() * TAU) * Basis(Vector3.RIGHT, rng.randfn(0.0, 0.12))
		)
		var foot := _spot(rng, 0.6) + Vector3.UP * rng.randf_range(0.008, 0.03)
		var length := rng.randf_range(0.07, 0.14)
		var tone := rng.randf()
		for k in 7:
			var at := foot + turn * Vector3(length * k / 7.0, 0.0, 0.0)
			var reach := length * 0.26 * (1.0 - 0.10 * k)
			for flip: float in [-1.0, 1.0]:
				var tip := at + turn * Vector3(reach * 0.9, 0.004, reach * flip)
				var next := at + turn * Vector3(length * 0.06, 0.0, 0.0)
				for corner: Vector3 in [at, next, tip]:
					_vertex(surface, corner, Vector3.UP, STRAW, tone, 0.8)


## A drift of fallen needles: they lie on each other as on a low mound, thick in the middle and
## scattered at the rim, the lower ones darker because they are wet.
static func _add_duff(surface: SurfaceTool, rng: RandomNumberGenerator) -> void:
	var phase := rng.randf() * TAU
	for i in 230:
		var a := rng.randf() * TAU
		var ring := pow(rng.randf(), 0.62)
		var reach := 0.70 * ring * (1.0 + 0.22 * sin(a * 2.0 + phase) + 0.14 * sin(a * 5.0 - phase))
		var high := rng.randf() * (1.0 - ring * ring)
		var middle := Vector3(cos(a) * reach, 0.008 + 0.055 * high, sin(a) * reach)
		var turn := rng.randf() * TAU
		var way := Vector3(cos(turn), rng.randf_range(-0.10, 0.22), sin(turn))
		way *= rng.randf_range(0.035, 0.07)
		var side := Vector3(-way.z, 0.0, way.x).normalized() * rng.randf_range(0.0022, 0.0040)
		var tone := rng.randf() * 0.7 + 0.3 * high
		for corner: Vector3 in [middle - way - side, middle - way + side, middle + way]:
			_vertex(surface, corner, Vector3.UP, STRAW, tone, high)


## A dead spray of a cedar on the ground: a bent rib with leaflets on both sides, that lift a
## little at the tips.
static func _add_frond(
	surface: SurfaceTool, rng: RandomNumberGenerator, foot: Vector3, length: float
) -> void:
	const STEPS := 11
	var heading := rng.randf() * TAU
	var bend := rng.randf_range(-0.9, 0.9)
	var tone := rng.randf_range(0.1, 0.9)
	var at := foot + Vector3.UP * 0.012
	for k in STEPS:
		var share := float(k) / STEPS
		var way := Vector3(cos(heading + bend * share), 0.0, sin(heading + bend * share))
		var next := at + way * length / STEPS
		next.y = foot.y + 0.012 + 0.05 * sin(share * PI)
		var across := Vector3(-way.z, 0.0, way.x)
		for corner: Vector3 in [at - across * 0.004, at + across * 0.004, next]:
			_vertex(surface, corner, Vector3.UP, WOOD, tone, 0.6)
		var reach := length * 0.30 * sin(PI * (0.18 + 0.78 * share))
		for flip: float in [-1.0, 1.0]:
			var out := (across * flip + way * 0.95).normalized()
			var tip := at + out * reach + Vector3.UP * rng.randf_range(0.0, 0.03)
			var wide := way * length * 0.034
			var middle := at + out * reach * 0.5 + Vector3.UP * 0.010
			for corner: Vector3 in [at, middle + wide, middle - wide]:
				_vertex(surface, corner, Vector3.UP, LEAF, tone, 0.35)
			for corner: Vector3 in [middle - wide, middle + wide, tip]:
				_vertex(surface, corner, Vector3.UP, LEAF, tone * 0.8, 0.8)
		at = next


## A cone of a cedar: a barrel of scales lying on its side, in the wood colour.
static func _add_cone(surface: SurfaceTool, rng: RandomNumberGenerator, at: Vector3) -> void:
	var size := rng.randf_range(0.028, 0.045)
	var turn := Basis(Vector3.UP, rng.randf() * TAU)
	var tone := rng.randf()
	var middle := at + Vector3.UP * size * 0.7
	for row in 5:
		var along := (row - 2) * 0.62
		var wide := size * (1.0 - 0.16 * along * along)
		for k in 7:
			var a := TAU * (k + 0.5 * (row % 2)) / 7.0
			var out := Vector3(0.0, sin(a), cos(a))
			var side := Vector3(0.0, cos(a), -sin(a))
			var low := Vector3(along - 0.35, 0.0, 0.0) * size
			var tip := Vector3(along + 0.45, 0.0, 0.0) * size + out * wide * 1.15
			var high := 0.35 + 0.65 * clampf(out.y * 0.5 + 0.5, 0.0, 1.0)
			_vertex(
				surface,
				middle + turn * (low + (out - side * 0.5) * wide * 0.8),
				turn * out,
				WOOD,
				tone,
				high * 0.6
			)
			_vertex(
				surface,
				middle + turn * (low + (out + side * 0.5) * wide * 0.8),
				turn * out,
				WOOD,
				tone,
				high * 0.6
			)
			_vertex(surface, middle + turn * tip, turn * out, WOOD, tone, high)


static func _add_leaf(surface: SurfaceTool, rng: RandomNumberGenerator, at: Vector3) -> void:
	var length := rng.randf_range(0.03, 0.06)
	var turn := Basis(Vector3.UP, rng.randf() * TAU) * Basis(Vector3.RIGHT, rng.randfn(0.0, 0.3))
	var tone := rng.randf()
	var foot := at + Vector3.UP * 0.012
	var stem := foot + turn * Vector3(-length, 0.0, 0.0)
	var tip := foot + turn * Vector3(length, 0.006, 0.0)
	for z: float in [-1.0, 1.0]:
		var edge := foot + turn * Vector3(0.0, length * 0.25, z * length * 0.5)
		var normal := (turn * Vector3(0.0, 1.0, -z * 0.5)).normalized()
		_vertex(surface, stem, normal, LEAF, tone, 0.6)
		_vertex(surface, edge, normal, LEAF, tone, 1.0)
		_vertex(surface, tip, normal, LEAF, tone, 0.8)


static func _vertex(
	surface: SurfaceTool, at: Vector3, normal: Vector3, kind: float, tone: float, high: float
) -> void:
	surface.set_color(Color(kind, tone, high))
	surface.set_normal(normal)
	surface.add_vertex(at)
