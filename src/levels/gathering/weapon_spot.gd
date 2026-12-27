## A land weapon waiting in the world, or a container that holds something: a small still
## life of the binder's props around it. WeaponFinds builds the ones not yet taken.
## A row with "container" (design/mechanics/scrigni-e-ricompense.md) wears that model: a bundle,
## a basket, a long case or the hidden cache of the land. Without it, the plain long chest.
class_name WeaponSpot
extends Area3D

const REACH := 2.2
const PROPS := "res://assets/art/3d/props/binder_kit/prop_%s.glb"
## Where the lid is hinged on the chest, and how far it swings open.
const HINGE := Vector3(0.0, 0.268, -0.174)
const LID_OPEN := deg_to_rad(-108.0)
const LID_TIME := 0.7
## Drawn up to this distance (m).
const VISIBLE_TO := 70.0
const CHEST_SIZE := Vector3(1.34, 0.36, 0.42)
## What Wren bumps into, by kind of container or by model, before ContainerLook makes it larger.
const SOLID := {
	"bundle": Vector3(0.30, 0.24, 0.30),
	"long_case": Vector3(1.40, 0.38, 0.50),
	"basket": Vector3(0.50, 0.38, 0.50),
	"eight_vales_cache": Vector3(0.60, 1.20, 0.95),
	"floe_cache": Vector3(1.25, 0.95, 1.20),
	"cedar_deep_cache": Vector3(3.40, 4.20, 4.00),
	"hollow_plains_cache": Vector3(1.25, 0.36, 1.25),
	"narrows_cache": Vector3(1.30, 0.85, 0.95),
	"scrivenhold_cache": Vector3(1.96, 2.20, 0.52),
}
## Where that box stands, when not in the middle: the winch beside its chest, the trunk with the
## deck before its door.
const SOLID_AT := {
	"eight_vales_cache": Vector3(-1.45, 0.0, 0.0),
	"cedar_deep_cache": Vector3(0.0, 0.0, 0.55),
}
## Where one reaches it from, when the middle is too far inside: the front of the deck.
const REACH_AT := {"cedar_deep_cache": Vector3(0.0, 0.0, 2.2)}
## The sod around a cache that is dug in dry ground, to walk on over the hollow (m).
const SOD := {"hollow_plains_cache": Vector3(3.4, 0.3, 3.4)}
## What is left to bump into once open: the ice has melted round the chest.
const SOLID_OPEN := {"floe_cache": Vector3(0.76, 0.46, 0.50)}
## What the interact key says for each kind of container, and for the cache of each land.
const PROMPTS := {
	"bundle": "UI.HUD.UNTIE_BUNDLE",
	"basket": "UI.HUD.OPEN_BASKET",
	"stillmere_cache": "UI.HUD.PULL_ROPE",
	"cedar_deep_cache": "UI.HUD.MELT_RESIN",
	"hollow_plains_cache": "UI.HUD.LEVER_SLAB",
	"eight_vales_cache": "UI.HUD.LOWER_CHEST",
	"narrows_cache": "UI.HUD.TURN_WHEEL",
	"floe_cache": "UI.HUD.MELT_ICE",
	"scrivenhold_cache": "UI.HUD.ALIGN_RULERS",
}
## Share of the opening after which one sees what is inside.
const SEEN_AT := 0.75
## The props of each still life: name, place on the ground, turn (degrees) and scale.
const SETS := {
	"camp":
	[
		["bedroll", Vector3(0.42, 0.0, 0.16), 24.0, 1.3],
		["tied_planks", Vector3(-0.34, 0.0, 0.12), -38.0, 1.5],
		["cord_hank", Vector3(-0.30, 0.10, 0.12), 0.0, 1.3],
	],
	"log":
	[
		["bark_log", Vector3(0.0, 0.0, 0.0), 12.0, 2.0],
		["hide_brown", Vector3(0.52, 0.0, 0.18), -20.0, 1.4],
		["cord_hank", Vector3(-0.44, 0.0, 0.22), 40.0, 1.3],
	],
	"pack":
	[
		["field_pack", Vector3(0.0, 0.0, -0.10), 0.0, 1.0],
		["arrow_bundle", Vector3(0.52, 0.0, 0.18), 62.0, 1.0],
		["flask_squat", Vector3(-0.34, 0.0, 0.18), 0.0, 1.2],
	],
	"bag":
	[
		["bark_log", Vector3(0.0, 0.0, 0.0), 8.0, 1.9],
		["satchel_bag", Vector3(0.50, 0.0, 0.06), -24.0, 1.5],
		["river_stones", Vector3(-0.42, 0.0, 0.18), 0.0, 1.4],
	],
}

