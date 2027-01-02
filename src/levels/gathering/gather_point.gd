## One place to pick something up (D-057): a material or a kit item. It has no
## height of its own in the data; whoever builds it stands it on the ground.
class_name GatherPoint
extends Area3D

const REACH := 2.0
## Height of the hold over the ground (m).
const GRIP := 0.08
## One model per item (tools/blender/gather_plants.py).
const MODELS := "res://assets/art/3d/props/gather/gather_%s.glb"
## Leaf veins and relief shared by the orchard plants, so they are not packed in every model.
const LEAF := "res://assets/art/3d/props/gather/venature_orto%s.png"
## What the hand holds of an orchard plant: a few stems at their true size, without the soil. The
## model of the plant ends in `_a` or `_b`, this one in HAND.
const HAND := "_mano.glb"
## Light that comes through the leaves she holds up (share of each colour).
const THROUGH := Color(0.22, 0.30, 0.14)
## A picked plant closes into the hand in this long (s). Gone in one frame, FSR 2 would leave its
## outline in the air, as if the plant were half transparent.
const CLOSING := 0.12
const CLOSED := 0.04
const OUTLINE := "res://assets/art/shaders/ink_outline.gdshader"
## Thinner than the outline of a tree: these are hand-sized things.
const OUTLINE_WIDTH := 0.003
const OUTLINE_GAIN := 0.0006

var item_id: StringName
var count: int = 1
var taken: bool = false
## The model, or null where the item has none.
var look: Node3D
## What she is seen holding: the picked stems, or the whole thing where there is no such model.
var in_hand: Node3D

var _closing: Tween


## `model` draws a plant of its own instead of the item's, without the old ink outline.
static func create(id: StringName, amount: int, player_layer: int, model := "") -> GatherPoint:
	var point := GatherPoint.new()
	point.item_id = id
	point.count = amount
	point.collision_layer = 0
	point.collision_mask = player_layer
	var shape := SphereShape3D.new()
	shape.radius = REACH
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = 0.8
	point.add_child(collider)
	point._build_look(model)
	return point


## Picked up: gone until the next rest.
func set_taken(value: bool) -> void:
	taken = value
	if _closing != null:
		_closing.kill()
		_closing = null
	if look != null:
		look.transform = Transform3D.IDENTITY
	visible = not value
	if not value or look == null or not is_inside_tree():
		return
	visible = true
	var shut := Transform3D(Basis.from_scale(Vector3.ONE * CLOSED), Vector3.UP * GRIP)
	_closing = create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	_closing.tween_property(look, ^"transform", shut, CLOSING)
	_closing.tween_callback(hide)


## Where a hand takes hold of it, in the world: the foot of the stem.
func grip() -> Vector3:
	return global_position + Vector3.UP * GRIP


func _build_look(own: String) -> void:
	var path := own if own != "" else MODELS % item_id
	if not ResourceLoader.exists(path):
		push_warning("Gather point: no model at %s" % path)
		return
	var model := (load(path) as PackedScene).instantiate() as Node3D
	add_child(model)
	look = model
	in_hand = model
	if own != "":
		_paint_leaves(model)
		_build_hand(own)
		return
	var ink := ShaderMaterial.new()
	ink.shader = load(OUTLINE)
	ink.set_shader_parameter("width", OUTLINE_WIDTH)
	ink.set_shader_parameter("distance_gain", OUTLINE_GAIN)
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := (node as MeshInstance3D).mesh
		for surface in mesh.get_surface_count():
			var paint := mesh.surface_get_material(surface) as BaseMaterial3D
			if paint != null:
				paint.vertex_color_use_as_albedo = true
		var hull := MeshInstance3D.new()
		hull.mesh = mesh
		hull.material_override = ink
		hull.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(hull)


## The stems for the hand wait here unseen: PickUp shows a copy of them.
func _build_hand(own: String) -> void:
	var path := own.left(own.rfind("_")) + HAND
	if not ResourceLoader.exists(path):
		return
	in_hand = (load(path) as PackedScene).instantiate() as Node3D
	in_hand.visible = false
	add_child(in_hand)
	for leaf in _paint_leaves(in_hand):
		leaf.albedo_color = Color.WHITE
		leaf.backlight_enabled = true
		leaf.backlight = THROUGH


## Lays the shared veins on the leaves of an orchard plant.
static func _paint_leaves(model: Node3D) -> Array[BaseMaterial3D]:
	var leaves: Array[BaseMaterial3D] = []
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var drawn := (node as MeshInstance3D).mesh
		for surface in drawn.get_surface_count():
			var leaf := drawn.surface_get_material(surface) as BaseMaterial3D
			leaf.vertex_color_use_as_albedo = true
			leaf.albedo_texture = load(LEAF % "")
			leaf.normal_enabled = true
			leaf.normal_texture = load(LEAF % "_normali")
			leaves.append(leaf)
	return leaves
