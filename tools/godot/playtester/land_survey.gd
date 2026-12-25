## What can be checked without walking: things with no collision, things that pop out of view,
## surfaces without a material, broken places. One line for each kind of piece, not for each copy.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")
const Track := preload("res://tools/godot/playtester/track.gd")

## Heights over the ground where a body meets a thing (m).
const HEIGHTS: Array[float] = [0.5, 0.9, 1.3]
const DIRECTIONS := 8
## Of a tree only the trunk stops anybody: points this near to its axis (m).
const TREE_HEIGHT := 5.0
const TRUNK_REACH := 1.0
## Lower or thinner than this it is a small prop: a minor matter (m).
const SMALL_HEIGHT := 1.0
const SMALL_WIDTH := 0.6
## The check of a point starts this far outside it and goes this deep, as wide as a body (m).
const RUN_UP := 0.9
const DEPTH := 1.0
const BODY := 0.25
## Share of the ways to the middle that are stopped when a thing has a solid core.
const CORE := 0.75
## The middle is tried this high over the ground: the collider of a stump is low (m).
const CORE_HEIGHT := 0.35
## Share of the visible points without a collider that makes a thing hollow.
const HOLLOW := 0.7
## A piece is near a path under this distance: the player will meet it (m).
const NEAR_PATH := 12.0
## Height on a 1080 lines screen from which a thing that vanishes at once is noticed.
const POP_PIXELS := 40.0
const VIEW_DEGREES := 70.0
const EXAMPLES := 6

var _world: StillmereWorld
var _book: FindingBook
var _index: VisualIndex
var _tracks: Array


func _init(world: StillmereWorld, book: FindingBook, index: VisualIndex, tracks: Array) -> void:
	_world = world
	_book = book
	_index = index
	_tracks = tracks


func run() -> void:
	_check_solids()
	_check_vanishing()
	_check_materials()
	_check_places()


## Things to bump into that Wren walks through. The colliders of the kits are shells of triangles,
## and a shape inside a shell touches nothing: the check comes from outside, as a body does.
func _check_solids() -> void:
	var wanted := _walked_through()
	var pieces: Dictionary[String, Dictionary] = {}
	for thing in _index.things:
		var piece_name := VisualIndex.name_of(thing)
		if VisualIndex.is_soft(thing) or wanted.has(piece_name) or _is_find(thing.node):
			continue
		var seen := _points_of(thing)
		if seen.size() < 4:
			continue
		var hollow := 0
		for point: Array in seen:
			hollow += 0 if _is_stopped(point[0], point[1]) else 1
		var piece: Dictionary = pieces.get_or_add(
			piece_name, {"copies": 0, "hollow": [], "size": Vector3.ZERO}
		)
		piece["copies"] += 1
		if hollow >= seen.size() * HOLLOW and not _has_core(thing):
			(piece["hollow"] as Array).append(seen[0][0])
			if thing.box.size.length() > (piece["size"] as Vector3).length():
				piece["size"] = thing.box.size
	for piece_name in pieces:
		var piece := pieces[piece_name]
		var places: Array = piece["hollow"]
		if places.is_empty():
			continue
		places.sort_custom(func(a: Vector3, b: Vector3) -> bool: return _to_path(a) < _to_path(b))
		var near := _to_path(places[0])
		var size: Vector3 = piece["size"]
		# The land leaves roots without a collider on purpose: worth a line, not an alarm.
		var root := piece_name.contains("root")
		var big := not root and size.y >= SMALL_HEIGHT and maxf(size.x, size.z) >= SMALL_WIDTH
		_book.add(
			"senza collisione",
			FindingBook.Severity.MEDIUM if near < NEAR_PATH and big else FindingBook.Severity.MINOR,
			places[0],
			piece_name,
			(
				(
					"Wren attraversa «%s» (%.1f × %.1f × %.1f m): %d copie su %d, la più vicina a "
					+ "%.0f m da un sentiero."
				)
				% [piece_name, size.x, size.y, size.z, places.size(), piece["copies"], near]
			),
			{"posti": _examples(places)}
		)


