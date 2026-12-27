## A corner of the harbour in its finished look: the model from Blender, its materials, and the
## collision of what the grey plan does not have.
## Built by tools/blender/narrows_porto/angolo_loggia.py.
class_name FinishedCorner
extends Node3D

## How the name of the mesh nobody sees begins: plain walls and roof that throw the shadow of all
## the stones.
const SHADOW := "Ombra"
const MATERIALS := "res://assets/art/environments/narrows_porto/%s.tres"

## The model: its surfaces are named after the materials they wear.
@export var model: PackedScene
## The meshes that throw a shadow of their own; for all the others SHADOW does.
@export var casters: PackedStringArray = []
## The pieces of the grey plan it takes the place of. They are not drawn, and stay solid.
@export var replaces: PackedStringArray = []
## Round things it adds where Wren walks: the middle of the base, with the radius (m) in w.
@export var solids: PackedVector4Array = []
## How tall those are (m).
@export var solid_height := 0.9
@export_group("Bounced light")
## The sun of the level: what it throws on the paving comes back up under the roof.
@export var sun: DirectionalLight3D
## Where the light comes back from.
@export var bounces: PackedVector3Array = []
@export var bounce_color := Color(1.0, 0.86, 0.68)
## The strength of a bounce for each unit of a sun straight overhead, and how far it reaches (m).
@export var bounce_energy := 0.9
@export var bounce_range := 8.0
## What comes in from the open sky with the paving in the shade of the building (part of a bounce).
@export_range(0.0, 1.0) var shade_share := 0.6

var _lamps: Array[OmniLight3D] = []


func _ready() -> void:
	var built := model.instantiate()
	add_child(built)
	for drawn: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		if drawn.name.begins_with(SHADOW):
			drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			continue
		if not casters.has(drawn.name):
			drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.mesh.surface_get_material(i).resource_name
			drawn.set_surface_override_material(i, load(MATERIALS % worn))
	var body := StaticBody3D.new()
	body.name = "Solids"
	body.collision_mask = 0
	add_child(body)
	for solid in solids:
		var shape := CollisionShape3D.new()
		var round_shape := CylinderShape3D.new()
		round_shape.radius = solid.w
		round_shape.height = solid_height
		shape.shape = round_shape
		shape.position = Vector3(solid.x, solid.y + solid_height * 0.5, solid.z)
		body.add_child(shape)
	for at in bounces:
		var lamp := OmniLight3D.new()
		lamp.position = at
		lamp.light_color = bounce_color
		lamp.omni_range = bounce_range
		lamp.omni_attenuation = 0.8
		lamp.light_specular = 0.0
		add_child(lamp)
		_lamps.append(lamp)
	set_process(sun != null and not _lamps.is_empty())


func _process(_delta: float) -> void:
	var toward := global_basis.inverse() * sun.global_basis.z
	var energy := bounce(toward, sun.light_energy, shade_share) * bounce_energy
	for lamp in _lamps:
		lamp.light_color = sun.light_color * bounce_color
		lamp.light_energy = energy
		lamp.visible = energy > 0.01


## How much light the paving in front (+Z) gives back, with the light coming from `to_light`: all of
## it with the sun in front, `shade` of it with the sun behind the building.
static func bounce(to_light: Vector3, strength: float, shade: float) -> float:
	var lit := lerpf(shade, 1.0, smoothstep(-0.3, 0.3, to_light.z))
	return sqrt(maxf(to_light.y, 0.0)) * strength * lit
