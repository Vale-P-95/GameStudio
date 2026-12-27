# PROTOTYPE - NOT FOR PRODUCTION
## Path field of a crown: how much foliage the light crosses to reach each leaf, for every
## direction, in four numbers per vertex: tau(w) = c0 + c.w. Baked once from the finest level of
## detail; the other levels read the same crown at their own vertices, so a change of level does
## not change the light.
extends RefCounted

## Side of a voxel (m). About one spray of leaves: finer would store the picture of each card.
const VOXEL := 0.4
const DIRECTIONS := 96
## The sun and the moon never shine from below: those directions weigh little in the fit.
const BELOW_WEIGHT := 0.08
## Optical depth stored as 255. One value for every tree, so the material does not change.
const RANGE := 8.0
## Metres of crown per unit of optical depth stored as 255 in COLOR.a.
const REACH_RANGE := 10.0
## Foliage left between the shadow lookup and the open air that no longer matters.
const EXIT_DEPTH := 0.12
const ALPHA_CUT := 0.45

var origin := Vector3.ZERO
var size := Vector3i.ZERO
var density := PackedFloat32Array()
## Share of the light a random leaf area stops (G = 0.5), times how evenly the leaves are spread.
var clumping := 1.0
var leaf_area := 0.0
var directions: Array[Vector3] = []
var weights := PackedFloat32Array()

var _faces := PackedVector3Array()
var _face_uvs := PackedVector2Array()
var _alpha: Image
var _bvh: TriangleMesh


## Surface arrays of the leaves of a GLB, without the import of the editor.
static func surfaces_of(path: String) -> Dictionary[String, Array]:
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	var found: Dictionary[String, Array] = {}
	if document.append_from_file(path, state) != OK:
		return found
	var root := document.generate_scene(state)
	for node: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in node.mesh.get_surface_count():
			found[node.mesh.surface_get_material(i).resource_name] = node.mesh.surface_get_arrays(i)
	root.free()
	return found


## Reads the leaves of the finest level: `arrays` of its surface and the painted atlas.
func build(arrays: Array, atlas: Image) -> void:
	_alpha = atlas
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	for index: int in arrays[Mesh.ARRAY_INDEX]:
		_faces.append(verts[index])
		_face_uvs.append(uvs[index])
	var box := AABB(verts[0], Vector3.ZERO)
	for v in verts:
		box = box.expand(v)
	box = box.grow(VOXEL)
	origin = box.position
	size = Vector3i((box.size / VOXEL).ceil()) + Vector3i.ONE
	density.resize(size.x * size.y * size.z)
	_splat()
	for i in DIRECTIONS:
		var y := 1.0 - 2.0 * (i + 0.5) / DIRECTIONS
		var turn := i * PI * (3.0 - sqrt(5.0))
		var flat := sqrt(1.0 - y * y)
		directions.append(Vector3(cos(turn) * flat, y, sin(turn) * flat))
		weights.append(1.0 if y > 0.05 else BELOW_WEIGHT)


## Painted leaf area of every card, spread on the eight voxels around each sample.
func _splat() -> void:
	const SIDE := 6
	for f in range(0, _faces.size(), 3):
		var ab := _faces[f + 1] - _faces[f]
		var ac := _faces[f + 2] - _faces[f]
		var share := ab.cross(ac).length() * 0.5 / (SIDE * SIDE)
		for i in SIDE:
			for j in SIDE:
				# Even points of the unit square folded on the triangle.
				var u := (i + 0.5) / SIDE
				var v := (j + 0.5) / SIDE
				if u + v > 1.0:
					u = 1.0 - u
					v = 1.0 - v
				var uv := _face_uvs[f] * (1.0 - u - v) + _face_uvs[f + 1] * u + _face_uvs[f + 2] * v
				if not opaque(uv):
					continue
				leaf_area += share
				_add(_faces[f] + ab * u + ac * v, share)


