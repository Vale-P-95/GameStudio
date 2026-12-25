## Every big enough thing that is drawn in a land, single meshes and copies of a MultiMesh alike,
## with its real triangles: answers "is there something to see here?" without a graphics card.
extends RefCounted

const CELL := 16.0
## Smaller things are stepped over or pushed through: nobody expects them to stop her (m).
const MIN_HEIGHT := 0.6
const MIN_WIDTH := 0.35
## Words in the name of a mesh, a node or a file that say Wren walks through it on purpose.
const SOFT_WORDS: Array[String] = [
	"grass",
	"fern",
	"reed",
	"leaf",
	"leaves",
	"bush",
	"flower",
	"herb",
	"moss",
	"ivy",
	"vine",
	"water",
	"fog",
	"mist",
	"smoke",
	"cloud",
	"ripple",
	"foam",
	"flame",
	"fire",
	"glow",
	"shaft",
	"cloth",
	"banner",
	"flag",
	"rope",
	"web",
	"ribbon",
	"shadow",
	"horizon",
	"sky",
	"card",
	"sedge",
	"cattail",
	"heather",
	"wheat",
	"crop",
	"shrub",
	"bracken",
	"nettle",
	"willow_strand",
	"fall",
	"stream",
	"spray",
	"ink",
	"light",
	"particles",
	"shoots",
	"loosestrife",
	"tall",
	"tussock",
	"cuckoo",
	"marigold",
	"lilies",
	"poppy",
	"daisy",
	"irises",
	"undergrowth",
	"wild_bank",
	"rice",
	"toadstool",
	"snow_drift",
	"laundry",
	"lavender",
	"barley",
	"plume",
	"daisies",
	"broom",
	"borgo_banks",
	"branches",
]
## Never soft, whatever grows on them: a mossy rock is a rock.
const HARD_WORDS: Array[String] = ["rock", "stone", "crag", "slab", "cliff"]
## The ink line around a thing is a second copy of it.
const INK_LINES: Array[String] = ["outline", "land_line"]


## One thing to see: node, mesh, place in the world, box in the world.
class Thing:
	var node: GeometryInstance3D
	var mesh: Mesh
	var place: Transform3D
	var box: AABB

	## False once the game has taken the thing away: a gate that opens, a pin of the boss.
	func is_here() -> bool:
		return is_instance_valid(node)


static var _cell_name := RegEx.create_from_string("(_-?\\d+){2}(?=$|_roots|_outline|_crags)")

static var _trees: Dictionary[Mesh, String] = {}

var things: Array[Thing] = []
## Copies whose place is not known (see `_places_of`).
var unseen := 0

var _cells: Dictionary[Vector2i, Array] = {}
var _solids: Dictionary[Mesh, TriangleMesh] = {}
var _faces: Dictionary[Mesh, PackedVector3Array] = {}


## Reads the land. What hangs under one of `skip` is left out (the player, the ground).
func build(root: Node, skip: Array[Node]) -> void:
	for found in root.find_children("*", "GeometryInstance3D", true, false):
		var node := found as GeometryInstance3D
		# A far level of detail stands where the near one does.
		if node.visibility_range_begin > 0.0 or not node.is_visible_in_tree():
			continue
		if node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		if skip.any(func(other: Node) -> bool: return other.is_ancestor_of(node)):
			continue
		if node is MeshInstance3D and (node as MeshInstance3D).mesh != null:
			_add(node, (node as MeshInstance3D).mesh, node.global_transform)
		elif node is MultiMeshInstance3D and (node as MultiMeshInstance3D).multimesh != null:
			var copies := (node as MultiMeshInstance3D).multimesh
			if copies.mesh == null or not _worth(copies.mesh, 3.0):
				continue
			for place in _places_of(node):
				_add(node, copies.mesh, node.global_transform * place)


## Where the copies stand, in the node. Without a renderer the engine forgets them, and only the
## plants that keep their own list (`spots`) can be checked; the others are counted in `unseen`.
func _places_of(node: MultiMeshInstance3D) -> Array[Transform3D]:
	var out: Array[Transform3D] = []
	var shown := node.multimesh.visible_instance_count
	if shown < 0:
		shown = node.multimesh.instance_count
	if node.has_meta("spots"):
		out.assign(node.get_meta("spots"))
	elif DisplayServer.get_name() == "headless":
		unseen += shown
	else:
		for i in shown:
			out.append(node.multimesh.get_instance_transform(i))
	return out


## True for a thing the player expects to walk through: plants, cloth, water, smoke.
static func is_soft(thing: Thing) -> bool:
	var words := "%s %s %s" % [name_of(thing), thing.node.name, thing.node.get_parent().name]
	words = words.to_snake_case().to_lower()
	if HARD_WORDS.any(func(word: String) -> bool: return words.contains(word)):
		return false
	return SOFT_WORDS.any(func(word: String) -> bool: return words.contains(word))


## The model of a tree of the library, or "" for any other mesh.
static func tree_of(mesh: Mesh) -> String:
	if not _trees.has(mesh):
		var key: Variant = TreeLibrary._meshes.find_key(mesh)
		_trees[mesh] = "" if key == null else String(key).get_slice("|", 0).get_file()
	return _trees[mesh]


