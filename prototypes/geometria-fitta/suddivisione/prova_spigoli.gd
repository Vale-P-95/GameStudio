## PROTOTYPE - NOT FOR PRODUCTION
## What must stay hard and what must become round, on shapes of which the answer is known. No card
## needed: godot --headless --path . -s res://prova_spigoli.gd (exit code 1 when one fails).
extends SceneTree

const SIDES := 12
## A bevel becomes an arc of 45 degrees: it swells by 0.14 of its cut, a corner by a little more.
const BEVEL := 0.18

var _failed := 0


func _init() -> void:
	_still("cassa, normali di faccia", _box(Vector3(1, 1, 1), 0.0, false))
	_still("cassa, normali fuse", _box(Vector3(1, 1, 1), 0.0, true))
	_still("asse 2 m, normali fuse", _box(Vector3(2, 0.05, 0.2), 0.0, true))
	_still("esagono piatto a bordo aperto", _disc(6))
	_still("carte incrociate con normali a palla", _cards())
	_still("muro piatto con angolo smussato a 45 gradi", _box(Vector3(3, 2, 0.4), 0.05, true), 0.05 * BEVEL)
	_still("trave 3 m smussata", _box(Vector3(3, 0.15, 0.15), 0.02, true), 0.02 * BEVEL)
	_still("trave con smusso staccato dalle facce", _box(Vector3(3, 0.15, 0.15), 0.02, false), 0.0)
	_round("ottagono piatto a bordo aperto", _disc(8), 1.0, 0.004)
	_round("cilindro liscio con coperchi", _pipe(1.0), 1.0, 0.004)
	_round("fascia di ferro (anello a spigoli vivi)", _pipe(1.1), -1.0, 0.004)
	quit(1 if _failed > 0 else 0)


func _still(name: String, mesh: Mesh, most := 0.0) -> void:
	var worst := RefineSource.of(mesh, 3).worst
	_say(name, worst <= most + 1e-6, "si sposta di %.2f mm (ammessi %.2f)" % [worst * 1000, most * 1000])


## All that lies on the outline of radius `radius` (-1: 1.0 or 1.1) must be on the circle.
func _round(name: String, mesh: Mesh, radius: float, most: float) -> void:
	var read := RefineSource.of(mesh, 3)
	var before := 0.0
	var after := 0.0
	for t in read.count:
		for k in 3:
			var a := read.points[t * 3 + k]
			var b := read.points[t * 3 + (k + 1) % 3]
			var r := Vector2(a.x, a.z).length()
			# Edges along the outline only.
			if absf(a.y - b.y) > 1e-4 or absf(r - Vector2(b.x, b.z).length()) > 1e-4 or r < 0.5:
				continue
			if radius > 0.0 and absf(r - radius) > 1e-4 or a.distance_to(b) > 0.9 * r:
				continue
			var middle := Vector3.ZERO
			middle[k] = 0.5
			middle[(k + 1) % 3] = 0.5
			var bent := read.point_at(t, middle)
			var flat := (a + b) * 0.5
			before = maxf(before, absf(Vector2(flat.x, flat.z).length() / r - 1.0))
			after = maxf(after, absf(Vector2(bent.x, bent.z).length() / r - 1.0))
	_say(name, after <= most, "errore sul raggio %.2f%% -> %.2f%%" % [before * 100, after * 100])


func _say(name: String, good: bool, what: String) -> void:
	print("%s  %-45s %s" % ["ok " if good else "NO ", name, what])
	_failed += 0 if good else 1


## Triangles (three points each) to a mesh; `merged`: one normal a place, else one a face.
func _mesh(at: PackedVector3Array, merged: bool, given := PackedVector3Array()) -> ArrayMesh:
	var way := PackedVector3Array()
	var sums: Dictionary[Vector3i, Vector3] = {}
	for t in at.size() / 3:
		var up := (at[t * 3 + 2] - at[t * 3]).cross(at[t * 3 + 1] - at[t * 3])
		for k in 3:
			way.append(up.normalized())
			var key := Vector3i((at[t * 3 + k] * 1e4).round())
			sums[key] = sums.get(key, Vector3.ZERO) + up.normalized()
	for i in at.size() if merged else 0:
		way[i] = sums[Vector3i((at[i] * 1e4).round())].normalized()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at
	arrays[Mesh.ARRAY_NORMAL] = way if given.is_empty() else given
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _quad(at: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, d: Vector3, out: Vector3) -> void:
	if (c - a).cross(b - a).dot(out) < 0.0:
		at.append_array([a, c, b, a, d, c])
	else:
		at.append_array([a, b, c, a, c, d])


