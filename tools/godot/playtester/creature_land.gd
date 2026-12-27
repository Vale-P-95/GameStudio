## The creatures of an open land, where the land puts them: on the ground, out of walls and deep
## water, within reach of a path, and still there after a minute. A land that only has a coloured
## box where a creature should be is said once.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const Figure := preload("res://tools/godot/playtester/creature_figure.gd")

const Anatomy := preload("res://tools/godot/playtester/creature_anatomy.gd")
const SHEETS := "res://design/bestiary/schede-dettaglio/%s.md"
const BESTIARY := "res://design/bestiary/bestiario.md"
## Words with which a sheet says that its creature is already in the game.
const IN_GAME: Array[String] = ["**In gioco (", "come nel gioco*", "Incontro in gioco:"]
## First words of the headings whose creature has another name in the land.
const NODE_NAMES: Dictionary[String, String] = {"fate": "FairyRing", "homo": "WildMan"}
const WATER_FOLK: Array[String] = ["tarantasio", "kappa"]
const LAYER_WORLD := 1
const TICKS := 60
## Seconds each creature is watched, metres it may stray, height over the ground, a fall, and
## the water that is deep for who does not live in it.
const WATCH_SECONDS := 60.0
const STRAY := 3.0
const OFF_GROUND := 0.4
const DROPPED := 1.5
const DEEP := 1.2
## The search of a way to a creature: side of a cell, highest step, reach from the end (m).
const CELL := 2.0
const CLIMB := 2.2
const NEAR := 5.0
const MOST_CELLS := 60000

var _tree: SceneTree
var _book: FindingBook


func _init(tree: SceneTree, book: FindingBook) -> void:
	_tree = tree
	_book = book


## Looks at every creature of `world` where it is, one minute of play each, with nobody near.
func run(world: StillmereWorld) -> Dictionary:
	var land := world.scene_file_path.get_file().trim_suffix("_world.tscn")
	var out := {"land": land, "creatures": {}, "placeholders": []}
	_list_boxes(land, out)
	_check_promised(world, land, out)
	for body in _dwellers(world):
		_check_dweller(world, body, out)
	var wren := world.player as Player
	var spawned := _tree.get_nodes_in_group(&"creature_spawn").filter(
		func(n: Node) -> bool: return n is Creature and world.is_ancestor_of(n)
	)
	if wren == null or spawned.is_empty():
		return out
	# Nobody sees Wren, and she sets nothing off: she only holds the ground solid around her.
	var kept := [wren.global_transform, wren.process_mode, wren.collision_layer]
	wren.remove_from_group(&"player")
	wren.process_mode = Node.PROCESS_MODE_DISABLED
	wren.collision_layer = 0
	for creature: Creature in spawned:
		wren.global_position = creature.global_position + Vector3(0.0, 12.0, 0.0)
		await _ticks(30)
		await _check_spawned(world, creature, out)
	wren.global_transform = kept[0]
	wren.process_mode = kept[1]
	wren.collision_layer = kept[2]
	wren.add_to_group(&"player")
	await _ticks(10)
	return out


func _list_boxes(land: String, out: Dictionary) -> void:
	var names := PackedStringArray()
	var first := Vector3.ZERO
	for node in _tree.get_nodes_in_group(&"creature_placeholder"):
		if names.is_empty():
			first = (node as Node3D).global_position
		var at := (node as Node3D).global_position
		names.append("%s (%d, %d)" % [node.get_meta("creature_id", node.name), at.x, at.z])
	out["placeholders"] = Array(names)
	if not names.is_empty():
		_book.add(
			"creatura segnaposto",
			FindingBook.Severity.MEDIUM,
			first,
			land,
			(
				"Al posto di %d creature c'è una scatola colorata: %s."
				% [names.size(), ", ".join(names)]
			),
			_view(first),
			true
		)


## Creatures that their own sheet says are in the game, and that the land does not have.
func _check_promised(world: StillmereWorld, land: String, out: Dictionary) -> void:
	var sheet := FileAccess.get_file_as_string(SHEETS % land.replace("_", "-"))
	var there := _promised(sheet, false)
	var elsewhere := _promised(FileAccess.get_file_as_string(BESTIARY), true)
	var missing := PackedStringArray()
	for creature in there:
		if not (there[creature] or elsewhere.get(creature, false)):
			continue
		var wanted: String = NODE_NAMES.get(creature, creature.to_pascal_case())
		if world.find_child("*%s*" % wanted, true, false) == null and not _is_spawned(creature):
			missing.append(creature)
	out["promised"] = there.keys().filter(
		func(c: String) -> bool: return there[c] or elsewhere.get(c, false)
	)
	if not missing.is_empty():
		_book.add(
			"creatura mancante",
			FindingBook.Severity.MEDIUM,
			Vector3.ZERO,
			land,
			(
				"La scheda dice che sono nel gioco, ma nella terra non ci sono: %s."
				% ", ".join(missing)
			),
			{},
			true
		)


