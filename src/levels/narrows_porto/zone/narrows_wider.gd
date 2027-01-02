## The harbour with its three missing places, as a greybox to walk in: the old mole, the salt pans
## to the east, the cliff top with the mill (D-132). The harbour with its zones is the scene next
## door, untouched: this one adds data/ampliamento_grigio.json, written by
## tools/blender/narrows_porto/zone/ampliamento.py, and opens the ways into it.
class_name NarrowsWider
extends NarrowsZone

const WIDER := "res://src/levels/narrows_porto/data/ampliamento_grigio.json"
## Parts of the plan that the wider one adds to, by kind.
const LISTS: Array[String] = ["pezzi", "pareti", "scale_a_pioli"]
const TABLES: Array[String] = ["percorsi", "prove", "luoghi"]
const SAND := "spiaggia"

## Colours of what only the new places are made of.
@export var new_tints: Dictionary[String, Color] = {}
## Where rocks, plants and trees of the harbour give way to the new places (x, z).
@export var makes_room: Array[PackedVector2Array] = []
## The planters that do, and the finished meshes that are not there any more.
@export var planters: Array[NodePath] = []
@export var hides: Array[NodePath] = []
## The beach ends here (x, z): farther out the sand is dug away, and the mole stands in the water.
@export var beach := Rect2(-2.0, 0.0, 49.5, 21.5)


## Before the planters are ready: they read their clearings only once.
func _enter_tree() -> void:
	for path in planters:
		var planter := get_node_or_null(path) as ShorePlants
		if planter != null:
			planter.clearings = planter.clearings + makes_room
	# The trunks of the pinewood are solid by a list of their own.
	var quarry: FinishedCorner = $Cava
	var kept := PackedVector4Array()
	for trunk in quarry.solids:
		if not makes_room.any(
			func(plot: PackedVector2Array) -> bool:
				return Geometry2D.is_point_in_polygon(Vector2(trunk.x, trunk.z), plot)
		):
			kept.append(trunk)
	quarry.solids = kept


## What the zones have, and the new places with it, before anything is built.
func _build() -> void:
	var wider: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WIDER))
	_join(wider)
	data["rotta"] = wider["rotta"]
	_extend()
	tints.merge(new_tints)
	for path in hides:
		var hidden := get_node_or_null(path) as Node3D
		if hidden != null:
			hidden.visible = false
	_cut_the_beach()
	super()


## For a scene that adds a plan of its own to this one.
func _extend() -> void:
	pass


## Puts the pieces, ways and places of another plan in this one, after what gives way to them.
func _join(plan: Dictionary) -> void:
	data["pezzi"] = data["pezzi"].filter(
		func(piece: Dictionary) -> bool: return not _gives_way(piece, plan["toglie"])
	)
	for kind in LISTS:
		data[kind].append_array(plan.get(kind, []))
	for kind in TABLES:
		data[kind].merge(plan[kind])


## A rope is drawn by the plan: of the ladder it only has the climb.
func _stand_ladder(spec: Dictionary, wear := true) -> KitLadder:
	return super(spec, wear and not spec.has("corda"))


## Whether a piece of the zones stands over one of `spots` (its name, x, z).
static func _gives_way(piece: Dictionary, spots: Array) -> bool:
	for spot: Array in spots:
		if piece["nome"] != spot[0]:
			continue
		var room := AABB(_faces_of(piece)[0], Vector3.ZERO)
		for at in _faces_of(piece):
			room = room.expand(at)
		var at := Vector3(spot[1], room.get_center().y, spot[2])
		if room.grow(0.01).has_point(at):
			return true
	return false


## The finished beach runs on behind its rocks, dry, where the sea of the mole has to be.
func _cut_the_beach() -> void:
	var shore: Node3D = $HarbourShore
	var drawn := shore.find_child(SAND, true, false) as MeshInstance3D
	var cut := ArrayMesh.new()
	for surface in drawn.mesh.get_surface_count():
		var arrays := drawn.mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var corners: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var kept := PackedInt32Array()
		for i in range(0, corners.size(), 3):
			var middle := (
				(points[corners[i]] + points[corners[i + 1]] + points[corners[i + 2]]) / 3.0
			)
			if middle.x < beach.end.x and middle.z < beach.end.y:
				kept.append_array(corners.slice(i, i + 3))
		arrays[Mesh.ARRAY_INDEX] = kept
		cut.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		cut.surface_set_material(surface, drawn.mesh.surface_get_material(surface))
	drawn.mesh = cut
	(shore.get_node("Solids/" + SAND) as CollisionShape3D).shape = cut.create_trimesh_shape()
