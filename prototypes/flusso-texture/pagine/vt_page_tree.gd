# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Which pages a mesh needs, computed on the CPU with no readback.
## Built once per mesh: a quadtree over UV space whose nodes are the pages themselves. Every node keeps
## the bounding sphere, the normal cone and the texel density of the triangles inside its UV square.
## At run time the tree is walked from the coarsest page; hidden branches stop the walk.
## Read-only after build(), so collect() may run on a worker thread.
## Example:
##   var tree := VtPageTree.new(); tree.build(mesh, 0, 8, 16384)
##   tree.collect(view, mesh_to_world, 1, keys)

const VtLayout := preload("res://vt_layout.gd")

const EDGE := 1e-4
const STRIDE := 12
const CENTER := 0
const RADIUS := 3  # Negative: no triangle uses this page.
const AXIS := 4
const CONE_COS := 7
const CONE_SIN := 8
const TEXELS_MIN := 9  # Texels of level 0 per metre along the least dense direction.
const TEXELS_MAX := 10
const THICKNESS := 11  # Half extent along the axis: zero for a flat piece.


## Snapshot of a camera; safe to hand to a worker thread.
class View:
	var position: Vector3
	var forward: Vector3
	var planes: Array[Plane] = []
	var near := 0.05
	var pixels_per_metre := 1.0  ## At one metre: screen_height / (2 * tan(fov_y / 2)).
	var anisotropy := 6.0  ## VT_ANISOTROPY of the shader.
	var lod_bias := 0.0

	static func from(world: Transform3D, fov_y: float, screen: Vector2, far := 1000.0) -> View:
		var view := View.new()
		view.position = world.origin
		view.forward = -world.basis.z
		var half_y := tan(fov_y * 0.5)
		var half_x := half_y * screen.x / screen.y
		view.pixels_per_metre = screen.y / (2.0 * half_y)
		for side: Vector3 in [
			Vector3(1, 0, half_x), Vector3(-1, 0, half_x), Vector3(0, 1, half_y), Vector3(0, -1, half_y)
		]:
			var normal := (world.basis * side).normalized()
			view.planes.append(Plane(normal, normal.dot(world.origin)))
		view.planes.append(Plane(-view.forward, -view.forward.dot(world.origin)))
		view.planes.append(Plane(view.forward, view.forward.dot(world.origin) + far))
		return view


var levels: int
var nodes := PackedFloat32Array()


## `size` is the side of the virtual texture. Triangles are clipped on the grid of level-0 pages.
func build(mesh: Mesh, surface: int, level_count: int, size: int) -> void:
	levels = level_count
	var total := VtLayout.level_offset(levels, levels)
	nodes.resize(total * STRIDE)
	for index in total:
		nodes[index * STRIDE + RADIUS] = -1.0
	var points: Dictionary[int, PackedVector3Array] = {}
	var normals: Dictionary[int, PackedVector3Array] = {}
	var density: Dictionary[int, Vector2] = {}
	_clip_mesh(mesh.surface_get_arrays(surface), size, points, normals, density)
	for cell: int in points:
		_store(cell, points[cell], normals[cell], density[cell])
	for level in range(1, levels):
		_merge_level(level)


