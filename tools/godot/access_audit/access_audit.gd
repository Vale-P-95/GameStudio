## Checks that people could use the buildings of a land from outside: ladders that stand on
## something and lead somewhere, doors with nothing in the way, planks that carry Wren, houses
## that stand on the ground.
##
## It measures what is drawn, not only what is solid: a barrel without a collider in front of a
## door is still in front of a door. The findings are observations; what is meant to be so is
## listed with its reason in `eccezioni.json`.
extends RefCounted

const LADDERS := "res://tools/godot/access_audit/ladders.json"
const EXCEPTIONS := "res://tools/godot/access_audit/eccezioni.json"
const FloorFlood := preload("res://tools/godot/playtester/floor_flood.gd")

## The drawn pieces near doors and ladders get a body of their own on this layer.
const DRAWN := 1 << 28
## Collision of a single piece measured away from the land, see `stage_floors`.
const SOLID := 1 << 27
const WORLD := 1
## Surfaces of the kits that do not stop anybody: grass, leaves, cloth.
const SOFT: Array[String] = ["Grass", "Leaf", "Cloth"]

## A foot may hang this far over what is under it: the table of the ladders has the foot from the
## rungs, and the rails go on for half a step (m).
const HANG := 0.25
## A foot this far under the water stands in it, whatever the bottom (m).
const DIPPED := 0.4
## Deeper than this under the ground the lower rungs are lost (m).
const BURIED := 1.6
## The rail of a ladder ends within this of the floor it serves: over it, or under it (m).
const HEAD_OVER := 1.6
const HEAD_UNDER := 0.45
## Where the floor at the top is looked for, past the head (m).
const LANDINGS: Array[float] = [0.35, 0.55, 0.8, 1.1]
## Side steps tried on it (m).
const ASIDE: Array[float] = [0.0, -0.45, 0.45]
const BODY_RADIUS := 0.3
const BODY_HEIGHT := 1.7

## In front of a door: from this far out of the leaf (nearer are its frame and its step) to this
## far, as wide as Wren (m).
const DOOR_FROM := 0.3
const DOOR_TO := 1.35
const DOOR_SIDES: Array[float] = [-0.35, -0.24, -0.12, 0.0, 0.12, 0.24, 0.35]
const DOOR_HEIGHTS: Array[float] = [0.22, 0.45, 0.75, 1.1, 1.35, 1.6]
## A railing is no obstacle: it stands at least this far out, and this far past it the floor
## drops this much (m).
const EDGE_FROM := 0.6
const EDGE_PAST := 0.35
const EDGE_DROP := 0.6
## Pieces with their origin nearer than this to a door or a ladder are drawn for the check (m).
const AROUND := 9.0

## Grid of the floors, smallest floor that counts (cells), and the height under which the ground
## carries Wren anyway (m).
const FLOOR_CELL := 0.25
const FLOOR_LEAST := 14
const FLOOR_LOW := 0.35
const FLOOR_NEAR := 0.3
## Narrower than Wren it is an edge; lower she stands in it to the shins at most (m).
const FLOOR_WIDE := 0.7
const FLOOR_HIGH := 0.55
## What Wren steps up without a jump (m).
const FLOOR_STEP := 0.36
## A building is at least this tall and this wide (m); its base is what it draws this near its
## lowest point, looked at on this grid (m).
const HOUSE_TALL := 4.0
const HOUSE_WIDE := 2.5
const BASE_THICK := 0.6
const BASE_CELL := 0.5
## It hangs when this share of the base has more than this much air under it (m). Under a smaller
## share it is a house across a step, with the air on the inside.
const BASE_AIR := 0.6
const BASE_SHARE := 0.4
## Where the pieces are looked at one by one, away from the land.
const STAGE := Vector3(0.0, 3000.0, 0.0)
const STAGE_STEP := 60.0