## True where the painted leaf covers its card.
func opaque(uv: Vector2) -> bool:
	var x := clampi(int(uv.x * _alpha.get_width()), 0, _alpha.get_width() - 1)
	var y := clampi(int(uv.y * _alpha.get_height()), 0, _alpha.get_height() - 1)
	return _alpha.get_pixel(x, y).a > ALPHA_CUT


func _add(at: Vector3, area: float) -> void:
	var p := (at - origin) / VOXEL
	var cell := Vector3i(p.floor())
	var t := p - p.floor()
	for c in 8:
		var o := Vector3i(c & 1, (c >> 1) & 1, c >> 2)
		var part := (
			(t.x if o.x else 1.0 - t.x) * (t.y if o.y else 1.0 - t.y) * (t.z if o.z else 1.0 - t.z)
		)
		var n := cell + o
		density[n.x + size.x * (n.y + size.y * n.z)] += area * part / (VOXEL * VOXEL * VOXEL)


## Leaf area density (m2 per m3) at a point of the model.
func density_at(at: Vector3) -> float:
	var x := (at.x - origin.x) / VOXEL
	var y := (at.y - origin.y) / VOXEL
	var z := (at.z - origin.z) / VOXEL
	var i := int(x)
	var j := int(y)
	var k := int(z)
	if x < 0.0 or y < 0.0 or z < 0.0 or i >= size.x - 1 or j >= size.y - 1 or k >= size.z - 1:
		return 0.0
	x -= i
	y -= j
	z -= k
	var n := i + size.x * (j + size.y * k)
	var up := size.x
	var deep := size.x * size.y
	var low := lerpf(
		lerpf(density[n], density[n + 1], x), lerpf(density[n + up], density[n + up + 1], x), y
	)
	n += deep
	var high := lerpf(
		lerpf(density[n], density[n + 1], x), lerpf(density[n + up], density[n + up + 1], x), y
	)
	return lerpf(low, high, z)


## Optical depth from a point to the open air. Returns (depth, metres to the last foliage).
func march(from: Vector3, way: Vector3, step: float = VOXEL * 0.75) -> Vector2:
	var sums := PackedFloat32Array()
	var total := 0.0
	var gain := 0.5 * clumping * step
	var box := AABB(origin, Vector3(size - Vector3i.ONE) * VOXEL)
	var at := from + way * step * 0.5
	while box.has_point(at) or (sums.is_empty() and at.distance_to(from) < 3.0):
		total += density_at(at) * gain
		sums.append(total)
		at += way * step
	var exit := sums.size()
	while exit > 0 and total - sums[exit - 1] < EXIT_DEPTH:
		exit -= 1
	return Vector2(total, exit * step)


## True if a leaf stands between a point and the open air: the cards themselves, not the voxels.
func ray_open(from: Vector3, way: Vector3) -> bool:
	if _bvh == null:
		_bvh = TriangleMesh.new()
		_bvh.create_from_faces(_faces)
	var at := from
	for i in 200:
		var hit := _bvh.intersect_ray(at, way)
		if hit.is_empty():
			return true
		var f: int = hit["face_index"] * 3
		var where: Vector3 = hit["position"]
		var w := Geometry3D.get_triangle_barycentric_coords(
			where, _faces[f], _faces[f + 1], _faces[f + 2]
		)
		var uv := _face_uvs[f] * w.x + _face_uvs[f + 1] * w.y + _face_uvs[f + 2] * w.z
		if opaque(uv):
			return false
		at = where + way * 0.003
	return true


## Mean light that reaches the leaves around a point, by rays: the truth of the voxels.
func ray_transmittance(from: Vector3, way: Vector3, rays: int, rng: RandomNumberGenerator) -> float:
	var open := 0
	for i in rays:
		var spread := Vector3(rng.randfn(), rng.randfn(), rng.randfn())
		var near := from + spread * VOXEL * 0.4
		var bent := (way + Vector3(rng.randfn(), rng.randfn(), rng.randfn()) * 0.06).normalized()
		open += int(ray_open(near + bent * 0.02, bent))
	return float(open) / rays


