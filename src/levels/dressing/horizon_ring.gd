## Land beyond the edge of the terrain: one coarse mesh that starts under the border, rolls
## away and carries distant flat-topped hills, so the horizon is never an empty line. It has no
## collision and casts no shadow; the player never reaches it.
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
## depth and height in metres. `height_at` is a Callable(x, z) -> float valid inside `half`.
func setup(spec: Dictionary, half: float, height_at: Callable) -> void:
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


## Height of the far land: the border of the terrain, then the rolling hills and the mesas.
func _height(at: Vector2, half: float, inner: float, height_at: Callable) -> float:
	var out := maxf(absf(at.x), absf(at.y))
	var edge := at * minf(1.0, (half - 2.0) / out)
	var border: float = float(height_at.call(edge.x, edge.y)) - SINK
	var far := float(_spec["base"]) + _rolling.get_noise_2dv(at) * float(_spec["hills"])
	for mesa: Dictionary in _spec["mesas"]:
		far += _mesa_height(mesa, at)
	return lerpf(border, far, smoothstep(inner + TUCK, inner + 420.0, out))


func _mesa_height(mesa: Dictionary, at: Vector2) -> float:
	var angle := deg_to_rad(float(mesa["angle"]))
	var center := Vector2(sin(angle), -cos(angle)) * float(mesa["distance"])
	var local := (at - center).rotated(-angle)
	var away := Vector2(local.x / float(mesa["width"]), local.y / float(mesa["depth"])).length()
	away += _ragged.get_noise_2dv(at) * 0.3
	var skirt := 0.35 * (1.0 - smoothstep(0.9, 1.7, away))
	return float(mesa["height"]) * (skirt + 0.65 * (1.0 - smoothstep(0.82, 0.95, away)))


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