## Every piece put by hand: `piece`, `at` (Transform3D), `doors` (kit entries), `solid`, `name`.
var pieces: Array[Dictionary] = []
## One Dictionary each: `check`, `piece`, `at` (Vector3), `what`, plus the measures.
var findings: Array[Dictionary] = []

var _world: Node3D
var _space: PhysicsDirectSpaceState3D
var _ladders: Dictionary = {}
var _holder: Node3D
var _faces: Dictionary[String, PackedVector3Array] = {}
var _shown: Dictionary[int, bool] = {}
var _bases: Dictionary[String, PackedVector3Array] = {}
var _stages: Dictionary[String, Vector3] = {}


func _init(world: Node3D) -> void:
	_world = world
	_ladders = JSON.parse_string(FileAccess.get_file_as_string(LADDERS))
	_holder = Node3D.new()
	_holder.name = "AccessAudit"
	world.add_child(_holder)
	_read_pieces()


## Puts a body on what is drawn around the doors and the ladders: wait two physics frames after
## it, then call the checks.
func prepare() -> void:
	var spots := PackedVector3Array()
	for piece in pieces:
		if not piece["doors"].is_empty() or _ladders.has(piece["piece"]):
			spots.append(piece["at"].origin)
	for i in pieces.size():
		var at: Vector3 = pieces[i]["at"].origin
		for spot in spots:
			if absf(at.x - spot.x) < AROUND and absf(at.z - spot.z) < AROUND:
				_show(i)
				break


func run() -> Array[Dictionary]:
	_space = _world.get_world_3d().direct_space_state
	for i in pieces.size():
		_check_ladders(pieces[i])
		_check_doors(pieces[i], i)
		_check_base(pieces[i])
	return findings


## The findings that `eccezioni.json` does not explain.
static func unexplained(land: String, found: Array[Dictionary]) -> Array[Dictionary]:
	var known: Array = JSON.parse_string(FileAccess.get_file_as_string(EXCEPTIONS))["exceptions"]
	return found.filter(
		func(one: Dictionary) -> bool:
			return not known.any(func(k: Dictionary) -> bool: return _explains(k, land, one))
	)


## The reasons of `eccezioni.json` for this land that explain nothing any more: to be taken out.
static func unused(land: String, found: Array[Dictionary]) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for known: Dictionary in (
		JSON.parse_string(FileAccess.get_file_as_string(EXCEPTIONS))["exceptions"]
	):
		if known["land"] != land:
			continue
		if not found.any(func(one: Dictionary) -> bool: return _explains(known, land, one)):
			out.append(known)
	return out


static func _explains(known: Dictionary, land: String, one: Dictionary) -> bool:
	for key: String in ["check", "piece", "what"]:
		if known.has(key) and not String(one[key]).match(String(known[key])):
			return false
	if known.has("land") and known["land"] != land:
		return false
	if known.has("at"):
		var spot := Vector2(float(known["at"][0]), float(known["at"][1]))
		return spot.distance_to(Vector2(one["at"].x, one["at"].z)) < 1.5
	return true


static func line(one: Dictionary) -> String:
	var at: Vector3 = one["at"]
	return (
		"%s | %s (%.1f, %.1f, %.1f) | %s"
		% [one["check"], one["piece"], at.x, at.y, at.z, one["what"]]
	)