## First word of every "### Name" of a document, in plain letters: true when it is in the game.
static func _promised(text: String, only_marked: bool) -> Dictionary[String, bool]:
	var out: Dictionary[String, bool] = {}
	var creature := ""
	for line in text.split("\n"):
		if line.begins_with("## "):
			creature = ""
		elif line.begins_with("### "):
			creature = line.trim_prefix("### ").get_slice(" ", 0).to_lower().replace("ḫ", "h")
			if not only_marked:
				out[creature] = false
		elif creature != "" and IN_GAME.any(func(mark: String) -> bool: return line.contains(mark)):
			out[creature] = true
	return out


func _is_spawned(creature: String) -> bool:
	return _tree.get_nodes_in_group(&"creature_spawn").any(
		func(n: Node) -> bool: return String(n.get_meta("creature_id", "")) == creature
	)


## Those who do not fight, when they can be seen now.
static func _dwellers(world: StillmereWorld) -> Array[Node3D]:
	var out: Array[Node3D] = []
	for type: String in ["WildMan", "Leshy", "LittleDweller", "Squonk"]:
		for node in world.find_children("*", type, true, false):
			var body := node as Node3D
			if body is Squonk:
				body = (body as Squonk).body
			if body.is_visible_in_tree():
				out.append(body)
	return out


func _check_dweller(world: StillmereWorld, body: Node3D, out: Dictionary) -> void:
	var at := body.global_position
	var ground := world.height_at(at.x, at.z)
	var id := String(body.name)
	out["creatures"][id] = {"at": Anatomy.numbers(AABB(at, Vector3.ZERO))[0]}
	if at.y < ground - OFF_GROUND:
		_misplaced(
			id, at, FindingBook.Severity.SERIOUS, "è sotto il terreno di %.1f m." % (ground - at.y)
		)
	elif at.y - _floor(world, at, []) > OFF_GROUND * 2.0:
		_misplaced(
			id, at, FindingBook.Severity.MEDIUM, "è sospesa a %.1f m da terra." % (at.y - ground)
		)


func _check_spawned(world: StillmereWorld, creature: Creature, out: Dictionary) -> void:
	var id := String(creature.get_meta("creature_id", creature.name))
	var at := creature.global_position
	var skip: Array[RID] = [creature.get_rid()]
	var above := at.y - _floor(world, at, skip)
	var depth := world.layout.water_level() - world.height_at(at.x, at.z)
	var perched := creature is Sasabonsam
	var fact := {
		"at": Anatomy.numbers(AABB(at, Vector3.ZERO))[0],
		"above_ground": snappedf(above, 0.01),
		"water_depth": snappedf(maxf(depth, 0.0), 0.1),
	}
	out["creatures"][id] = fact
	if at.y < world.height_at(at.x, at.z) - OFF_GROUND:
		_misplaced(
			id,
			at,
			FindingBook.Severity.CRITICAL,
			"è sotto il terreno di %.1f m." % (world.height_at(at.x, at.z) - at.y)
		)
	elif (
		perched
		and ((creature as Sasabonsam).bough == null or absf(above - Sasabonsam.PERCH_HEIGHT) > 3.0)
	):
		_misplaced(id, at, FindingBook.Severity.SERIOUS, "non è seduta sul suo ramo.")
	elif not perched and not WATER_FOLK.has(id) and above > OFF_GROUND:
		_misplaced(id, at, FindingBook.Severity.MEDIUM, "è sospesa a %.1f m da terra." % above)
	if depth > DEEP and not WATER_FOLK.has(id):
		_misplaced(id, at, FindingBook.Severity.SERIOUS, "è nell'acqua profonda %.1f m." % depth)
	var inside := _inside_of(world, creature)
	fact["inside"] = inside
	if inside != "" and not perched:
		_misplaced(
			id, at, FindingBook.Severity.SERIOUS, "il suo corpo è dentro un oggetto: %s." % inside
		)
	fact["way"] = _find_way(world, at, Figure.front(creature))
	if not fact["way"]:
		_misplaced(
			id, at, FindingBook.Severity.SERIOUS, "da nessun sentiero c'è una strada per arrivarci."
		)
	await _watch(world, creature, id, fact)


## A minute with nobody around: it stays near its place and on the ground.
func _watch(world: StillmereWorld, creature: Creature, id: String, fact: Dictionary) -> void:
	var from := creature.global_position
	var strayed := 0.0
	var lowest := 0.0
	for tick in int(WATCH_SECONDS * TICKS):
		await _tree.physics_frame
		var at := creature.global_position
		if not at.is_finite():
			strayed = INF
			break
		strayed = maxf(strayed, Vector2(at.x - from.x, at.z - from.z).length())
		lowest = minf(lowest, at.y - from.y)
	var allowed := STRAY
	for point in creature.patrol_points:
		allowed = maxf(allowed, STRAY + point.global_position.distance_to(creature.home))
	fact["strayed_m"] = snappedf(strayed, 0.1)
	fact["dropped_m"] = snappedf(-lowest, 0.1)
	var now := creature.global_position
	if strayed > allowed:
		_misplaced(
			id,
			from,
			FindingBook.Severity.MEDIUM,
			"con nessuno vicino in un minuto si allontana di %.0f m dal suo posto." % strayed
		)
	if now.y < world.height_at(now.x, now.z) - DROPPED:
		_misplaced(id, from, FindingBook.Severity.CRITICAL, "cade sotto il terreno.")
	elif -lowest > DROPPED and not WATER_FOLK.has(id):
		_misplaced(
			id, from, FindingBook.Severity.SERIOUS, "è nata sospesa e cade di %.1f m." % -lowest
		)