## The name of the piece: its file, or the mesh, or the first node with a name of its own. The
## cell of a scattered plant is left out: "cut_stumps_-5_1" is one more "cut_stumps".
static func name_of(thing: Thing) -> String:
	var path := thing.mesh.resource_path.get_slice("::", 0)
	if path.get_extension() in ["glb", "gltf", "obj", "res", "tres", "mesh"]:
		return path.get_file().get_basename()
	if thing.node is MultiMeshInstance3D:
		return _cell_name.sub(String(thing.node.name), "")
	if tree_of(thing.mesh) != "":
		return tree_of(thing.mesh)
	if thing.mesh.resource_name != "":
		return thing.mesh.resource_name
	var node: Node = thing.node
	var nameless := false
	while (
		node.get_parent() != null and (node.name.begins_with("@") or node.name.begins_with("LOD"))
	):
		nameless = nameless or node.name.begins_with("@")
		node = node.get_parent()
	return "%s, pezzo senza nome" % node.name if nameless else String(node.name)


## The things whose box holds `at`, grown by `margin`.
func around(at: Vector3, margin: float) -> Array[Thing]:
	var out: Array[Thing] = []
	for thing: Thing in _cells.get(_cell(at.x, at.z), []):
		if thing.is_here() and thing.box.grow(margin).has_point(at):
			out.append(thing)
	return out


## Name of the nearest thing drawn between the two points (world space), or "".
func first_between(from: Vector3, to: Vector3) -> String:
	var best := ""
	var gap := INF
	for thing in around((from + to) * 0.5, from.distance_to(to) * 0.5):
		var found := hit(thing, from, to)
		if not found.is_empty() and from.distance_to(found["position"]) < gap:
			gap = from.distance_to(found["position"])
			best = name_of(thing)
	return best


## First solid triangle of `thing` between two points, or {}: its position in the world, and
## whether it is seen from its front.
func hit(thing: Thing, from: Vector3, to: Vector3) -> Dictionary:
	var solid := solid_of(thing)
	if solid == null:
		return {}
	var back := thing.place.affine_inverse()
	var found := solid.intersect_segment(back * from, back * to)
	if found.is_empty():
		return {}
	var first := int(found["face_index"]) * 3
	var faces := _faces[thing.mesh]
	var normal := Plane(faces[first], faces[first + 1], faces[first + 2]).normal
	return {
		"position": thing.place * (found["position"] as Vector3),
		"front": normal.dot(back.basis * (to - from)) < 0.0,
	}


## The triangles of the opaque surfaces of a mesh: leaves and grass cards do not count.
func solid_of(thing: Thing) -> TriangleMesh:
	var mesh := thing.mesh
	if _solids.has(mesh):
		return _solids[mesh]
	var faces := PackedVector3Array()
	for surface in mesh.get_surface_count():
		if _see_through(thing.node, mesh, surface):
			continue
		var arrays := mesh.surface_get_arrays(surface)
		if arrays.is_empty() or arrays[Mesh.ARRAY_VERTEX] == null:
			continue
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if arrays[Mesh.ARRAY_INDEX] == null:
			faces.append_array(vertices)
			continue
		var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var part := PackedVector3Array()
		part.resize(order.size())
		for i in order.size():
			part[i] = vertices[order[i]]
		faces.append_array(part)
	var solid: TriangleMesh = null
	if faces.size() >= 3:
		solid = TriangleMesh.new()
		if not solid.create_from_faces(faces):
			solid = null
	_solids[mesh] = solid
	_faces[mesh] = faces
	return solid


## The material a surface is really drawn with, or null.
static func material_of(node: GeometryInstance3D, mesh: Mesh, surface: int) -> Material:
	if node.material_override != null:
		return node.material_override
	if node is MeshInstance3D and surface < node.get_surface_override_material_count():
		var own := (node as MeshInstance3D).get_surface_override_material(surface)
		if own != null:
			return own
	return mesh.surface_get_material(surface)


func _see_through(node: GeometryInstance3D, mesh: Mesh, surface: int) -> bool:
	var material := material_of(node, mesh, surface)
	if material is BaseMaterial3D:
		var kind := (material as BaseMaterial3D).transparency
		return kind != BaseMaterial3D.TRANSPARENCY_DISABLED and not node.has_meta(DrawDistance.DONE)
	if material is ShaderMaterial and (material as ShaderMaterial).shader != null:
		var code := (material as ShaderMaterial).shader.code
		return code.contains("ALPHA_SCISSOR_THRESHOLD") or code.contains("ALPHA =")
	return false


static func _is_outline(node: GeometryInstance3D, mesh: Mesh) -> bool:
	if mesh.get_surface_count() == 0:
		return true
	var ink := material_of(node, mesh, 0) as ShaderMaterial
	if ink == null or ink.shader == null:
		return false
	var file := ink.shader.resource_path.get_file()
	return INK_LINES.any(func(word: String) -> bool: return file.contains(word))


func _worth(mesh: Mesh, grown := 1.0) -> bool:
	var size := mesh.get_aabb().size * grown
	return size.y >= MIN_HEIGHT and maxf(size.x, size.z) >= MIN_WIDTH


func _add(node: GeometryInstance3D, mesh: Mesh, place: Transform3D) -> void:
	var box := place * mesh.get_aabb()
	if _is_outline(node, mesh):
		return
	if box.size.y < MIN_HEIGHT or maxf(box.size.x, box.size.z) < MIN_WIDTH:
		return
	var thing := Thing.new()
	thing.node = node
	thing.mesh = mesh
	thing.place = place
	thing.box = box
	things.append(thing)
	var from := _cell(box.position.x - 1.0, box.position.z - 1.0)
	var to := _cell(box.end.x + 1.0, box.end.z + 1.0)
	for x in range(from.x, to.x + 1):
		for y in range(from.y, to.y + 1):
			_cells.get_or_add(Vector2i(x, y), []).append(thing)


func _cell(x: float, z: float) -> Vector2i:
	return Vector2i(floori(x / CELL), floori(z / CELL))