func _read_pieces() -> void:
	var levels := _world.get_node_or_null("Levels")
	if levels != null:
		var data: Dictionary = JSON.parse_string(
			FileAccess.get_file_as_string("res://src/levels/stillmere/data/stillmere_levels.json")
		)
		for i in data["pieces"].size():
			var entry: Dictionary = data["pieces"][i]
			var node := levels.get_child(i) as Node3D
			var size := StillmereLevels.size_of(entry)
			size *= PropVariety.size_at(String(entry["piece"]), node.position)
			var doors: Array = entry.get("doors", []).map(
				func(d: Dictionary) -> Dictionary:
					return {"at": [d["x"], d["y"], d["z"]], "yaw": d["yaw"], "width": 0.92}
			)
			_note(
				entry["piece"],
				node.global_transform.scaled_local(size),
				doors,
				bool(entry["solid"])
			)
		return
	var objects: ObjectPlacer = _world.get("objects")
	for item: Dictionary in _world.get("layout").data["objects"]:
		var info: Dictionary = objects._kinds.get(item["k"], {})
		if not info.has("kit"):
			continue
		var at := objects._transform_of(item, _world.height_at)
		var doors: Array = info.get("doors", []) + info.get("ways", [])
		var wide: Array = info.get("ways", [])
		if not wide.is_empty():  # the two leaves of a wide door: the way between them counts
			doors = doors.filter(func(d: Dictionary) -> bool: return d.has("room"))
		_note(String(info["kit"]), at, doors, String(info.get("collide", "kit")) != "none")


func _note(piece: String, at: Transform3D, doors: Array, solid: bool) -> void:
	pieces.append({"piece": piece, "at": at, "doors": doors, "solid": solid})


func _add(check: String, piece: String, at: Vector3, what: String, more := {}) -> void:
	findings.append({"check": check, "piece": piece, "at": at, "what": what}.merged(more))


# --- what is drawn


## Triangles of the nearest model of a piece that would stop a body.
func hard_faces(piece: String) -> PackedVector3Array:
	if _faces.has(piece):
		return _faces[piece]
	var out := PackedVector3Array()
	var mesh := KitLibrary.mesh(piece, 0)
	for surface in mesh.get_surface_count() if mesh != null else 0:
		var material := mesh.surface_get_material(surface)
		var label := material.resource_name if material != null else ""
		label += (mesh as ArrayMesh).surface_get_name(surface) if mesh is ArrayMesh else ""
		if SOFT.any(func(word: String) -> bool: return label.contains(word)):
			continue
		var arrays := mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for k in order:
			out.append(points[k])
	_faces[piece] = out
	return out


func _show(i: int) -> void:
	if _shown.has(i):
		return
	_shown[i] = true
	var piece := pieces[i]
	var faces := hard_faces(piece["piece"])
	if not faces.is_empty():
		_body(faces, piece["at"], DRAWN).set_meta(&"piece", i)


func _body(faces: PackedVector3Array, at: Transform3D, layer: int) -> StaticBody3D:
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(Transform3D(at.basis, Vector3.ZERO) * faces)
	shape.backface_collision = true
	var part := CollisionShape3D.new()
	part.shape = shape
	var body := StaticBody3D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	body.position = at.origin
	body.add_child(part)
	_holder.add_child(body)
	return body


func _ray(from: Vector3, to: Vector3, mask: int) -> Dictionary:
	return _space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, mask))


## Height of the highest thing at or under `from`: something drawn or solid, or the ground.
func _floor_under(from: Vector3, mask := WORLD | DRAWN) -> float:
	var ground := float(_world.height_at(from.x, from.z))
	var hit := _ray(from, from + Vector3.DOWN * 12.0, mask)
	return maxf(ground, hit["position"].y) if hit else ground


# --- ladders


func _check_ladders(piece: Dictionary) -> void:
	var entry: Dictionary = _ladders.get(piece["piece"], {})
	for spec: Dictionary in entry.get("ladders", []):
		var place: Transform3D = piece["at"]
		var foot := place * _vector(spec["foot"])
		var head := place * _vector(spec["head"])
		_check_foot(piece, spec, foot, head)
		_check_head(piece, foot, head)


