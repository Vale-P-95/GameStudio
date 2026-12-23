## Land beyond the edge of the terrain: one coarse mesh that starts under the border and rolls
## away, with the flat-topped hills of MesaRange on it, so the horizon is never an empty line.
## It has no collision and casts no shadow; the player never reaches it.
class_name HorizonRing
extends MeshInstance3D

## Points around the ring and rings outwards.
const SIDES := 384
const RINGS := 44
## The first ring sits inside the terrain, this far below the ground (m).
const TUCK := 24.0
const SINK := 1.5

var _spec: Dictionary = {}
var _rolling := FastNoiseLite.new()
var _ragged := FastNoiseLite.new()
var _low := Color.WHITE
var _steep := Color.WHITE


## `spec`: reach (m from the centre), hills (height of the rolling land, m), base (m), ground
## and cliff colours, and `mesas`: angle (degrees, 0 = north, clockwise), distance, width,
## depth and height in metres (`mesa_colours` paints them). `patches` is the block of
## GroundPatches. `height_at` is a Callable(x, z) -> float valid inside `half`.
func setup(spec: Dictionary, half: float, height_at: Callable, patches: Dictionary = {}) -> void:
	_spec = spec
	_low = Color(spec["ground"])
	_steep = Color(spec["cliff"])
	_rolling.seed = int(spec.get("seed", 1))
	_rolling.frequency = 0.0016
	_ragged.seed = _rolling.seed + 1
	_ragged.frequency = 0.006
	var inner := half - TUCK
	var reach := float(spec["reach"])
	var points: Array[PackedVector3Array] = []
	for ring in RINGS:
		var share := float(ring) / (RINGS - 1)
		var distance := inner + (reach - inner) * pow(share, 1.7)
		var line := PackedVector3Array()
		for side in SIDES + 1:
			var angle := TAU * float(side % SIDES) / SIDES
			var way := Vector2(sin(angle), -cos(angle))
			# Square rings near the terrain, round ones far away.
			var square := way / maxf(absf(way.x), absf(way.y))
			var at := square.lerp(way, smoothstep(0.0, 0.5, share)) * distance
			line.append(Vector3(at.x, _height(at, half, inner, height_at), at.y))
		points.append(line)
	mesh = _mesh_from(points)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mesas := MesaRange.new()
	mesas.name = "Mesas"
	mesas.build(
		spec.get("mesas", []),
		func(at: Vector2) -> float: return _height(at, half, inner, height_at),
		spec.get("mesa_colours", {}),
		patches,
		_rolling.seed
	)
	add_child(mesas)
	if spec.has("woods"):
		_add_woods(spec["woods"], half, inner, height_at)


## Round crowns far beyond the border, in clumps: the soft wooded skyline of the concepts.
## `woods`: count, seed, out (from, to: metres past the border), size (min, max: crown radius)
## and colours. A few dozen triangles each, no texture and no shadow.
func _add_woods(woods: Dictionary, half: float, inner: float, height_at: Callable) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(woods.get("seed", 1))
	var clumps := FastNoiseLite.new()
	clumps.seed = rng.seed
	clumps.frequency = 0.008
	var out: Array = woods.get("out", [4.0, 600.0])
	var size: Array = woods.get("size", [5.0, 9.0])
	var palette: Array = woods["colours"]
	var crown := SphereMesh.new()
	crown.radius = 1.0
	crown.height = 2.0
	crown.radial_segments = 7
	crown.rings = 3
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 1.0
	paint.metallic_specular = 0.0
	crown.material = paint
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = crown
	many.instance_count = int(woods.get("count", 2000))
	var placed := 0
	var attempts := many.instance_count * 4
	while placed < many.instance_count and attempts > 0:
		attempts -= 1
		var side := half + rng.randf_range(float(out[0]), float(out[1]))
		var along := rng.randf_range(-side, side)
		var at := Vector2(along, side if rng.randf() < 0.5 else -side)
		if rng.randf() < 0.5:
			at = Vector2(at.y, at.x)
		if clumps.get_noise_2dv(at) < 0.02:
			continue
		var radius := rng.randf_range(float(size[0]), float(size[1]))
		var tall := radius * rng.randf_range(0.9, 1.7)
		var basis := Basis.from_scale(Vector3(radius, tall, radius))
		var height := _height(at, half, inner, height_at) + tall * 0.6
		many.set_instance_transform(placed, Transform3D(basis, Vector3(at.x, height, at.y)))
		var shade: Color = Color(palette[rng.randi() % palette.size()])
		many.set_instance_color(placed, shade * rng.randf_range(0.9, 1.1))
		placed += 1
	many.visible_instance_count = placed
	var node := MultiMeshInstance3D.new()
	node.name = "Woods"
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## Height of the far land: the border of the terrain, then the rolling hills.
func _height(at: Vector2, half: float, inner: float, height_at: Callable) -> float:
	var out := maxf(absf(at.x), absf(at.y))
	var edge := at * minf(1.0, (half - 2.0) / out)
	var border: float = float(height_at.call(edge.x, edge.y)) - SINK
	var far := float(_spec["base"]) + _rolling.get_noise_2dv(at) * float(_spec["hills"])
	return lerpf(border, far, smoothstep(inner + TUCK, inner + 420.0, out))


func _mesh_from(points: Array[PackedVector3Array]) -> Mesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for ring in RINGS:
		for side in SIDES + 1:
			var at := points[ring][side]
			var inward := points[maxi(ring - 1, 0)][side]
			var outward := points[mini(ring + 1, RINGS - 1)][side]
			var before := points[ring][posmod(side - 1, SIDES)]
			var after := points[ring][(side + 1) % SIDES]
			var normal := (after - before).cross(outward - inward).normalized()
			if normal.y < 0.0:
				normal = -normal
			var cliff := smoothstep(0.96, 0.8, normal.y)
			var patch := 1.0 + _ragged.get_noise_2d(at.x * 0.7, at.z * 0.7) * 0.25
			surface.set_normal(normal)
			surface.set_color(_low.lerp(_steep, cliff) * patch)
			surface.add_vertex(at)
	var row := SIDES + 1
	for ring in RINGS - 1:
		for side in SIDES:
			var a := ring * row + side
			for index: int in [a, a + row, a + 1, a + 1, a + row, a + row + 1]:
				surface.add_index(index)
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.roughness = 1.0
	paint.metallic_specular = 0.0
	surface.set_material(paint)
	return surface.commit()