## Leaves come in sprays, which let more light through than the same area spread evenly. Finds the
## one factor that gives the voxels the light of the rays, by bisection on the mean transmittance.
func calibrate(points: PackedVector3Array, samples: int, rays: int, seed_value: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	clumping = 1.0
	var truth := 0.0
	var depths := PackedFloat32Array()
	for i in samples:
		var from := points[rng.randi() % points.size()]
		var way := Vector3(rng.randfn(), absf(rng.randfn()) + 0.05, rng.randfn()).normalized()
		truth += ray_transmittance(from, way, rays, rng) / samples
		depths.append(march(from, way).x)
	var low := 0.1
	var high := 2.0
	for i in 24:
		var middle := (low + high) * 0.5
		var light := 0.0
		for depth in depths:
			light += exp(-depth * middle) / samples
		if light > truth:
			low = middle
		else:
			high = middle
	clumping = (low + high) * 0.5


## Four numbers for one point. `kind`: "depth" least squares on the depth, "cone" on the depth of
## the mean light of a cone around each direction, "light" on the light that arrives.
func fit(depths: PackedFloat32Array, kind: String = "light") -> Vector4:
	var target := depths
	if kind == "cone":
		target = _cone_depths(depths)
	var c := _solve(target, PackedFloat32Array())
	if kind != "light":
		return c
	# Gauss-Newton on exp(-tau): an error where little light comes anyway does not count, and the
	# gaps, where most of it comes, do.
	for turn in 8:
		var residual := PackedFloat32Array()
		var slope := PackedFloat32Array()
		for i in directions.size():
			var light := exp(-maxf(c.w + _dot(c, directions[i]), 0.0))
			residual.append(light - exp(-depths[i]))
			slope.append(light)
		c += _solve(residual, slope) * 0.8
		c.w = clampf(c.w, 0.0, RANGE)
	return c


func _dot(c: Vector4, w: Vector3) -> float:
	return c.x * w.x + c.y * w.y + c.z * w.z


## Weighted least squares on (w.x, w.y, w.z, 1), each row scaled by `slope` when there is one.
func _solve(target: PackedFloat32Array, slope: PackedFloat32Array) -> Vector4:
	var m := Projection(Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO)
	var right := Vector4.ZERO
	for i in directions.size():
		var d := directions[i]
		var row := Vector4(d.x, d.y, d.z, 1.0) * (slope[i] if not slope.is_empty() else 1.0)
		var w := weights[i]
		m.x += row * row.x * w
		m.y += row * row.y * w
		m.z += row * row.z * w
		m.w += row * row.w * w
		right += row * target[i] * w
	# A little weight on staying put: deep points have almost no light to fit.
	var keep := 0.02
	m.x.x += keep
	m.y.y += keep
	m.z.z += keep
	m.w.w += keep
	return m.inverse() * right


func _cone_depths(depths: PackedFloat32Array) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for a in directions:
		var light := 0.0
		var all := 0.0
		for i in directions.size():
			var w := pow(maxf(a.dot(directions[i]), 0.0), 8.0)
			light += exp(-depths[i]) * w
			all += w
		out.append(-log(maxf(light / all, 1e-6)))
	return out


## Where each vertex reads the crown: between its corner and the middle of its card. The corners of
## the large cards of the far levels stick out in the open air, where there is no leaf to light:
## read there, the far tree would be brighter than the near one.
static func anchors(arrays: Array) -> PackedVector3Array:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var card := PackedInt32Array(range(verts.size()))
	# Vertices joined by a triangle belong to one card.
	var moved := true
	while moved:
		moved = false
		for f in range(0, index.size(), 3):
			var first := mini(card[index[f]], mini(card[index[f + 1]], card[index[f + 2]]))
			for k in 3:
				if card[index[f + k]] != first:
					card[index[f + k]] = first
					moved = true
	var middle := PackedVector3Array()
	middle.resize(verts.size())
	var count := PackedInt32Array()
	count.resize(verts.size())
	for v in verts.size():
		middle[card[v]] += verts[v]
		count[card[v]] += 1
	var out := PackedVector3Array()
	for v in verts.size():
		out.append(verts[v].lerp(middle[card[v]] / count[card[v]], 0.5))
	return out


static func pack(c: Vector4) -> PackedByteArray:
	return PackedByteArray([
		clampi(roundi((c.x / RANGE * 0.5 + 0.5) * 255.0), 0, 255),
		clampi(roundi((c.y / RANGE * 0.5 + 0.5) * 255.0), 0, 255),
		clampi(roundi((c.z / RANGE * 0.5 + 0.5) * 255.0), 0, 255),
		clampi(roundi(c.w / RANGE * 255.0), 0, 255),
	])


## Same as path_unpack() in light_path.gdshaderinc.
static func unpack(bytes: PackedByteArray, at: int) -> Vector4:
	return Vector4(
		(bytes[at] / 255.0 * 2.0 - 1.0) * RANGE,
		(bytes[at + 1] / 255.0 * 2.0 - 1.0) * RANGE,
		(bytes[at + 2] / 255.0 * 2.0 - 1.0) * RANGE,
		bytes[at + 3] / 255.0 * RANGE
	)


static func depth(c: Vector4, way: Vector3) -> float:
	return maxf(c.w + c.x * way.x + c.y * way.y + c.z * way.z, 0.0)


## Mean light on the leaves of a level, over their area and the upper half of the sky, with every
## depth times `thicker`.
func mean_light(arrays: Array, fields: Array[Vector4], thicker: float) -> float:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var light := 0.0
	var all := 0.0
	for f in range(0, index.size(), 3):
		var a := index[f]
		var b := index[f + 1]
		var c := index[f + 2]
		var area := (verts[b] - verts[a]).cross(verts[c] - verts[a]).length()
		var field := (fields[a] + fields[b] + fields[c]) / 3.0 * thicker
		for i in range(0, directions.size(), 5):
			if directions[i].y > 0.05:
				light += exp(-depth(field, directions[i])) * area
				all += area
	return light / all


## Bakes one level: {"field": 4 bytes per vertex for CUSTOM0, "reach": 1 byte per vertex for
## COLOR.a, metres to the open air per unit of depth}. `target`: mean light of the finest level,
## which the others are brought to (their larger cards reach further out); below 0 for that level.
func bake(arrays: Array, target: float = -1.0) -> Dictionary[String, Variant]:
	var points := anchors(arrays)
	var fields: Array[Vector4] = []
	var reaches := PackedFloat32Array()
	var known: Dictionary[Vector3, int] = {}
	for p in points:
		if known.has(p):
			fields.append(fields[known[p]])
			reaches.append(reaches[known[p]])
			continue
		known[p] = fields.size()
		var depths := PackedFloat32Array()
		var exits := PackedFloat32Array()
		for way in directions:
			var ray := march(p, way)
			depths.append(ray.x)
			exits.append(ray.y)
		fields.append(fit(depths))
		reaches.append(reach_of(fields[-1], exits))
	var thicker := 1.0
	if target > 0.0:
		var low := 0.5
		var high := 3.0
		for i in 16:
			thicker = (low + high) * 0.5
			if mean_light(arrays, fields, thicker) > target:
				low = thicker
			else:
				high = thicker
	var field := PackedByteArray()
	var reach := PackedByteArray()
	for v in fields.size():
		field.append_array(pack(fields[v] * thicker))
		reach.append(clampi(ceili(reaches[v] / thicker / REACH_RANGE * 255.0), 0, 255))
	return {
		"field": field,
		"reach": reach,
		"thicker": thicker,
		"light": mean_light(arrays, fields, thicker),
	}


## Metres per unit of depth that carry most directions out of the crown: too far only skips other
## things close by, too short leaves the crown's own shadow twice.
func reach_of(c: Vector4, exits: PackedFloat32Array) -> float:
	var ratios: Array[float] = []
	for i in directions.size():
		if directions[i].y > 0.05:
			ratios.append(exits[i] / maxf(depth(c, directions[i]), 0.15))
	ratios.sort()
	return ratios[int(ratios.size() * 0.8)]