func _check_foot(piece: Dictionary, spec: Dictionary, foot: Vector3, head: Vector3) -> void:
	var run := head - foot
	var side := Vector3(-run.z, 0.0, run.x)
	if side.length() < 0.05:
		side = piece["at"].basis.x
	side = side.normalized() * float(spec["width"]) * 0.36
	# Between the rails, a little over their end: the higher of the two sides may be a stone.
	var gap := INF
	for shift: Vector3 in [side, -side, Vector3.ZERO]:
		var from := foot + shift + Vector3.UP * 0.1
		gap = minf(gap, foot.y - _floor_under(from))
	if gap > HANG:
		if _water_over(foot):
			return
		_add(
			"scala senza appoggio",
			piece["piece"],
			foot,
			"il piede è a %.2f m da quello che ha sotto" % gap,
			{"gap": gap}
		)
	elif foot.y - float(_world.height_at(foot.x, foot.z)) < -BURIED:
		_add("scala senza appoggio", piece["piece"], foot, "sepolta per più di %.1f m" % BURIED)


func _water_over(at: Vector3) -> bool:
	var layout: StillmereLayout = _world.get("layout")
	return layout.has_water() and at.y < layout.water_level() - DIPPED if layout != null else false


func _check_head(piece: Dictionary, foot: Vector3, head: Vector3) -> void:
	for node in _world.get_tree().get_nodes_in_group(KitLadder.GROUP):
		var ladder := node as KitLadder
		if ladder.foot.distance_to(foot) < 1.0 and ladder.top.distance_to(head) < 2.0:
			if not _stands_at(ladder.exit):
				_add(
					"scala che non porta a niente", piece["piece"], head, "nessun posto all'uscita"
				)
			return
	var on := Vector3(head.x - foot.x, 0.0, head.z - foot.z)
	var ways: Array[Vector3] = [on.normalized()]
	if on.length() < 0.15:
		var flat: Vector3 = piece["at"].basis.z.normalized()
		var across: Vector3 = piece["at"].basis.x.normalized()
		ways = [flat, -flat, across, -across]
	var landing := Vector3.INF
	for way in ways:
		landing = _landing(head, way)
		if landing.is_finite():
			break
	if not landing.is_finite():
		_add("scala che non porta a niente", piece["piece"], head, "nessun piano in cima")
		return
	_add(
		"scala che non si sale",
		piece["piece"],
		foot,
		"porta a %.1f m ma è solo disegnata" % landing.y
	)


## Where Wren stands after the last rung, going on along `way`; INF when there is no room.
func _landing(head: Vector3, way: Vector3) -> Vector3:
	var side := way.cross(Vector3.UP)
	for far in LANDINGS:
		for aside in ASIDE:
			var from := head + way * far + side * aside + Vector3.UP * HEAD_UNDER
			var hit := _ray(from, from + Vector3.DOWN * (HEAD_OVER + HEAD_UNDER), WORLD | DRAWN)
			if not hit or hit["normal"].y < 0.7:
				continue
			if _room_at(hit["position"]):
				return hit["position"]
	return Vector3.INF


## Where the jump off a ladder ends there is a solid floor, and room for Wren.
func _stands_at(exit: Vector3) -> bool:
	var hit := _ray(exit + Vector3.UP * 0.3, exit + Vector3.DOWN * 0.4, WORLD)
	return not hit.is_empty() and _room_at(hit["position"])


func _room_at(feet: Vector3) -> bool:
	var capsule := CapsuleShape3D.new()
	capsule.radius = BODY_RADIUS
	capsule.height = BODY_HEIGHT - 0.2
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = capsule
	query.collision_mask = WORLD
	query.transform.origin = feet + Vector3.UP * (0.25 + capsule.height * 0.5)
	return _space.intersect_shape(query, 1).is_empty()


# --- doors


func _check_doors(piece: Dictionary, own: int) -> void:
	var place: Transform3D = piece["at"]
	for door: Dictionary in piece["doors"]:
		if door.has("slope"):
			continue  # the leaves of a hatch: the way in is listed on its own
		var frame := Basis(Vector3.UP, deg_to_rad(float(door["yaw"])))
		var middle := _vector(door["at"]) + frame.x * float(door["width"]) * 0.5
		var out := (place.basis * frame.z).normalized()
		var across := (place.basis * frame.x).normalized()
		_check_door(piece["piece"], place * middle, out, across, own)


