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
const OUTLINE := "res://assets/art/shaders/ink_outline.gdshader"
## Thinner than the outline of a tree: these are hand-sized things.
const OUTLINE_WIDTH := 0.003
const OUTLINE_GAIN := 0.0006

var item_id: StringName
var count: int = 1
var taken: bool = false
## The model, or null where the item has none.
var look: Node3D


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
	visible = not value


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
	if own != "":
		for node in model.find_children("*", "MeshInstance3D", true, false):
			var drawn := (node as MeshInstance3D).mesh
			for surface in drawn.get_surface_count():
				var leaf := drawn.surface_get_material(surface) as BaseMaterial3D
				leaf.vertex_color_use_as_albedo = true
				leaf.albedo_texture = load(LEAF % "")
				leaf.normal_enabled = true
				leaf.normal_texture = load(LEAF % "_normali")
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
