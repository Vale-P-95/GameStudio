## The shore of the harbour in its finished look: cliffs, beach, meadows, wall of the quay.
## It takes the place of the grey pieces it names, and gives true ground to those it reshapes.
## Built by tools/blender/narrows_porto_verde/posa_porto.py.
class_name HarbourShore
extends Node3D

const SEAWEED := "alghe_l"
const SAND := "spiaggia"
## Seaweed in a strip longer than this (m) counts its distances from its ends, not its middle: the
## strip along the quay changed under her feet.
const LONG := 12.0
## Thin things that throw no shadow worth its price.
const NO_SHADOW: Array[String] = ["alghe_l", "prato_", "spiaggia", "lembo_", "pozza_"]

## The model: its surfaces are named after the materials they wear.
@export var model: PackedScene
## Pieces of the layout that are not drawn any more, but stay solid.
@export var replaces: PackedStringArray = []
## Pieces that are not solid any more either: `grounds` take their place.
@export var gives_ground_to: PackedStringArray = []
## Meshes of the model to walk on.
@export var grounds: PackedStringArray = []
## Meshes of the model left out, because where they stand another ground takes their place.
@export var leaves: PackedStringArray = []
## Rocks that stop her, taken at their middle level of detail.
@export var solid_rocks: Array[ShorePlants] = []
## Trunks that stop her, and how thick they are for each metre of `scale` (m).
@export var trees: ShorePlants
@export var trunk_radius := 0.24
@export var trunk_height := 4.0
## Rocks farther than this from where she can walk are not solid (x, z, width, depth).
@export var reach: Array[Rect2] = []
## Where each level of the seaweed gives way to the next (m).
@export var seaweed_until: PackedFloat32Array = [10.0, 25.0, 90.0]


func _ready() -> void:
	var built := model.instantiate()
	add_child(built)
	for title in leaves:
		var left_out := built.find_child(title, true, false)
		if left_out != null:
			left_out.free()
	TideCorner.join_seaweed(built)
	var body := StaticBody3D.new()
	body.name = "Solids"
	body.collision_mask = 0
	add_child(body)
	for drawn: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.mesh.surface_get_material(i).resource_name
			drawn.set_surface_override_material(i, load(TideCorner.MATERIALS % worn) as Material)
		_dress(drawn)
		if grounds.has(String(drawn.name)):
			_add_solid(body, drawn.mesh.create_trimesh_shape(), Transform3D.IDENTITY, drawn.name)
	for rocks in solid_rocks:
		for i in rocks.planting.kinds.size():
			var place := rocks.planting.places[i]
			if can_be_reached(place.origin, reach) and not rocks.is_cleared(place.origin):
				var mesh := rocks.mesh_of(rocks.planting.kinds[i], ShorePlants.LEVELS - 1)
				_add_solid(body, _faces_at(mesh, place), Transform3D.IDENTITY)
	if trees != null:
		for place in trees.planting.places:
			if can_be_reached(place.origin, reach) and not trees.is_cleared(place.origin):
				var trunk := CylinderShape3D.new()
				trunk.radius = trunk_radius * place.basis.get_scale().x
				trunk.height = trunk_height
				var middle := place.origin + Vector3.UP * trunk_height * 0.5
				_add_solid(body, trunk, Transform3D(Basis.IDENTITY, middle))


## The sand this shore is built with, which knows where the gravel lies.
func sand() -> ShaderMaterial:
	return load(TideCorner.MATERIALS % SAND) as ShaderMaterial


## Lays another sand on the beach, the one the bed of the sea goes on with.
func wear_sand(other: Material) -> void:
	for drawn: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.mesh.surface_get_material(i)
			if worn != null and worn.resource_name == SAND:
				drawn.set_surface_override_material(i, other)


## True if a rock at `at` is where she can touch it.
static func can_be_reached(at: Vector3, zones: Array[Rect2]) -> bool:
	return zones.any(func(zone: Rect2) -> bool: return zone.has_point(Vector2(at.x, at.z)))


func _dress(drawn: MeshInstance3D) -> void:
	var called := String(drawn.name)
	for start in NO_SHADOW:
		if called.begins_with(start):
			drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if called.begins_with(SEAWEED):
		var level := called.trim_prefix(SEAWEED).left(1).to_int()
		var span := TideCorner.level_range(level, seaweed_until)
		var length := drawn.get_aabb().get_longest_axis_size()
		var aside := length * 0.5 if length > LONG else 0.0
		drawn.visibility_range_begin = span.x + aside if span.x > 0.0 else 0.0
		drawn.visibility_range_end = span.y + aside if span.y > 0.0 else 0.0


## The shape of a mesh in its place: a scaled shape would not be exact.
static func _faces_at(mesh: Mesh, place: Transform3D) -> ConcavePolygonShape3D:
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(place * mesh.get_faces())
	return shape


## Named `title`, so that the steps know what it is (HarbourFloors).
func _add_solid(body: StaticBody3D, shape: Shape3D, place: Transform3D, title := "roccia") -> void:
	var hold := CollisionShape3D.new()
	hold.name = title
	hold.shape = shape
	hold.transform = place
	body.add_child(hold, true)