func _check_door(piece: String, sill: Vector3, out: Vector3, across: Vector3, own: int) -> void:
	var things := {}
	var columns := {}
	for aside in DOOR_SIDES:
		for tall in DOOR_HEIGHTS:
			var near := sill + across * aside + Vector3.UP * tall + out * DOOR_FROM
			var far := near + out * (DOOR_TO - DOOR_FROM)
			for ends: Array in [[near, far], [far, near]]:
				var hit := _ray(ends[0], ends[1], DRAWN | WORLD)
				if not hit or _is_edge(hit["position"], sill, out):
					continue
				var body: Object = hit["collider"]
				var whose := int(body.get_meta(&"piece", -1))
				var label := "terreno o altro (%s)" % body.name
				if whose >= 0:
					label = "sé stesso" if whose == own else String(pieces[whose]["piece"])
				elif body.has_meta(&"floor"):
					label = String(body.get_meta(&"floor"))
				if not things.has(label):
					things[label] = [hit["position"], tall, tall]
				things[label][1] = minf(things[label][1], tall)
				things[label][2] = maxf(things[label][2], tall)
				columns[aside] = true
	# One strip at the side is the jamb, or a post Wren passes without touching.
	if (
		columns.size() < 2
		and not columns.keys().any(func(at: float) -> bool: return absf(at) < 0.2)
	):
		return
	var words := PackedStringArray()
	for label: String in things:
		var seen: Array = things[label]
		var local: Vector3 = seen[0] - sill
		words.append(
			(
				"%s a %.2f m di lato e %.2f m fuori, alto %.2f-%.2f"
				% [label, local.dot(across), local.dot(out), seen[1], seen[2]]
			)
		)
	_add(
		"porta ostacolata",
		piece,
		sill,
		"%d fasce su %d: %s" % [columns.size(), DOOR_SIDES.size(), "; ".join(words)]
	)


## The railing of a balcony, or what hangs from it: past it there is only air. The head of the
## ladder that leads to the door is the way in, not an obstacle.
func _is_edge(at: Vector3, sill: Vector3, out: Vector3) -> bool:
	for node in _world.get_tree().get_nodes_in_group(KitLadder.GROUP):
		var top := (node as KitLadder).top
		if absf(top.y - sill.y) < 0.6 and Vector2(top.x - at.x, top.z - at.z).length() < 0.6:
			return true
	if (at - sill).dot(out) < EDGE_FROM:
		return false
	var past := Vector3(at.x, sill.y + 0.4, at.z) + out * EDGE_PAST
	return _floor_under(past) < sill.y - EDGE_DROP


# --- bases


func _check_base(piece: Dictionary) -> void:
	var place: Transform3D = piece["at"]
	var base := _base_of(piece["piece"])
	var hanging := 0
	var most := 0.0
	for point in base:
		var at := place * point
		var air := at.y - _floor_under(at + Vector3.DOWN * 0.02, WORLD)
		if air > BASE_AIR and not _over_water(at):
			hanging += 1
			most = maxf(most, air)
	if base.is_empty() or hanging < base.size() * BASE_SHARE:
		return
	_add(
		"edificio sospeso",
		piece["piece"],
		place.origin,
		"%d%% della base non poggia, fino a %.1f m" % [100 * hanging / base.size(), most]
	)


## The lowest point of a building in each cell of its base; empty for what is no building.
func _base_of(piece: String) -> PackedVector3Array:
	if _bases.has(piece):
		return _bases[piece]
	_bases[piece] = PackedVector3Array()
	var faces := hard_faces(piece)
	if faces.is_empty():
		return _bases[piece]
	var box := AABB(faces[0], Vector3.ZERO)
	for point in faces:
		box = box.expand(point)
	if box.size.y < HOUSE_TALL or minf(box.size.x, box.size.z) < HOUSE_WIDE:
		return _bases[piece]
	var lowest: Dictionary[Vector2i, Vector3] = {}
	for point in faces:
		if point.y > box.position.y + BASE_THICK:
			continue
		var cell := Vector2i((Vector2(point.x, point.z) / BASE_CELL).floor())
		if not lowest.has(cell) or point.y < lowest[cell].y:
			lowest[cell] = point
	_bases[piece] = PackedVector3Array(lowest.values())
	return _bases[piece]


