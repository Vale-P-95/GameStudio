## Scylla's cave, high on the east cliff over the whirlpool: the sculpted mouth of gen_rock.py (its
## vertex alpha fades the depth to black) and what the sailors left on its ledge. No creature here.
class_name ScyllaCave
extends Node3D

const MESH := "res://assets/art/3d/environments/narrows/narrows_rock_walls/scylla_cave.glb"
const DRIFTWOOD_DIR := "res://assets/art/3d/environments/stillmere/stillmere_driftwood/"
const DRIFTWOOD := DRIFTWOOD_DIR + "stillmere_driftwood_LOD1.glb"
## Height of the ledge (MOUTH.floor in gen_rock.py).
const LEDGE := 22.0
const VISIBLE_TO := 600.0
const PROPS_VISIBLE_TO := 220.0
## [piece, x, height over the ledge, z, pitch, yaw, roll (degrees), scale]. A piece is a kit name,
## or "driftwood".
const LEFT := [
	["coast_rowboat", 21.1, 0.45, -147.3, 14.0, 98.0, 34.0, 1.0],
	["bones_a", 21.5, 0.05, -150.9, 0.0, 70.0, 0.0, 1.7],
	["bones_b", 22.4, 0.05, -149.3, 0.0, 165.0, 0.0, 1.9],
	["bones_a", 21.3, 0.05, -153.0, 0.0, 20.0, 8.0, 1.3],
	["bones_b", 23.4, 0.05, -152.2, 0.0, 300.0, 0.0, 1.5],
	["bones_a", 20.9, -0.05, -148.8, -18.0, 5.0, 0.0, 1.2],
	["driftwood", 21.4, 0.05, -154.0, 0.0, 40.0, 0.0, 1.6],
	["driftwood", 20.8, -0.15, -150.0, -14.0, 115.0, 6.0, 1.2],
	["boardwalk", 22.6, 0.25, -153.6, 4.0, 62.0, -17.0, 1.0],
	["boardwalk", 20.9, -0.2, -146.0, 21.0, 8.0, 9.0, 0.8],
]


## `rock` is the material of the walls of the land.
func build(rock: ShaderMaterial) -> void:
	var paint := rock.duplicate() as ShaderMaterial
	paint.set_shader_parameter("depth_fade", 1.0)
	var mouth := _add(LandDressing.mesh_from_scene(MESH), Transform3D.IDENTITY, VISIBLE_TO)
	mouth.name = "Mouth"
	mouth.material_override = paint
	# As for the walls: a lighter level of detail casts the shadow.
	var caster := _add(mouth.mesh, Transform3D.IDENTITY, VISIBLE_TO)
	caster.name = "Shadow"
	caster.material_override = paint
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	caster.lod_bias = GorgeWalls.SHADOW_DETAIL
	mouth.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var body := StaticBody3D.new()
	body.collision_layer = GorgeWalls.LAYER_WORLD
	var shape := CollisionShape3D.new()
	shape.shape = mouth.mesh.create_trimesh_shape()
	body.add_child(shape)
	add_child(body)
	for row: Array in LEFT:
		var piece := String(row[0])
		var mesh := (
			LandDressing.mesh_from_scene(DRIFTWOOD)
			if piece == "driftwood"
			else KitLibrary.mesh(piece, 0)
		)
		var turn := Basis.from_euler(
			Vector3(deg_to_rad(row[4]), deg_to_rad(row[5]), deg_to_rad(row[6]))
		)
		var at := Vector3(row[1], LEDGE + float(row[2]), row[3])
		_add(mesh, Transform3D(turn.scaled(Vector3.ONE * float(row[7])), at), PROPS_VISIBLE_TO)


func _add(mesh: Mesh, at: Transform3D, visible_to: float) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.transform = at
	part.visibility_range_end = visible_to
	add_child(part)
	return part