## Appends the key of every page the view needs, coarse to fine, ancestors included.
func collect(view: View, to_world: Transform3D, vt: int, keys: PackedInt64Array) -> void:
	var to_local := to_world.affine_inverse()
	var eye := to_local * view.position
	# Spheres, planes and cones are tested in mesh space; depth, distance and density are world ones.
	# The scale may differ on the three axes: a length grows at most `stretch` and at least `squash` times.
	var basis := to_world.basis
	var stretch := _longest_stretch(basis)
	var squash := 1.0 / _longest_stretch(to_local.basis)
	var forward := basis.transposed() * view.forward  # Dot with a mesh vector = depth in metres.
	var forward_length := forward.length()
	# cos(world) = cos(mesh) / (|M^-T n| |M v|) <= cos(mesh) * stretch / squash.
	var turn := stretch / squash
	var planes: Array[Plane] = []
	for plane in view.planes:
		planes.append(to_local * plane)
	var near := view.near
	var bias := view.lod_bias
	# Seen from here a pixel at one metre covers this many metres.
	var pixel := 1.0 / (view.pixels_per_metre * stretch)  # And densities shrink by the stretch.
	var level := levels - 1
	var offset := VtLayout.level_offset(levels, level)
	var front := PackedInt32Array([0])  # x | y << 16
	while level >= 0:
		var next := PackedInt32Array()
		var stride := levels - 1 - level
		var tag := VtLayout.key(vt, level, 0, 0)
		for packed in front:
			var x := packed & 0xFFFF
			var y := packed >> 16
			var at := (offset + (y << stride) + x) * STRIDE
			var radius := nodes[at + RADIUS]
			if radius < 0.0:
				continue
			var center := Vector3(nodes[at], nodes[at + 1], nodes[at + 2])
			var outside := false
			for plane in planes:
				if plane.distance_to(center) > radius:
					outside = true
					break
			if outside:
				continue
			# Largest possible cosine between a normal of this node and the direction to the eye:
			# the better of two bounds, one from angles, one from the slab that holds the triangles.
			var to_eye := eye - center
			var distance := to_eye.length()
			var facing := 1.0
			var cos_cone := nodes[at + CONE_COS]
			if cos_cone > 0.0:
				var sin_cone := nodes[at + CONE_SIN]
				var axis := Vector3(nodes[at + AXIS], nodes[at + AXIS + 1], nodes[at + AXIS + 2])
				var above := axis.dot(to_eye)
				var highest := above + nodes[at + THICKNESS] + sin_cone * (distance + radius)
				if highest <= 0.0:
					continue
				if distance > radius:
					facing = minf(1.0, highest / (distance - radius))
					var sin_view := radius / distance
					var cos_view := sqrt(1.0 - sin_view * sin_view)
					var cos_sum := cos_cone * cos_view - sin_cone * sin_view
					var cos_axis := above / distance
					if cos_axis < cos_sum:
						var sin_sum := sin_cone * cos_view + cos_cone * sin_view
						var sin_axis := sqrt(maxf(0.0, 1.0 - cos_axis * cos_axis))
						facing = minf(facing, cos_axis * cos_sum + sin_axis * sin_sum)
						if facing <= 0.0:
							continue
			var depth := maxf(near, -forward.dot(to_eye) - forward_length * radius)
			var farthest := (basis * to_eye).length() + stretch * radius
			var off_axis := clampf(depth / maxf(near, farthest), 0.2, 1.0)
			var metres := depth * off_axis * pixel
			# With s1 >= s2 the densities, 1 and 1 / cos the sides of the pixel on the surface (see
			# ../bisogno/README.md): short side >= s2, long side^2 >= (s1^2 + (s2 / cos)^2) / 2.
			var sparse := nodes[at + TEXELS_MIN]
			var dense := nodes[at + TEXELS_MAX]
			var tilted := sparse / clampf(facing * turn, 0.001, 1.0)
			var least := metres * maxf(
				sparse, sqrt((dense * dense + tilted * tilted) * 0.5) / view.anisotropy
			)
			var finest := log(maxf(least, 1e-6)) * 1.442695 + bias
			if finest >= level + 1 and level < levels - 1:
				continue  # The parent is enough for the whole node.
			keys.append(tag | (y << 16) | x)
			if finest < level and level > 0:
				var x2 := x * 2
				var y2 := y * 2
				next.append((y2 << 16) | x2)
				next.append((y2 << 16) | (x2 + 1))
				next.append(((y2 + 1) << 16) | x2)
				next.append(((y2 + 1) << 16) | (x2 + 1))
		front = next
		level -= 1
		if level >= 0:
			var side := VtLayout.pages_per_side(levels, level)
			offset -= side * side