## Boats and houses on piles: under them there is water, not air.
func _over_water(at: Vector3) -> bool:
	var layout: StillmereLayout = _world.get("layout")
	if layout == null or not layout.has_water():
		return false
	return (
		float(_world.height_at(at.x, at.z)) < layout.water_level()
		and at.y < layout.water_level() + BASE_AIR
	)


# --- floors


## Puts the solid pieces of the land far over it, one by one, as they are drawn and as they stop
## a body: wait two physics frames after it, then call `check_floors`.
func stage_floors() -> void:
	for piece in pieces:
		if not piece["solid"] or _stages.has(piece["piece"]):
			continue
		_stages[piece["piece"]] = STAGE + Vector3.RIGHT * STAGE_STEP * _stages.size()
		_stage(piece["piece"], _stages[piece["piece"]])


## Floors drawn on a piece where Wren can walk to and that carry nobody.
func check_floors() -> Array[Dictionary]:
	for piece in _stages:
		_check_floor(piece, _stages[piece])
	return findings


func _stage(piece: String, at: Vector3) -> void:
	_body(hard_faces(piece), Transform3D(Basis.IDENTITY, at), DRAWN)
	var body := StaticBody3D.new()
	body.collision_layer = SOLID
	body.position = at
	for pair: Array in KitLibrary.shapes(piece):
		var part := CollisionShape3D.new()
		part.shape = pair[0]
		part.transform = pair[1]
		body.add_child(part)
	KitExtras.add(body, piece)
	_holder.add_child(body)


func _check_floor(piece: String, at: Vector3) -> void:
	_space = _world.get_world_3d().direct_space_state
	var faces := hard_faces(piece)
	if faces.is_empty():
		return
	var box := AABB(faces[0], Vector3.ZERO)
	for point in faces:
		box = box.expand(point)
	var bare: Dictionary[Vector3i, Vector3] = {}
	for cell: Vector3 in _reached(_standing(box, at), _ways_up(piece)):
		if not _carries(at + cell) and not _closed(at + cell):
			bare[Vector3i((cell / Vector3(FLOOR_CELL, 0.2, FLOOR_CELL)).floor())] = cell
	for group in _groups(bare):
		if group.size() < FLOOR_LEAST:
			continue
		var area := AABB(group[0], Vector3.ZERO)
		for point: Vector3 in group:
			area = area.expand(point)
		var middle := area.get_center()
		if minf(area.size.x, area.size.z) < FLOOR_WIDE or middle.y < FLOOR_HIGH:
			continue
		_add(
			"pavimento che non regge",
			piece,
			middle,
			(
				"%.1f m² a %.2f m, %.1f × %.1f m"
				% [group.size() * FLOOR_CELL * FLOOR_CELL, middle.y, area.size.x, area.size.z]
			),
		)


## Points of a piece, one a cell and floor, where the drawing gives Wren a place to stand.
func _standing(box: AABB, at: Vector3) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for i in ceili(box.size.x / FLOOR_CELL):
		for j in ceili(box.size.z / FLOOR_CELL):
			var x := box.position.x + (i + 0.5) * FLOOR_CELL
			var z := box.position.z + (j + 0.5) * FLOOR_CELL
			var y := box.end.y + 0.1
			for depth in 12:
				var hit := _ray(at + Vector3(x, y, z), at + Vector3(x, FLOOR_LOW, z), DRAWN)
				if not hit:
					break
				var seen: Vector3 = hit["position"]
				y = seen.y - at.y - 0.06
				if absf(hit["normal"].y) < 0.75:
					continue
				if not _ray(seen + Vector3.UP * 0.1, seen + Vector3.UP * BODY_HEIGHT, DRAWN):
					out.append(seen - at)
	return out


