## A thing that the people of a village handle: it stands somewhere, somebody picks it up,
## carries it and puts it down elsewhere. It is always the same thing, never a copy.
##
## In the JSON of the people, one entry of "items": "id", "model", "at" [x, height over the
## ground, z], "yaw", "scale", and how it is held:
##   "hold"  "belly" with both hands, "shoulder" over the right one, "side" hanging from the
##           right hand, "hand" for a tool with a long handle, held like a staff
##   "tool"  in place of "model": a tool of village_tools; "at" is where its grip is, "lean" how
##           much it slopes against a wall (degrees). Who holds it works with this very one
##   "grip"  [half width between the hands, height of the hands over its origin]
##   "renew" seconds after which, once taken "away", it is back at its place out of sight
class_name VillageItem
extends Node3D

## Clips of who carries, for each way to hold.
const CLIPS := {
	"belly": {"walk": &"Carry_Walk", "idle": &"Carry_Idle"},
	"shoulder": {"walk": &"Shoulder_Walk", "idle": &"Shoulder_Idle"},
	"side": {"walk": &"Bucket_Walk", "idle": &"Bucket_Idle"},
	"hand": {"walk": &"Walk_Staff", "idle": &"Idle_Staff"},
}
## Seconds to pass from the ground to the hands and back.
const PASS := 0.18
const PASS_HEAVY := 0.4
const RENEW := 90.0
## The goods and benches of the villages share one paint, with the thin line around them.
const GOODS := "/village_goods/"
const GOODS_PAINT := "res://assets/art/3d/props/village_goods/village_goods.tres"

var data: Dictionary = {}
var carrier: Node3D
## Set in the morning: it goes back to its place as soon as nobody looks.
var is_new_day := false

var _start := Transform3D.IDENTITY
var _from := Transform3D.IDENTITY
var _passing := 1.0
var _gone := 0.0


## `place` is where it stands at the start of the day.
static func create(entry: Dictionary, place: Transform3D, visible_to: float) -> VillageItem:
	var item := VillageItem.new()
	item.data = entry
	item.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	item.name = String(entry["id"]).to_pascal_case()
	item._start = place
	item.transform = place
	var model := (
		Villager.tool_model(entry["tool"], visible_to)
		if entry.has("tool")
		else model_of(entry["model"], visible_to)
	)
	model.scale = Vector3.ONE * float(entry.get("scale", 1.0))
	item.add_child(model)
	return item


## The model of a thing, dressed, seen up to `visible_to` metres.
static func model_of(path: String, visible_to: float) -> Node3D:
	var model := (load(path) as PackedScene).instantiate() as Node3D
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		mesh.visibility_range_end = visible_to
		if path.contains(GOODS):
			mesh.material_override = load(GOODS_PAINT)
	return model


func hold() -> String:
	return data.get("hold", "hand" if data.has("tool") else "belly")


## The tool this is, or nothing.
func tool_name() -> String:
	return data.get("tool", "")


## Half the width between the hands and the height of the hands over the origin (m).
func grip() -> Vector2:
	var value: Array = data.get("grip", [0.0, 0.0] if data.has("tool") else [0.18, 0.1])
	return Vector2(float(value[0]), float(value[1]))


func taken_by(who: Node3D) -> void:
	carrier = who
	_from = across(global_transform, who.global_basis.x)
	_passing = 0.0
	show()


## What goes on the shoulder lies across the body before and after: either way round, since its
## ends are the same, so that it never spins in the hands. `side` is the left of who carries it.
func across(place: Transform3D, side: Vector3) -> Transform3D:
	if hold() == "shoulder" and place.basis.z.dot(side) < 0.0:
		place.basis = Basis(Vector3.UP, PI) * place.basis
	return place


## Follows the hands: `held` is where they have it now.
func follow(held: Transform3D, delta: float) -> void:
	var seconds := PASS_HEAVY if hold() == "shoulder" else PASS
	_passing = minf(_passing + delta / seconds, 1.0)
	global_transform = _from.interpolate_with(held, smoothstep(0.0, 1.0, _passing))


func put_down(at: Transform3D) -> void:
	carrier = null
	global_transform = at


## Carried out of sight: indoors, on a boat that leaves, into the fire.
func put_away() -> void:
	carrier = null
	hide()
	_gone = float(data.get("renew", RENEW))


## Where it stands at the start of the day, in the space of the village.
func start() -> Transform3D:
	return _start


func back_to_start() -> void:
	carrier = null
	_gone = 0.0
	transform = _start
	show()


## True when it stands where it can be picked up.
func is_free() -> bool:
	return carrier == null and visible


## Brings back what was taken away, when nobody looks at its place.
func wait(delta: float, seen: Callable) -> void:
	if visible or carrier != null:
		return
	_gone -= delta
	if _gone <= 0.0 and not seen.call(get_parent_node_3d().global_transform * _start.origin):
		back_to_start()


## Puts it back in the morning, when nobody looks at it nor at its place.
func tidy(seen: Callable) -> void:
	if not is_new_day or carrier != null:
		return
	var place := get_parent_node_3d().global_transform * _start.origin
	if seen.call(global_position) or seen.call(place):
		return
	is_new_day = false
	back_to_start()