var id: StringName
## The weapon it gives, or empty for a chest with coins only.
var weapon_id: StringName
## A second, smaller weapon in the same chest, or empty.
var also_id: StringName
var coins := 0
## Materials inside, by id.
var items: Dictionary[StringName, int] = {}
## "bundle", "basket", "long_case", "cache", or empty for the plain chest.
var kind := ""
## The model of the container, "stillmere_basket", or empty.
var model_id := ""
var is_chest := false
## The row gives its height: it does not settle on the ground.
var fixed_height := false
var _motes: CPUParticles3D
var _held: Node3D
var _body: StaticBody3D
var _lid: Node3D
var _box: ContainerModel


static func create(row: Dictionary, chest: bool, player_layer: int) -> WeaponSpot:
	var spot := WeaponSpot.new()
	spot.id = StringName(row["id"])
	spot.name = String(spot.id)
	spot.weapon_id = StringName(row.get("weapon", ""))
	spot.also_id = StringName(row.get("also", ""))
	spot.coins = int(row.get("coins", 0))
	spot.is_chest = chest
	spot.fixed_height = row.has("y")
	spot.rotation_degrees.y = float(row.get("yaw", 0.0))
	spot.collision_layer = 0
	spot.collision_mask = player_layer
	var shape := SphereShape3D.new()
	shape.radius = REACH
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position = REACH_AT.get(row.get("container", ""), Vector3.ZERO) + Vector3.UP * 0.8
	spot.add_child(collider)
	for item: String in row.get("items", {}):
		spot.items[StringName(item)] = int(row["items"][item])
	if row.has("container"):
		spot._build_container(row)
	elif chest:
		spot._build_chest()
	else:
		spot._build_set(String(row["set"]))
	spot._motes = CollectibleSpot.make_motes()
	spot._motes.position.y = 0.6
	if spot._box != null:
		CollectibleSpot.fit_motes(spot._motes, spot._box)
	# A cache is told by its sign alone.
	spot._motes.visible = spot.kind != "cache"
	spot.add_child(spot._motes)
	return spot


## What the interact key says here.
func prompt_key() -> String:
	return PROMPTS.get(
		model_id if kind == "cache" else kind,
		"UI.HUD.OPEN_CHEST" if is_chest else "UI.HUD.TAKE_KEEPSAKE"
	)


## Seconds before what is inside shows, once opened.
func reveal_time() -> float:
	return _box.open_time() * SEEN_AT if _box != null else 0.0


## Once the words are said the goods are in Wren's bag.
func clear_out() -> void:
	if _box != null:
		_box.empty()


## A prop of the binder's kit.
static func prop(prop_name: String) -> Node3D:
	return near_only((load(PROPS % prop_name) as PackedScene).instantiate() as Node3D)


## Leaves `model` undrawn from afar, where it is a few pixels.
static func near_only(model: Node3D) -> Node3D:
	for node: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		node.visibility_range_end = VISIBLE_TO
		node.visibility_range_end_margin = VISIBLE_TO * 0.1
	return model