## Where Wren gets on a piece without climbing its walls: its doors and the top of its ladders.
func _ways_up(piece: String) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for spec: Dictionary in KitExtras.data().get(piece, {}).get("ladders", []):
		out.append(KitExtras.to_godot([spec["exit"][0], spec["exit"][1], spec["deck"]]))
	for one in pieces:
		if one["piece"] != piece:
			continue
		for door: Dictionary in one["doors"]:
			var frame := Basis(Vector3.UP, deg_to_rad(float(door["yaw"])))
			out.append(_vector(door["at"]) + frame.x * float(door["width"]) * 0.5 + frame.z * 0.5)
		break
	return out


## The cells Wren walks to, step by step, from the ground or from one of `ways`.
func _reached(cells: Array[Vector3], ways: Array[Vector3]) -> Array[Vector3]:
	var columns: Dictionary[Vector2i, PackedVector3Array] = {}
	var queue: Array[Vector3] = []
	var seen: Dictionary[Vector3, bool] = {}
	for cell in cells:
		var key := Vector2i((Vector2(cell.x, cell.z) / FLOOR_CELL).floor())
		columns.get_or_add(key, PackedVector3Array())
		columns[key].append(cell)
		var by_way := ways.any(
			func(w: Vector3) -> bool:
				return (
					absf(w.y - cell.y) < 0.35 and Vector2(w.x - cell.x, w.z - cell.z).length() < 0.5
				)
		)
		if cell.y < FLOOR_LOW * 2.0 or by_way:
			queue.append(cell)
			seen[cell] = true
	var out: Array[Vector3] = []
	while not queue.is_empty():
		var here: Vector3 = queue.pop_back()
		out.append(here)
		var key := Vector2i((Vector2(here.x, here.z) / FLOOR_CELL).floor())
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			for next in columns.get(key + step, PackedVector3Array()):
				if not seen.has(next) and absf(next.y - here.y) < FLOOR_STEP:
					seen[next] = true
					queue.append(next)
	return out


## Inside a solid wall or block: nobody gets there, whatever is drawn in it.
func _closed(at: Vector3) -> bool:
	var query := PhysicsPointQueryParameters3D.new()
	query.collision_mask = SOLID
	query.position = at + Vector3.UP * 0.7
	if not _space.intersect_point(query, 1).is_empty():
		return true
	# Walls all around: the inside of a house whose rooms are a scene of their own.
	for turn in 8:
		var way := Vector3.RIGHT.rotated(Vector3.UP, TAU * turn / 8.0) * 12.0
		if not _ray(query.position, query.position + way, SOLID):
			return false
	return true


func _carries(at: Vector3) -> bool:
	return not _ray(at + Vector3.UP * 0.6, at + Vector3.DOWN * FLOOR_NEAR, SOLID).is_empty()


## Cells that touch, at heights a step apart at most.
func _groups(cells: Dictionary[Vector3i, Vector3]) -> Array[Array]:
	var out: Array[Array] = []
	var left := cells.duplicate()
	while not left.is_empty():
		var first: Vector3i = left.keys()[0]
		var queue: Array[Vector3i] = [first]
		var group := [left[first]]
		left.erase(first)
		while not queue.is_empty():
			var here: Vector3i = queue.pop_back()
			for dx in [-1, 0, 1]:
				for dy in [-1, 0, 1]:
					for dz in [-1, 0, 1]:
						var next := here + Vector3i(dx, dy, dz)
						if left.has(next):
							group.append(left[next])
							left.erase(next)
							queue.append(next)
		out.append(group)
	return out


static func _vector(list: Array) -> Vector3:
	return Vector3(float(list[0]), float(list[1]), float(list[2]))
