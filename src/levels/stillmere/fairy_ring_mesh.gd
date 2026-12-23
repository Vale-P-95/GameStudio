## The ring the fairies dance on: living rushes bent low and laid one over the other along the
## circle, some still carrying their ear. Painted by storybook_grass.gdshader, so the vertex
## colour follows GrassMeshes: R height along the stem, G random per stem, B ear.
class_name FairyRingMesh

const RUSHES := 150
const SEGMENTS := 9
const SIDES := 4
const STEM := 0.0075
const EAR := 0.017
const EAR_EVERY := 5
## The ear sits between these shares of the stem.
const EAR_FROM := 0.76
const EAR_TO := 0.93
const SEED := 3535


## `level` is a Callable(point) -> height of the ground at that point of the ring.
static func build(radius: float, level: Callable) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = SEED
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in RUSHES:
		var turn := (i + rng.randf_range(-0.4, 0.4)) * TAU / RUSHES
		var out := radius + rng.randf_range(-0.13, 0.13)
		var line := stem(turn, out, rng.randf_range(0.75, 1.25), rng.randf_range(0.1, 0.34), rng)
		for k in line.size():
			line[k].y += level.call(line[k])
		_add_stem(surface, line, rng.randf(), i % EAR_EVERY == 0)
	return surface.commit()


## The bent line of one rush: up from its root, then over and along the circle.
static func stem(
	turn: float, out: float, length: float, crest: float, rng: RandomNumberGenerator
) -> PackedVector3Array:
	var line := PackedVector3Array()
	var weave := rng.randf_range(-0.12, 0.12)
	var phase := rng.randf() * PI
	for k in SEGMENTS + 1:
		var along := float(k) / SEGMENTS
		var angle := turn + length * along * along * (1.6 - 0.6 * along) / out
		var away := out + weave * sin(along * PI * 1.5 + phase) * along
		var height := crest * sin(minf(along * 2.4, 1.0) * PI * 0.5)
		height *= 1.0 - 0.6 * smoothstep(0.45, 1.0, along)
		line.append(Vector3(sin(angle) * away, height - 0.04 * (1.0 - along), cos(angle) * away))
	return line


static func _add_stem(
	surface: SurfaceTool, line: PackedVector3Array, tone: float, with_ear: bool
) -> void:
	_add_tube(surface, line, tone, func(along: float) -> float: return STEM * (1.1 - 0.8 * along))
	if with_ear:
		var ear := PackedVector3Array()
		for k in 6:
			ear.append(_point(line, lerpf(EAR_FROM, EAR_TO, k / 5.0)))
		var bulge := func(along: float) -> float: return EAR * sqrt(maxf(sin(along * PI), 0.0))
		_add_tube(surface, ear, tone, bulge, 1.0)


static func _point(line: PackedVector3Array, along: float) -> Vector3:
	var at := along * (line.size() - 1)
	var k := mini(int(at), line.size() - 2)
	return line[k].lerp(line[k + 1], at - k)


static func _add_tube(
	surface: SurfaceTool, line: PackedVector3Array, tone: float, girth: Callable, ear := 0.0
) -> void:
	var rings: Array[PackedVector3Array] = []
	var normals: Array[PackedVector3Array] = []
	for k in line.size():
		var ahead := line[mini(k + 1, line.size() - 1)] - line[maxi(k - 1, 0)]
		var side := ahead.cross(Vector3.UP)
		side = side.normalized() if side.length() > 0.0001 else Vector3.RIGHT
		var up := side.cross(ahead).normalized()
		var points := PackedVector3Array()
		var faces := PackedVector3Array()
		for s in SIDES + 1:
			var face := side * cos(s * TAU / SIDES) + up * sin(s * TAU / SIDES)
			faces.append(face)
			points.append(line[k] + face * girth.call(float(k) / (line.size() - 1)))
		rings.append(points)
		normals.append(faces)
	for k in line.size() - 1:
		for s in SIDES:
			for pick: Vector2i in [
				Vector2i(k, s),
				Vector2i(k + 1, s),
				Vector2i(k + 1, s + 1),
				Vector2i(k, s),
				Vector2i(k + 1, s + 1),
				Vector2i(k, s + 1)
			]:
				var along := float(pick.x) / (line.size() - 1)
				surface.set_color(Color(0.25 + 0.55 * along, tone, ear))
				surface.set_normal(normals[pick.x][pick.y])
				surface.add_vertex(rings[pick.x][pick.y])