## Lowest and highest point of `model` in its parent's space.
static func bounds(model: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for node: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var to_parent := Transform3D.IDENTITY
		var step: Node = node
		while step != model.get_parent() and step is Node3D:
			to_parent = (step as Node3D).transform * to_parent
			step = step.get_parent()
		var box := to_parent * node.get_aabb()
		out = box if first else out.merge(box)
		first = false
	return out


## What was here is Wren's now: the weapon goes, the lid opens, the rest stays.
func on_taken(at_once: bool = false) -> void:
	set_deferred("monitoring", false)
	_motes.visible = false
	if _held != null:
		_held.visible = false
	if _box != null:
		_box.open(at_once or not is_inside_tree())
	if SOLID_OPEN.has(model_id):
		_body.queue_free()
		_body = solid(SOLID_OPEN[model_id])
		add_child.call_deferred(_body)
	if _lid == null:
		return
	if at_once or not is_inside_tree():
		_lid.rotation.x = LID_OPEN
		return
	var swing := create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	swing.tween_property(_lid, "rotation:x", LID_OPEN, LID_TIME)


func _build_container(row: Dictionary) -> void:
	model_id = row["container"]
	kind = ContainerModel.kind_of(model_id)
	_box = ContainerModel.place(row, self)
	var size: Vector3 = SOLID.get(model_id, SOLID.get(kind, Vector3.ZERO))
	if size != Vector3.ZERO:
		_body = solid(size * _box.scale.x)
		_body.position = SOLID_AT.get(model_id, Vector3.ZERO)
		add_child(_body)
	if SOD.has(model_id):
		var sod := solid(SOD[model_id])
		sod.position.y = -SOD[model_id].y
		add_child(sod)


func _build_chest() -> void:
	add_child(prop("weapon_chest"))
	_lid = prop("weapon_chest_lid")
	_lid.position = HINGE
	add_child(_lid)
	add_child(solid(CHEST_SIZE))


## A box one bumps into, standing on the ground.
static func solid(size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = StillmereWorld.LAYER_WORLD
	body.collision_mask = 0
	var shape := BoxShape3D.new()
	shape.size = size
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = size.y * 0.5
	body.add_child(collider)
	return body


func _build_set(set_name: String) -> void:
	for entry: Array in SETS[set_name]:
		var model := prop(entry[0])
		model.position = entry[1]
		model.rotation_degrees.y = entry[2]
		model.scale = Vector3.ONE * float(entry[3])
		add_child(model)
	var weapon := WeaponFindsData.weapon(weapon_id)
	if weapon == null:
		push_warning("WeaponSpot: no weapon %s" % weapon_id)
		return
	_held = near_only(WeaponVisual.build(weapon))
	add_child(_held)
	match set_name:
		"camp":
			# Planted in the ground, head up, a little aslant.
			stand(_held, 90.0, 9.0, Vector3(0.0, -0.10, 0.0))
		"pack":
			stand(_held, 90.0, 14.0, Vector3(0.0, 0.0, 0.16))
		"log":
			# Driven point down in the log.
			stand(_held, -90.0, 16.0, Vector3(0.02, 0.18, 0.0))
		_:
			lay(_held, Vector3(0.0, 0.27, 0.0), 20.0)


## Turns a weapon (head along -Z) to `pitch` degrees and tilts it sideways, with its lowest
## point at `foot`.
static func stand(model: Node3D, pitch: float, tilt: float, foot: Vector3) -> void:
	model.transform = Transform3D(
		Basis(Vector3.BACK, deg_to_rad(tilt)) * Basis(Vector3.RIGHT, deg_to_rad(pitch)),
		Vector3.ZERO
	)
	model.position = foot - Vector3.UP * bounds(model).position.y


## Lays a weapon flat, its middle over `at`.
static func lay(model: Node3D, at: Vector3, yaw: float) -> void:
	model.transform = Transform3D(
		Basis(Vector3.UP, deg_to_rad(yaw + 90.0)) * Basis(Vector3.FORWARD, PI / 2.0), Vector3.ZERO
	)
	var box := bounds(model)
	var middle := box.get_center()
	model.position = at - Vector3(middle.x, box.position.y, middle.z)
