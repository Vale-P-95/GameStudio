## The flat-topped hills of the horizon, one mesh each: a fan of debris, two walls cut by
## gullies with a ledge between them, and a flat crown. They stand on the HorizonRing.
class_name MesaRange
extends Node3D

const SHADER := preload("res://assets/art/shaders/storybook_mesa.gdshader")
const SIDES := 224
## Profile from the foot to the crown: [share of the radius, share of the height, how deep the
## gullies cut there].
const PROFILE: Array[Array] = [
	[1.75, -0.06, 0.2],
	[1.45, 0.05, 0.5],
	[1.22, 0.16, 0.8],
	[1.07, 0.29, 0.9],
	[1.00, 0.38, 1.0],
	[0.985, 0.47, 1.0],
	[0.975, 0.57, 1.0],
	[0.965, 0.64, 0.9],
	[0.915, 0.67, 0.8],
	[0.900, 0.70, 0.9],
	[0.888, 0.80, 1.0],
	[0.880, 0.90, 1.0],
	[0.872, 0.985, 0.9],
	[0.845, 1.0, 0.7],
	[0.55, 1.015, 0.2],
	[0.0, 1.02, 0.0],
]

var _outline := FastNoiseLite.new()
var _gully := FastNoiseLite.new()


## `mesas`: angle (degrees, 0 = north, clockwise), distance, width, depth and height (m).
## `ground_at` is a Callable(Vector2) -> float, the height of the horizon there. `colours`:
## optional light, mid, dark, top and fan.
func build(
	mesas: Array, ground_at: Callable, colours: Dictionary, patches: Dictionary, seed_value: int
) -> void:
	_outline.seed = seed_value
	_outline.frequency = 0.0022
	_gully.seed = seed_value + 7
	_gully.frequency = 0.011
	_gully.fractal_octaves = 2
	var paint := ShaderMaterial.new()
	paint.shader = SHADER
	for key: String in colours:
		paint.set_shader_parameter("%s_color" % key, Color(colours[key]))
	GroundPatches.apply(paint, patches)
	for mesa: Dictionary in mesas:
		var angle := deg_to_rad(float(mesa["angle"]))
		var center := Vector2(sin(angle), -cos(angle)) * float(mesa["distance"])
		var hill := MeshInstance3D.new()
		hill.mesh = _mesa_mesh(mesa, center, angle)
		hill.mesh.surface_set_material(0, paint)
		hill.position = Vector3(center.x, ground_at.call(center), center.y)
		hill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(hill)


func _mesa_mesh(mesa: Dictionary, center: Vector2, angle: float) -> ArrayMesh:
	var radius := Vector2(float(mesa["width"]), float(mesa["depth"]))
	var tall := float(mesa["height"])
	var points: Array[PackedVector3Array] = []
	var cuts := PackedFloat32Array()
	for side in SIDES:
		var turn := TAU * side / SIDES
		var way := Vector2(cos(turn), sin(turn))
		var spot := center + (way * radius).rotated(angle)
		# Sharp gullies between rounded buttresses.
		cuts.append(pow(1.0 - absf(_gully.get_noise_2dv(spot)) * 1.7, 3.0))
	for step: Array in PROFILE:
		var line := PackedVector3Array()
		for side in SIDES + 1:
			var turn := TAU * (side % SIDES) / SIDES
			var way := Vector2(cos(turn), sin(turn))
			var spot := center + (way * radius).rotated(angle)
			var reach := 1.0 + _outline.get_noise_2dv(spot) * 0.55
			reach -= maxf(cuts[side % SIDES], 0.0) * 0.13 * float(step[2])
			var at := (way * radius * float(step[0]) * reach).rotated(angle)
			var skyline := 1.0 + _outline.get_noise_2dv(spot * 2.3) * 0.10
			line.append(Vector3(at.x, tall * float(step[1]) * skyline, at.y))
		points.append(line)
	return _join(points, cuts)


## Flat strips between the lines of the profile, with the normals of each strip apart where
## the wall breaks, so the ledges stay crisp.
func _join(points: Array[PackedVector3Array], cuts: PackedFloat32Array) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for ring in points.size() - 1:
		for side in SIDES + 1:
			for level: int in [ring, ring + 1]:
				var at := points[level][side]
				var before := points[level][posmod(side - 1, SIDES)]
				var after := points[level][(side + 1) % SIDES]
				var up := points[ring + 1][side] - points[ring][side]
				var normal := (after - before).cross(up).normalized()
				if normal.dot(Vector3(at.x, 1.0, at.z)) < 0.0:
					normal = -normal
				var cut := clampf(cuts[side % SIDES], 0.0, 1.0) * float(PROFILE[level][2])
				surface.set_normal(normal if normal != Vector3.ZERO else Vector3.UP)
				surface.set_color(Color(float(PROFILE[level][1]), cut, 0.5))
				surface.add_vertex(at)
		var first := ring * (SIDES + 1) * 2
		for side in SIDES:
			var a := first + side * 2
			for index: int in [a, a + 1, a + 2, a + 2, a + 1, a + 3]:
				surface.add_index(index)
	return surface.commit()
