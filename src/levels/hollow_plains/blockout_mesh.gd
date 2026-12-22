## Small mesh builder for the blockout volumes of a land: boxes, gable roofs, tapered
## cylinders, all painted with vertex colours and joined in one ArrayMesh, so a whole house
## costs one draw call. The shapes stand in, at true scale, until the modelled building
## arrives (`model` in the object catalogue).
class_name BlockoutMesh
extends RefCounted

const ROUND_SIDES := 10

var _surface := SurfaceTool.new()


func _init() -> void:
	_surface.begin(Mesh.PRIMITIVE_TRIANGLES)


## A box of `size` centred on `center`, turned by `degrees` (Euler, Y-X-Z order).
func box(center: Vector3, size: Vector3, color: Color, degrees := Vector3.ZERO) -> BlockoutMesh:
	var h := size * 0.5
	var points: Array[Vector3] = []
	for y: float in [-h.y, h.y]:
		points.append_array([Vector3(-h.x, y, -h.z), Vector3(h.x, y, -h.z), Vector3(h.x, y, h.z)])
		points.append(Vector3(-h.x, y, h.z))
	_add_solid(points, 4, _placed(center, degrees), color)
	return self


## A gable roof: a prism with the ridge along X, `size.y` tall, its base centred on `base`.
func gable(base: Vector3, size: Vector3, color: Color, degrees := Vector3.ZERO) -> BlockoutMesh:
	var x := size.x * 0.5
	var z := size.z * 0.5
	var profile := [Vector3(0.0, 0.0, -z), Vector3(0.0, 0.0, z), Vector3(0.0, size.y, 0.0)]
	var points: Array[Vector3] = []
	for side: float in [-x, x]:
		for point: Vector3 in profile:
			points.append(point + Vector3(side, 0.0, 0.0))
	_add_solid(points, 3, _placed(base, degrees), color)
	return self


## A cylinder standing on `base`; a zero `top` radius makes a cone.
func cylinder(
	base: Vector3, bottom: float, top: float, height: float, color: Color, degrees := Vector3.ZERO
) -> BlockoutMesh:
	var points: Array[Vector3] = []
	for level in 2:
		var radius := bottom if level == 0 else maxf(top, 0.001)
		for i in ROUND_SIDES:
			var angle := TAU * i / ROUND_SIDES
			points.append(Vector3(cos(angle) * radius, height * level, sin(angle) * radius))
	_add_solid(points, ROUND_SIDES, _placed(base, degrees), color)
	return self


## The finished mesh with flat normals and a material that reads the vertex colours.
func commit() -> ArrayMesh:
	_surface.generate_normals()
	var mesh := _surface.commit()
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.roughness = 0.95
	mesh.surface_set_material(0, material)
	return mesh


func _placed(origin: Vector3, degrees: Vector3) -> Transform3D:
	return Transform3D(Basis.from_euler(degrees * (PI / 180.0)), origin)


## Joins two matching rings of `sides` points into a closed convex solid.
func _add_solid(points: Array[Vector3], sides: int, at: Transform3D, color: Color) -> void:
	var middle := Vector3.ZERO
	var world: Array[Vector3] = []
	for point in points:
		world.append(at * point)
		middle += world[-1] / points.size()
	for i in sides:
		var j := (i + 1) % sides
		_tri(world[i], world[j], world[j + sides], middle, color)
		_tri(world[i], world[j + sides], world[i + sides], middle, color)
	for i in range(1, sides - 1):
		for first: int in [0, sides]:
			_tri(world[first], world[first + i], world[first + i + 1], middle, color)


## One triangle, wound so that its front faces away from `middle` (Godot fronts are clockwise).
func _tri(a: Vector3, b: Vector3, c: Vector3, middle: Vector3, color: Color) -> void:
	var outward := (c - a).cross(b - a).dot(a - middle) >= 0.0
	for point: Vector3 in [a, b, c] if outward else [a, c, b]:
		_surface.set_smooth_group(-1)
		_surface.set_color(color)
		_surface.add_vertex(point)