## True when a body that comes from `out` toward `point` is stopped before it is well inside.
func _is_stopped(point: Vector3, out: Vector3) -> bool:
	var side := out.cross(Vector3.UP) * BODY
	for shift: Vector3 in [Vector3.ZERO, side, -side]:
		if _blocked(point + shift + out * RUN_UP, point + shift - out * DEPTH):
			return true
	return false


## True when something solid stands in the middle of the thing, even if it is thinner than what is
## drawn: the trunk among the roots, the log under its branches.
func _has_core(thing: VisualIndex.Thing) -> bool:
	var middle := thing.box.get_center()
	var reach := Vector2(thing.box.size.x, thing.box.size.z).length() * 0.5
	if _is_tree(thing):
		middle = thing.place.origin
		reach = TRUNK_REACH
	middle.y = _world.height_at(middle.x, middle.z) + CORE_HEIGHT
	var stopped := 0
	for i in DIRECTIONS:
		var out := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / DIRECTIONS)
		stopped += 1 if _blocked(middle + out * (reach + 0.5), middle) else 0
	return stopped >= DIRECTIONS * CORE


## Something solid between two points, the ground left out.
func _blocked(from: Vector3, to: Vector3) -> bool:
	var layers := StillmereWorld.LAYER_WORLD | StillmereWorld.LAYER_CREATURE_BODY
	var ray := PhysicsRayQueryParameters3D.create(from, to, layers)
	ray.hit_from_inside = true
	for i in 3:
		var hit := _world.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty():
			return false
		var body := hit["collider"] as Node
		if body != null and body != _world.terrain and not _world.terrain.is_ancestor_of(body):
			return true
		ray.exclude += [hit["rid"]]
	return false


## The pieces that the land itself lists as having no collider, on purpose.
func _walked_through() -> Dictionary[String, bool]:
	var out: Dictionary[String, bool] = {}
	var placer := _world.get(&"objects") as ObjectPlacer
	if placer == null:
		return out
	for kind: String in placer._kinds:
		var info: Dictionary = placer._kinds[kind]
		if String(info.get("collide", "")) != "none":
			continue
		out[kind] = true
		out[str(info.get("kit", kind))] = true
		var tree: Variant = info.get("tree")
		if tree is Dictionary:
			var models: Variant = tree.get("model", kind)
			for model: String in models if models is Array else [models]:
				out[model.get_file()] = true
	return out


## A weapon or a pack to pick up is small on purpose and stops nobody.
static func _is_find(node: Node) -> bool:
	var at := node
	while at != null:
		if at is WeaponSpot:
			return true
		at = at.get_parent()
	return false


func _is_tree(thing: VisualIndex.Thing) -> bool:
	return thing.box.size.y > TREE_HEIGHT and VisualIndex.tree_of(thing.mesh) != ""


## Points of the thing seen from outside at the height of a body, on dry reachable ground, each
## with the way it was seen from.
func _points_of(thing: VisualIndex.Thing) -> Array[Array]:
	var out: Array[Array] = []
	var centre := thing.box.get_center()
	var reach := Vector2(thing.box.size.x, thing.box.size.z).length() * 0.5 + 0.5
	# A bridge or a cliff is not one thing to bump into.
	if reach > 14.0:
		return out
	if _is_tree(thing):
		centre = thing.place.origin
		reach = TRUNK_REACH
	var ground := _world.height_at(centre.x, centre.z)
	if is_nan(ground) or thing.box.position.y > ground + 1.0:
		return out
	for i in DIRECTIONS:
		var way := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / DIRECTIONS)
		# As high as somebody who comes from that side: a wall that holds a terrace is met from below.
		var foot := _world.height_at(centre.x + way.x * reach, centre.z + way.z * reach)
		if is_nan(foot):
			continue
		for height in HEIGHTS:
			var middle := Vector3(centre.x, foot + height, centre.z)
			var found := _index.hit(thing, middle + way * reach, middle)
			if found.is_empty() or not found["front"]:
				continue
			var point: Vector3 = found["position"]
			var over := point.y - _world.height_at(point.x, point.z)
			if over > 0.4 and over < 1.7 and point.y > _world.layout.water_level() + 0.2:
				out.append([point, way])
	return out


