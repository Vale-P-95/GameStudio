## One building of the Blender kit in the world: three levels of detail, a cheap shadow cast
## by the farthest one, box collision, door leaves on their hinges and turning mill sails.
class_name KitBuilding
extends Node3D

## Distances at which a building passes to the next level of detail (m), unless its catalogue
## entry has its own pair in `lod`.
const LOD_STEPS: Array[float] = [22.0, 45.0]
## The first change happens this many times farther than asked. The lighter model has fewer boards
## and beams: at 22 m one saw them melt away, a third farther they cover 40% fewer pixels. Half as
## far again cost 13-19% more triangles in the villages of the Narrows, too many for what it gave.
const LATER := 1.3
## The second level lasts at least until this many times the first change.
const SECOND_LASTS := 1.4
const DOOR_VISIBLE_TO := 160.0
const DOOR_GROUP := &"kit_door"
const SAIL_SPEED := 14.0

var _sails: Node3D
var _sails_speed := SAIL_SPEED


func _ready() -> void:
	set_process(_sails != null)


func _process(delta: float) -> void:
	_sails.rotate_z(deg_to_rad(_sails_speed) * delta)


## Builds the piece named in the catalogue entry `info`. `item` is the layout object: `open`
## leaves the doors ajar, `still` stops the sails.
func setup(info: Dictionary, item: Dictionary, layer: int) -> void:
	var piece := String(info["kit"])
	add_levels(self, piece, piece, float(info["visible_to"]), info.get("lod", LOD_STEPS))
	_add_body(piece, layer)
	for door: Dictionary in info.get("doors", []):
		_add_door(piece, door, bool(item.get("open", false)))
	# A leaf in its doorway throws no shadow worth its draws: the catalogue can turn them off.
	if not info.get("door_shadows", true):
		for leaf in find_children("*", "MeshInstance3D", false, false):
			if leaf.is_in_group(DOOR_GROUP):
				leaf.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if info.has("sails"):
		var hub := Node3D.new()
		hub.name = "Sails"
		hub.position = _vector(info["sails"]["at"])
		add_child(hub)
		var sails := String(info["sails"]["file"])
		add_levels(hub, sails, sails, float(info["visible_to"]), LOD_STEPS)
		if not item.get("still", false):
			_sails = hub
			_sails_speed = float(info["sails"].get("speed", SAIL_SPEED))


## Puts the levels of detail of `piece` and its cheap shadow under `holder`.
static func add_levels(
	holder: Node3D, piece: String, folder: String, reach: float, steps: Array = LOD_STEPS
) -> void:
	var ends := changes(steps)
	var from := 0.0
	var parts: Array = []
	for level in KitLibrary.LOD_SUFFIXES.size():
		var part := MeshInstance3D.new()
		part.name = "LOD%d" % level
		part.mesh = KitLibrary.mesh(piece, level, folder)
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.visibility_range_begin = from
		part.visibility_range_end = ends[level] if level < ends.size() else reach
		from = part.visibility_range_end
		holder.add_child(part)
		parts.append(part)
	LodBounds.share(holder, parts)
	var shadow := MeshInstance3D.new()
	shadow.name = "Shadow"
	shadow.mesh = KitLibrary.mesh(piece, 2, folder)
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	shadow.visibility_range_end = reach
	holder.add_child(shadow)


## Where a building really changes model (m), from the distances its catalogue asks for. One that
## asks to change nearer than the others is very heavy, and is left as it is.
static func changes(steps: Array) -> Array[float]:
	var first := float(steps[0])
	if first < LOD_STEPS[0]:
		return [first, float(steps[1])]
	first *= LATER
	return [first, maxf(float(steps[1]), first * SECOND_LASTS)]


func _add_body(piece: String, layer: int) -> void:
	var body := StaticBody3D.new()
	body.name = "Body"
	body.set_meta(&"floor", piece)
	body.collision_layer = layer
	add_child(body)
	for pair: Array in KitLibrary.shapes(piece):
		var collider := CollisionShape3D.new()
		collider.shape = pair[0]
		collider.transform = pair[1]
		body.add_child(collider)
	KitExtras.add(body, piece)


## A leaf on its hinge; `piece` in the entry borrows the leaf of another building.
func _add_door(piece: String, door: Dictionary, open: bool) -> void:
	var leaf := MeshInstance3D.new()
	leaf.name = String(door["file"])
	leaf.mesh = KitLibrary.mesh(leaf.name, 0, String(door.get("piece", piece)))
	leaf.position = _vector(door["at"])
	leaf.basis = door_basis(door, open)
	leaf.visibility_range_end = DOOR_VISIBLE_TO
	leaf.set_meta("door", door)
	leaf.add_to_group(DOOR_GROUP)
	add_child(leaf)


## Turn of a leaf, closed or open. A cellar hatch lies on a slope and opens around its side.
static func door_basis(door: Dictionary, open: bool) -> Basis:
	var swing := deg_to_rad(float(door["open"])) if open else 0.0
	var frame := Basis(Vector3.UP, deg_to_rad(float(door["yaw"])))
	if not door.has("slope"):
		return frame * Basis(Vector3.UP, swing)
	var slope := Basis(Vector3.RIGHT, deg_to_rad(float(door["slope"])))
	return frame * slope * Basis(Vector3.FORWARD, swing)


func _vector(numbers: Array) -> Vector3:
	return Vector3(float(numbers[0]), float(numbers[1]), float(numbers[2]))