## A box; `cut`: width of the bevel on its twelve edges.
func _box(size: Vector3, cut: float, merged: bool) -> ArrayMesh:
	var at := PackedVector3Array()
	var half := size * 0.5
	for axis in 3:
		var u := (axis + 1) % 3
		var v := (axis + 2) % 3
		for s: float in [-1.0, 1.0]:
			var four := PackedVector3Array()
			for one: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				var p := Vector3.ZERO
				p[axis] = half[axis] * s
				p[u] = (half[u] - cut) * one.x
				p[v] = (half[v] - cut) * one.y
				four.append(p)
			var out := Vector3.ZERO
			out[axis] = s
			_quad(at, four[0], four[1], four[2], four[3], out)
			if cut == 0.0:
				continue
			for w: float in [-1.0, 1.0]:
				# The bevel between this face and the one at w along u.
				var ends := PackedVector3Array()
				for e: float in [-1.0, 1.0]:
					var p := Vector3.ZERO
					p[axis] = half[axis] * s
					p[u] = (half[u] - cut) * w
					p[v] = (half[v] - cut) * e
					var q := p
					q[axis] = (half[axis] - cut) * s
					q[u] = half[u] * w
					ends.append_array([p, q])
				out = Vector3.ZERO
				out[axis] = s
				out[u] = w
				_quad(at, ends[0], ends[1], ends[3], ends[2], out)
	if cut > 0.0:
		for i in 8:
			var s := Vector3(1 if i & 1 else -1, 1 if i & 2 else -1, 1 if i & 4 else -1)
			var three := PackedVector3Array()
			for axis in 3:
				var p := (half - Vector3.ONE * cut) * s
				p[axis] = half[axis] * s[axis]
				three.append(p)
			if (three[2] - three[0]).cross(three[1] - three[0]).dot(s) < 0.0:
				three.reverse()
			at.append_array(three)
	return _mesh(at, merged)


func _disc(sides: int) -> ArrayMesh:
	var at := PackedVector3Array()
	for i in sides:
		var a := TAU * i / sides
		var b := TAU * (i + 1) / sides
		at.append_array([Vector3.ZERO, Vector3(cos(a), 0, sin(a)), Vector3(cos(b), 0, sin(b))])
	return _mesh(at, false)


## Two upright squares across each other, lit as a ball like the leaves of a bush.
func _cards() -> ArrayMesh:
	var at := PackedVector3Array()
	for way: Vector3 in [Vector3.RIGHT, Vector3.BACK]:
		for i in 2:
			for j in 2:
				var a := way * (i - 1.0) + Vector3.UP * (j - 1.0)
				_quad(at, a, a + way, a + way + Vector3.UP, a + Vector3.UP, way.cross(Vector3.UP))
	var way_out := PackedVector3Array()
	for p in at:
		way_out.append((p + Vector3(0.1, 0.2, 0.1)).normalized())
	return _mesh(at, false, way_out)


## Solid cylinder of radius 1 with smooth sides; `outer` > 1: a ring from 1 to `outer`, all hard.
func _pipe(outer: float) -> ArrayMesh:
	var at := PackedVector3Array()
	var way := PackedVector3Array()
	for i in SIDES:
		var a := Vector3(cos(TAU * i / SIDES), 0, sin(TAU * i / SIDES))
		var b := Vector3(cos(TAU * (i + 1) / SIDES), 0, sin(TAU * (i + 1) / SIDES))
		var up := Vector3.UP * 0.3
		for s: float in [1.0] if outer == 1.0 else [1.0, -1.0]:
			var r := outer if s > 0.0 else 1.0
			_quad(at, a * r, b * r, b * r + up, a * r + up, (a + b) * s)
			for p in at.slice(-6):
				way.append((p * Vector3(1, 0, 1)).normalized() * s)
		for s: float in [0.0, 1.0]:
			var y := up * s
			if outer == 1.0:
				at.append_array([y, a + y, b + y] if s > 0.0 else [y, b + y, a + y])
			else:
				_quad(at, a + y, b + y, b * outer + y, a * outer + y, Vector3.UP * (s * 2.0 - 1.0))
			while way.size() < at.size():
				way.append(Vector3.UP * (s * 2.0 - 1.0))
	return _mesh(at, false, way)