## Things that disappear at once while they still are big on the screen.
func _check_vanishing() -> void:
	var softener: DrawDistance = null
	for node in _world.get_children():
		if node is DrawDistance:
			softener = node
	if softener == null:
		return
	var starts := _level_starts()
	var pieces: Dictionary[String, Dictionary] = {}
	for thing in _index.things:
		var node := thing.node
		var end := node.visibility_range_end
		if (
			end <= 0.0
			or node.has_meta(DrawDistance.DONE)
			or node.visibility_range_fade_mode != GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
			or softener._is_level_switch(node, end)
			or (starts.get(VisualIndex.name_of(thing), []) as Array).has(snappedf(end, 0.1))
		):
			continue
		var pixels := thing.box.size.y / (2.0 * end * tan(deg_to_rad(VIEW_DEGREES * 0.5))) * 1080.0
		if pixels < POP_PIXELS:
			continue
		var key := VisualIndex.name_of(thing)
		var piece: Dictionary = pieces.get_or_add(key, {"pixels": 0.0, "end": end, "places": []})
		piece["pixels"] = maxf(piece["pixels"], pixels)
		(piece["places"] as Array).append(thing.box.get_center())
	for key in pieces:
		var piece := pieces[key]
		(
			_book
			. add(
				"pop-in",
				FindingBook.Severity.MEDIUM,
				piece["places"][0],
				key,
				(
					(
						"«%s» compare e sparisce di colpo a %.0f m, quando a schermo è ancora alto %.0f "
						+ "punti su 1080 (%d copie)."
					)
					% [key, piece["end"], piece["pixels"], piece["places"].size()]
				),
				{"posti": _examples(piece["places"])}
			)
		)


## The distances where the farther levels of each piece begin, by the name of the near one.
func _level_starts() -> Dictionary[String, Array]:
	var levels := RegEx.create_from_string("_LOD\\d+$")
	var out: Dictionary[String, Array] = {}
	for found in _world.find_children("*", "MeshInstance3D", true, false):
		var node := found as MeshInstance3D
		if node.mesh == null or node.visibility_range_begin <= 0.0:
			continue
		var file := node.mesh.resource_path.get_slice("::", 0).get_file().get_basename()
		var from: Array = out.get_or_add(levels.sub(file, ""), [])
		from.append(snappedf(node.visibility_range_begin, 0.1))
	return out


## Surfaces drawn with nothing: the engine shows them plain white.
func _check_materials() -> void:
	var seen: Dictionary[Mesh, bool] = {}
	for thing in _index.things:
		if seen.has(thing.mesh):
			continue
		seen[thing.mesh] = true
		for surface in thing.mesh.get_surface_count():
			var material := VisualIndex.material_of(thing.node, thing.mesh, surface)
			var problem := ""
			if material == null:
				problem = "nessun materiale"
			elif material is ShaderMaterial and (material as ShaderMaterial).shader == null:
				problem = "uno shader che manca"
			if problem == "":
				continue
			var key := VisualIndex.name_of(thing)
			_book.add(
				"materiale mancante",
				FindingBook.Severity.SERIOUS,
				thing.box.get_center(),
				key,
				"«%s» ha %s sulla superficie %d: si vede bianco." % [key, problem, surface],
				{},
				true
			)


## Nodes with a place that is not a number, or squashed flat.
func _check_places() -> void:
	for found in _world.find_children("*", "Node3D", true, false):
		var node := found as Node3D
		if node.global_transform.is_finite():
			continue
		var where := String(_world.get_path_to(node))
		_book.add(
			"posizione rotta",
			FindingBook.Severity.SERIOUS,
			Vector3.ZERO,
			where,
			"Il nodo %s ha una posizione che non è un numero." % where
		)


func _to_path(at: Vector3) -> float:
	var gap := INF
	for track: Track in _tracks:
		gap = minf(gap, track.distance_to(Vector2(at.x, at.z)))
	return gap


func _examples(places: Array) -> Array:
	return places.slice(0, EXAMPLES).map(
		func(at: Vector3) -> Array:
			return [snappedf(at.x, 0.1), snappedf(at.y, 0.1), snappedf(at.z, 0.1)]
	)
