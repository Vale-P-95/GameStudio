## A corner of the harbour in its finished look: the model from Blender, its materials, and the
## collision of what the grey plan does not have.
## Built by tools/blender/narrows_porto/angolo_loggia.py.
class_name FinishedCorner
extends Node3D

const MATERIALS := "res://assets/art/environments/narrows_porto/%s.tres"

## The model: its surfaces are named after the materials they wear.
@export var model: PackedScene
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

var _lamps: Array[OmniLight3D] = []


func _ready() -> void:
	var built := model.instantiate()
	add_child(built)
	for drawn: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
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
	var energy := bounce(sun.global_basis.z, sun.light_energy) * bounce_energy
	for lamp in _lamps:
		lamp.light_color = sun.light_color * bounce_color
		lamp.light_energy = energy
		lamp.visible = energy > 0.01


## How much light a flat paving gives back, with the light coming from `to_light`.
static func bounce(to_light: Vector3, strength: float) -> float:
	return maxf(to_light.y, 0.0) * strength