## Upper bound of the length of `basis * unit vector`: exact when its axes stay at right angles,
## slightly large when a tilted parent also shears.
static func _longest_stretch(basis: Basis) -> float:
	var xy := absf(basis.x.dot(basis.y))
	var xz := absf(basis.x.dot(basis.z))
	var yz := absf(basis.y.dot(basis.z))
	return sqrt(maxf(
		basis.x.length_squared() + xy + xz,
		maxf(basis.y.length_squared() + xy + yz, basis.z.length_squared() + xz + yz)
	))


func memory_bytes() -> int:
	return nodes.size() * 4


func _clip_mesh(
	arrays: Array, size: int, points: Dictionary[int, PackedVector3Array],
	normals: Dictionary[int, PackedVector3Array], density: Dictionary[int, Vector2]
) -> void:
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices := PackedInt32Array()
	if arrays[Mesh.ARRAY_INDEX] != null:
		indices = arrays[Mesh.ARRAY_INDEX]
	else:
		indices = PackedInt32Array(range(vertices.size()))
	var side := 1 << (levels - 1)
	for t in range(0, indices.size(), 3):
		var a := vertices[indices[t]]
		var ab := vertices[indices[t + 1]] - a
		var ac := vertices[indices[t + 2]] - a
		var uv_a := uvs[indices[t]]
		var uv_ab := uvs[indices[t + 1]] - uv_a
		var uv_ac := uvs[indices[t + 2]] - uv_a
		var normal := ac.cross(ab)  # Godot front faces are clockwise.
		var determinant := uv_ab.cross(uv_ac)
		if normal.length_squared() < 1e-16 or absf(determinant) < 1e-14:
			continue
		normal = normal.normalized()
		var along_u := (ab * uv_ac.y - ac * uv_ab.y) / determinant  # Metres per UV unit.
		var along_v := (ac * uv_ab.x - ab * uv_ac.x) / determinant
		var texels := _texels_per_metre(along_u, along_v, size)
		var low := uv_a.min(uv_a + uv_ab).min(uv_a + uv_ac) * side
		var high := uv_a.max(uv_a + uv_ab).max(uv_a + uv_ac) * side
		# The page is chosen with floor(uv) and its border is its own, so no slack. The tiny step keeps
		# an edge that lies on a page line out of the next page (which may be on the opposite side).
		for cell_y in range(floori(low.y + EDGE), maxi(floori(low.y + EDGE), floori(high.y - EDGE)) + 1):
			for cell_x in range(floori(low.x + EDGE), maxi(floori(low.x + EDGE), floori(high.x - EDGE)) + 1):
				var square := Rect2(cell_x, cell_y, 1, 1).grow(EDGE)
				var piece := _clip(
					[uv_a * side, (uv_a + uv_ab) * side, (uv_a + uv_ac) * side], square
				)
				if piece.is_empty():
					continue
				var cell := posmod(cell_y, side) * side + posmod(cell_x, side)
				if not points.has(cell):
					points[cell] = PackedVector3Array()
					normals[cell] = PackedVector3Array()
					density[cell] = Vector2(INF, INF)
				for corner in piece:
					var delta := corner / side - uv_a
					points[cell].append(
						a + ab * (delta.cross(uv_ac) / determinant) + ac * (uv_ab.cross(delta) / determinant)
					)
				normals[cell].append(normal)
				density[cell] = density[cell].min(texels)


## Singular values of the map from the surface to texels: least and most dense direction.
static func _texels_per_metre(along_u: Vector3, along_v: Vector3, size: int) -> Vector2:
	var uu := along_u.length_squared()
	var vv := along_v.length_squared()
	var uv := along_u.dot(along_v)
	var middle := (uu + vv) * 0.5
	var spread := sqrt(maxf(0.0, (uu - vv) * (uu - vv) * 0.25 + uv * uv))
	return Vector2(size / sqrt(middle + spread), size / sqrt(maxf(middle - spread, 1e-12)))


