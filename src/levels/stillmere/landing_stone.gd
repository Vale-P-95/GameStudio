## The Landing Stone (POI S04a): a tall mossy slab in the mud beside the planks, worn by the
## mooring ropes, where the boats come in.
class_name LandingStone
extends StaticBody3D

const MODEL := "res://assets/art/3d/environments/rocks/landing_stone_LOD%d.glb"
const LODS: Array[float] = [14.0, 45.0]
const TURN := Vector3(3.0, 60.0, -4.0)
## From the point of the layout (m): the planks stay free.
const BESIDE := Vector3(0.0, -0.2, -1.8)
const LOOK := {"stone": "#7F857E", "deep": "#4B5352", "lichen": "#8C9350", "dust": "#5A5238"}
const HEIGHT := 1.9
const RADIUS := 0.55
## The thin sepia line: metres near the camera, growth per metre, ceiling.
const LINE := {"width": 0.004, "distance_gain": 0.0009, "max_width": 0.022}


static func create(at: Vector3) -> LandingStone:
	var stone := LandingStone.new()
	stone.name = "DockStone"
	stone.collision_layer = StillmereWorld.LAYER_WORLD
	stone.position = at + BESIDE
	var levels: Array[Mesh] = []
	for level in LODS.size() + 1:
		levels.append(LandDressing.mesh_from_scene(MODEL % level))
	var mesh := ArrayMesh.new()
	LodMesh.join(mesh, levels, LODS)
	stone._add_look(mesh, LandDressing.stone_material(LOOK))
	var ink := ShaderMaterial.new()
	ink.shader = load(LandDressing.OUTLINE_SHADER)
	for key: String in LINE:
		ink.set_shader_parameter(key, LINE[key])
	var hull := stone._add_look(LandDressing.smoothed(levels[1]), ink)
	hull.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hull.visibility_range_end = LODS[1]
	var shape := CylinderShape3D.new()
	shape.radius = RADIUS
	shape.height = HEIGHT
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = HEIGHT * 0.5
	stone.add_child(collider)
	return stone


func _add_look(mesh: Mesh, paint: Material) -> MeshInstance3D:
	var look := MeshInstance3D.new()
	look.mesh = mesh
	look.material_override = paint
	look.rotation_degrees = TURN
	add_child(look)
	return look
