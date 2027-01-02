## What the things in the water look like, made of what the harbour already has: the casks by the
## inn, its boards and its sackcloth. One mesh for each kind, shared by all that are alike.
class_name DriftLooks
extends RefCounted

const ART := "res://assets/art/environments/narrows_porto/"
const CASKS := ART + "locanda_fuori.glb"
const CASK_NODE := "BottiFuori"
const BOARD := ART + "legno.tres"
const SACKS := ART + "corderia.glb"
const SACK_NODE := "Sacco0"
## Timber that has been long in the sea, and its colour over that of the material.
const WORN := ART + "larice_marea.tres"
const WORN_TINT := Color(0.74, 0.7, 0.66)
## Colour of old boards, one a little unlike the next.
const WOOD := Color(0.33, 0.215, 0.13)
const SLAT := 0.018
const SLATS := 4
const GAP := 0.012
## The head of a cask 1 m long is past this (m from its middle).
const HEAD := 0.42

static var _made: Dictionary[String, Mesh] = {}


## The look of `kind`, of this `stuff`.
static func of(kind: String, stuff: DriftStuff) -> MeshInstance3D:
	if not _made.has(kind):
		if stuff.form == DriftStuff.Form.CASK:
			_made[kind] = _cask(stuff.size.x, stuff.leaks == 0.0)
		elif kind.begins_with("cassa"):
			_made[kind] = _crate(stuff.size)
		elif kind.ends_with("del relitto"):
			_made[kind] = _driftwood(stuff.size)
		elif kind.begins_with("sacco"):
			_made[kind] = _sack(stuff.size)
		else:
			_made[kind] = _boards([AABB(-stuff.size * 0.5, stuff.size)])
		# The cask by the inn leaves the points of its neighbour in the mesh: they are not drawn.
		(_made[kind] as ArrayMesh).custom_aabb = AABB(-stuff.size * 0.5, stuff.size).grow(0.05)
	var drawn := MeshInstance3D.new()
	drawn.mesh = _made[kind]
	return drawn


## One of the two casks by the inn, laid along x; a shorter one is a keg of the same make. By the
## inn they stand on the end that has no head: a `whole` one gets it here.
static func _cask(long: float, whole: bool) -> Mesh:
	var pair := _piece(CASKS, CASK_NODE)
	var room := pair.get_aabb()
	var one := AABB(room.position, Vector3(room.size.z, room.size.y, room.size.z))
	var cask := _lay(pair, one, Vector3(room.size.z, room.size.y, room.size.z) * long)
	return _close(cask, HEAD * long) if whole else cask


## The cask with the head it has past `from` (m from its middle) at its other end too.
static func _close(cask: Mesh, from: float) -> Mesh:
	var out := ArrayMesh.new()
	for surface in cask.get_surface_count():
		var tool := SurfaceTool.new()
		tool.append_from(cask, surface, Transform3D.IDENTITY)
		if surface == 0:
			tool.append_from(
				_head_of(cask, from), 0, Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO)
			)
		tool.commit(out)
		out.surface_set_material(surface, cask.surface_get_material(surface))
	return out


static func _head_of(cask: Mesh, from: float) -> Mesh:
	var arrays := cask.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var faces: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var corners: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var kept := PackedInt32Array()
	for i in range(0, corners.size(), 3):
		var at := corners[i]
		if points[at].x > from and faces[at].x > 0.8:
			kept.append_array(corners.slice(i, i + 3))
	arrays[Mesh.ARRAY_INDEX] = kept
	var head := ArrayMesh.new()
	head.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return head


## The sack that hangs in the rope walk, without its rope, lying down and full.
static func _sack(size: Vector3) -> Mesh:
	var sack := _piece(SACKS, SACK_NODE)
	return _lay(sack, sack.get_aabb(), Vector3(size.y, size.x, size.z), "corda")


static func _piece(path: String, title: String) -> MeshInstance3D:
	var place: Node3D = load(path).instantiate()
	var found: MeshInstance3D = place.find_child(title, true, false)
	found.owner = null
	found.get_parent().remove_child(found)
	place.free()
	return found


## What stands in `room` of an upright `piece`, as big as `size`, laid along x around its middle.
## It uses up the piece; the parts of the material `without` stay out.
static func _lay(piece: MeshInstance3D, room: AABB, size: Vector3, without := "") -> Mesh:
	var out := ArrayMesh.new()
	var laid := Transform3D(Basis(Vector3.BACK, -PI * 0.5), Vector3.ZERO)
	laid = laid * Transform3D(Basis.from_scale(size / room.size), Vector3.ZERO)
	laid = laid * Transform3D(Basis.IDENTITY, -room.get_center())
	for surface in piece.mesh.get_surface_count():
		# The model carries only the names of the harbour's materials.
		var title := piece.mesh.surface_get_material(surface).resource_name
		if title == without:
			continue
		var arrays := piece.mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var corners: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var kept := PackedInt32Array()
		for i in range(0, corners.size(), 3):
			if points[corners[i]].x <= room.end.x:
				kept.append_array([corners[i], corners[i + 1], corners[i + 2]])
		arrays[Mesh.ARRAY_INDEX] = kept
		var whole := ArrayMesh.new()
		whole.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var tool := SurfaceTool.new()
		tool.append_from(whole, 0, laid)
		tool.commit(out)
		out.surface_set_material(out.get_surface_count() - 1, load(ART + title + ".tres"))
	piece.free()
	return out