static func _clip(polygon: PackedVector2Array, square: Rect2) -> PackedVector2Array:
	for side in 4:
		var axis := side & 1
		var direction := 1.0 if side < 2 else -1.0
		var limit := (square.position if side < 2 else square.end)[axis] * direction
		var kept := PackedVector2Array()
		for i in polygon.size():
			var from := polygon[i]
			var to := polygon[(i + 1) % polygon.size()]
			var from_in := from[axis] * direction - limit
			var to_in := to[axis] * direction - limit
			if from_in >= 0.0:
				kept.append(from)
			if (from_in >= 0.0) != (to_in >= 0.0):
				kept.append(from.lerp(to, from_in / (from_in - to_in)))
		polygon = kept
		if polygon.is_empty():
			break
	return polygon


func _store(index: int, points: PackedVector3Array, normals: PackedVector3Array, texels: Vector2) -> void:
	var box := AABB(points[0], Vector3.ZERO)
	for point in points:
		box = box.expand(point)
	var center := box.get_center()
	var radius := 0.0
	for point in points:
		radius = maxf(radius, center.distance_to(point))
	var axis := Vector3.ZERO
	for normal in normals:
		axis += normal
	axis = axis.normalized()
	var cos_cone := 1.0 if axis != Vector3.ZERO else -1.0
	for normal in normals:
		cos_cone = minf(cos_cone, axis.dot(normal))
	var thickness := 0.0
	for point in points:
		thickness = maxf(thickness, absf(axis.dot(point - center)))
	_write(index, center, radius, axis, cos_cone, texels, thickness)


func _merge_level(level: int) -> void:
	var side := VtLayout.pages_per_side(levels, level)
	var offset := VtLayout.level_offset(levels, level)
	var finer_offset := VtLayout.level_offset(levels, level - 1)
	for y in side:
		for x in side:
			var children := PackedInt32Array()
			for child: int in [0, 1, side * 2, side * 2 + 1]:
				var at := (finer_offset + y * 2 * side * 2 + x * 2 + child) * STRIDE
				if nodes[at + RADIUS] >= 0.0:
					children.append(at)
			if children.is_empty():
				continue
			var low := Vector3.INF
			var high := -Vector3.INF
			var axis := Vector3.ZERO
			var texels := Vector2.INF
			for at in children:
				var center := _vector(at)
				var radius := Vector3.ONE * nodes[at + RADIUS]
				low = low.min(center - radius)
				high = high.max(center + radius)
				axis += _vector(at + AXIS)
				texels = texels.min(Vector2(nodes[at + TEXELS_MIN], nodes[at + TEXELS_MAX]))
			var middle := (low + high) * 0.5
			axis = axis.normalized()
			var reach := 0.0
			var angle := 0.0
			var thickness := 0.0
			for at in children:
				reach = maxf(reach, middle.distance_to(_vector(at)) + nodes[at + RADIUS])
				# A child slab tilted by t reaches at most thickness + radius * sin(t) along the new axis.
				var tilt := axis.angle_to(_vector(at + AXIS)) if axis != Vector3.ZERO else PI * 0.5
				thickness = maxf(
					thickness,
					absf(axis.dot(_vector(at) - middle)) + nodes[at + THICKNESS] + nodes[at + RADIUS] * sin(tilt)
				)
				var own := acos(clampf(nodes[at + CONE_COS], -1.0, 1.0))
				angle = maxf(angle, own + tilt if axis != Vector3.ZERO else PI)
			_write(offset + y * side + x, middle, reach, axis, cos(minf(angle, PI)), texels, thickness)


func _vector(at: int) -> Vector3:
	return Vector3(nodes[at], nodes[at + 1], nodes[at + 2])


func _write(
	index: int, center: Vector3, radius: float, axis: Vector3, cos_cone: float, texels: Vector2,
	thickness: float
) -> void:
	var at := index * STRIDE
	for i in 3:
		nodes[at + i] = center[i]
		nodes[at + AXIS + i] = axis[i]
	nodes[at + RADIUS] = radius
	nodes[at + CONE_COS] = cos_cone
	nodes[at + CONE_SIN] = sqrt(maxf(0.0, 1.0 - cos_cone * cos_cone))
	nodes[at + TEXELS_MIN] = texels.x
	nodes[at + TEXELS_MAX] = texels.y
	nodes[at + THICKNESS] = thickness