func _misplaced(id: String, at: Vector3, severity: int, text: String) -> void:
	_book.add(
		"creatura fuori posto",
		severity as FindingBook.Severity,
		at,
		"%s: %s" % [id, text.left(16)],
		"%s %s" % [id, text],
		_view(at)
	)


static func _view(at: Vector3) -> Dictionary:
	var eye := at + Vector3(5.0, 3.0, 7.0)
	return {"photo_from": [eye.x, eye.y, eye.z], "photo_at": [at.x, at.y + 1.0, at.z]}


## Height of what a body at `at` stands on: the land, or a deck over it.
static func _floor(world: StillmereWorld, at: Vector3, skip: Array[RID]) -> float:
	var ground := world.height_at(at.x, at.z)
	var query := PhysicsRayQueryParameters3D.create(
		at + Vector3.UP * 1.0, at + Vector3.DOWN * 40.0, LAYER_WORLD, skip
	)
	var hit := world.get_world_3d().direct_space_state.intersect_ray(query)
	return ground if hit.is_empty() else maxf(ground, (hit["position"] as Vector3).y)


## Name of the solid thing in the middle or in the ends of its body; empty if there is none.
## Looked for where the land put it: the physics may have pushed it out by now.
static func _inside_of(world: StillmereWorld, creature: Creature) -> String:
	var ball := SphereShape3D.new()
	var back := creature.home - creature.global_position
	for holder: CollisionShape3D in creature.find_children("*", "CollisionShape3D", false, false):
		if holder.shape == null:
			continue
		var box := holder.shape.get_debug_mesh().get_aabb()
		ball.radius = minf(box.size.x, minf(box.size.y, box.size.z)) * 0.3
		var along := box.size.max_axis_index()
		# Of a tall body not the legs: a low bar or a deck under its feet is its floor.
		var low := -0.2 if along == Vector3.AXIS_Y else -0.6
		for side: float in [low, 0.0, 0.6]:
			var spot := box.get_center()
			spot[along] += box.size[along] * 0.5 * side
			var met := _solid_at(
				world, ball, back + holder.global_transform * spot, [creature.get_rid()]
			)
			if met != "":
				return met
	return ""


static func _solid_at(
	world: StillmereWorld, shape: Shape3D, at: Vector3, skip: Array[RID]
) -> String:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape
	query.transform = Transform3D(Basis.IDENTITY, at)
	query.collision_mask = LAYER_WORLD
	query.exclude = skip
	for hit in world.get_world_3d().direct_space_state.intersect_shape(query, 8):
		var thing := hit["collider"] as Node
		# The land is judged by its heights.
		if thing != null and thing != world.terrain and not world.terrain.is_ancestor_of(thing):
			return "%s/%s" % [thing.get_parent().name, thing.name]
	return ""


## True when a body can go from the nearest path to `goal` on foot or swimming: cells of the land
## without a wall in them and without a cliff between them. The hero's climbs are not tried.
static func _find_way(world: StillmereWorld, goal: Vector3, front: float) -> bool:
	var body := CapsuleShape3D.new()
	body.radius = 0.35
	body.height = 1.4
	var starts := {}
	for path in world.get_node("Paths").get_children():
		if path is Path3D:
			for point in (path as Path3D).curve.get_baked_points():
				starts[Vector2i((Vector2(point.x, point.z) / CELL).round())] = true
	var aim := Vector2(goal.x, goal.z)
	# From the creature outwards: it is near a path, and most of the land is not tried.
	var first := Vector2i((aim / CELL).round())
	var open: Array[Vector2i] = []
	var ring := ceili((front + NEAR) / CELL)
	for x in range(-ring, ring + 1):
		for y in range(-ring, ring + 1):
			if Vector2(x, y).length() <= ring:
				open.append(first + Vector2i(x, y))
	var known := {}
	for cell in open:
		known[cell] = true
	var next := 0
	while next < open.size() and next < MOST_CELLS:
		var cell := open[next]
		next += 1
		var here := world.height_at(cell.x * CELL, cell.y * CELL)
		var at := Vector3(cell.x * CELL, here + 1.3, cell.y * CELL)
		if not is_finite(here) or _solid_at(world, body, at, []) != "":
			continue
		if starts.has(cell):
			return true
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var to := cell + step
			if known.has(to):
				continue
			var there := world.height_at(to.x * CELL, to.y * CELL)
			if absf(there - here) <= CLIMB:
				known[to] = true
				open.append(to)
	return false


func _ticks(count: int) -> void:
	for i in count:
		await _tree.physics_frame