## Slats nailed on four posts: the water comes in between them.
static func _crate(size: Vector3) -> Mesh:
	var parts: Array[AABB] = []
	var half := size * 0.5
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			var post := Vector3(0.045, size.y - SLAT * 2.0, 0.045)
			var at := Vector3(x * (half.x - SLAT - 0.0225), 0.0, z * (half.z - SLAT - 0.0225))
			parts.append(AABB(at - post * 0.5, post))
	for i in SLATS:
		var high := size.y / SLATS
		var low := -half.y + i * high
		for to: float in [-1.0, 1.0]:
			var long := Vector3(size.x, high - GAP, SLAT)
			parts.append(AABB(Vector3(-half.x, low, to * (half.z - SLAT * 0.5) - SLAT * 0.5), long))
			var short := Vector3(SLAT, high - GAP, size.z - SLAT * 2.0)
			var side := to * (half.x - SLAT * 0.5) - SLAT * 0.5
			parts.append(AABB(Vector3(side, low, -half.z + SLAT), short))
			var wide := size.z / SLATS
			var lid := Vector3(size.x - 0.004, SLAT, wide - GAP)
			var over := to * (half.y - SLAT * 0.5) - SLAT * 0.5
			parts.append(AABB(Vector3(-half.x + 0.002, over, -half.z + i * wide), lid))
	return _boards(parts)


## A timber broken off the wreck and rolled by the sea: no edge left sharp, its ends splintered.
static func _driftwood(size: Vector3) -> Mesh:
	const RINGS := 30
	const SIDES := 20
	var noise := FastNoiseLite.new()
	noise.seed = 17 + int(size.y * 100.0)
	noise.frequency = 1.6
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in RINGS + 1:
		var part := float(i) / RINGS
		# Closer together where the ends break up.
		var x := (smoothstep(0.0, 1.0, part) * 0.4 + part * 0.6 - 0.5) * size.x
		var tip := clampf((size.x * 0.5 - absf(x)) / 0.22, 0.0, 1.0)
		for k in SIDES + 1:
			var turn := TAU * (k % SIDES) / SIDES
			var out := Vector2(cos(turn), sin(turn))
			# A rounded rectangle.
			var flat := pow(pow(absf(out.x), 7.0) + pow(absf(out.y), 7.0), -1.0 / 7.0)
			var at := Vector2(out.x * size.y, out.y * size.z) * 0.5 * flat
			var rough := noise.get_noise_3d(x * 1.5, out.x * 2.0, out.y * 2.0)
			var split := noise.get_noise_2d(out.x * 9.0 + 40.0, out.y * 9.0)
			at *= 1.0 + rough * 0.14
			at *= lerpf(0.62 + split * 0.5, 1.0, sqrt(tip))
			var long := x - signf(x) * (1.0 - tip) * (0.06 + 0.2 * absf(split))
			var shade := clampf(1.0 + rough * 0.5 - (1.0 - tip) * 0.25, 0.5, 1.3)
			tool.set_color(Color(WORN_TINT * shade, 1.0))
			tool.set_uv(Vector2(float(k) / SIDES * (size.y + size.z) * 2.0, x + 0.3 * size.y))
			tool.add_vertex(Vector3(long, at.x, at.y))
	var row := SIDES + 1
	for i in RINGS:
		for k in SIDES:
			var a := i * row + k
			for corner: int in [a, a + row, a + 1, a + 1, a + row, a + row + 1]:
				tool.add_index(corner)
	for k in range(1, SIDES - 1):
		for corner: int in [0, k, k + 1]:
			tool.add_index(corner)
		for corner: int in [0, k + 1, k]:
			tool.add_index(RINGS * row + corner)
	tool.generate_normals()
	tool.generate_tangents()
	tool.set_material(load(WORN))
	return tool.commit()


## Boxes of wood, with the grain along their longest side.
static func _boards(parts: Array[AABB]) -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var chance := RandomNumberGenerator.new()
	chance.seed = 11
	for part in parts:
		tool.set_color(WOOD * chance.randf_range(0.78, 1.22))
		var long := part.size.max_axis_index()
		for axis in 3:
			for to: float in [-1.0, 1.0]:
				_side(tool, part, axis, to, long)
	tool.generate_tangents()
	tool.set_material(load(BOARD))
	return tool.commit()


static func _side(tool: SurfaceTool, part: AABB, axis: int, to: float, long: int) -> void:
	var u := (axis + 1) % 3
	var v := (axis + 2) % 3
	var out := Vector3.ZERO
	out[axis] = to
	var centre := part.get_center()
	var turns := [0, 1, 2, 0, 2, 3] if to < 0.0 else [0, 2, 1, 0, 3, 2]
	for turn: int in turns:
		var at := centre
		at[axis] += to * part.size[axis] * 0.5
		at[u] += part.size[u] * (0.5 if turn in [1, 2] else -0.5)
		at[v] += part.size[v] * (0.5 if turn in [2, 3] else -0.5)
		var along := at[long] if axis != long else at[u]
		var across := at[v] if u == long or axis == long else at[u]
		tool.set_normal(out)
		tool.set_uv(Vector2(across + part.position.y * 1.7, along))
		tool.add_vertex(at)
