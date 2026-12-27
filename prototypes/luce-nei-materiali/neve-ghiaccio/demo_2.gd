# PROTOTYPE - NOT FOR PRODUCTION
## Ice, three looks on the same pieces: today, round 1, round 2.
## `dump` writes the corners for cuoci_2.py; then `shots=a,b looks=oggi,giro1,giro2`.
extends "res://demo.gd"

const ICE_SHOTS := {
	"parete_controluce": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "controluce"],
	"parete_mattina": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "mattina"],
	"parete_laterale": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "laterale"],
	"parete_mezzogiorno": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "mezzogiorno"],
	"arco_controluce": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "controluce"],
	"arco_laterale": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "laterale"],
	"arco_mezzogiorno": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "mezzogiorno"],
	"arco_buio": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "buio"],
	"arco_notte": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "notte"],
	"arco_ombra": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "ombra"],
	"cristalli_controluce": [Vector3(100.5, 0.9, 3.3), Vector3(100.0, 0.95, 0.0), 44.0, "controluce"],
	"cristalli_mattina": [Vector3(100.5, 0.9, 3.3), Vector3(100.0, 0.95, 0.0), 44.0, "mattina"],
	"cristalli_mezzogiorno": [Vector3(100.5, 0.9, 3.3), Vector3(100.0, 0.95, 0.0), 44.0, "mezzogiorno"],
	"cristalli_passo": [Vector3(100.7, 0.9, 3.28), Vector3(100.0, 0.95, 0.0), 44.0, "mattina"],
	"ghiaccioli_controluce": [Vector3(120.3, 0.5, 2.6), Vector3(120.0, 1.05, 0.2), 40.0, "controluce"],
	"ghiaccioli_mattina": [Vector3(120.3, 0.5, 2.6), Vector3(120.0, 1.05, 0.2), 40.0, "mattina"],
	"ghiaccioli_mezzogiorno": [Vector3(120.3, 0.5, 2.6), Vector3(120.0, 1.05, 0.2), 40.0, "mezzogiorno"],
	"grotta_controluce": [Vector3(140.0, 1.7, 11.0), Vector3(140.0, 3.6, 0.0), 50.0, "controluce"],
	"grotta_laterale": [Vector3(140.0, 1.7, 11.0), Vector3(140.0, 3.6, 0.0), 50.0, "laterale"],
	"grotta_mezzogiorno": [Vector3(140.0, 1.7, 11.0), Vector3(140.0, 3.6, 0.0), 50.0, "mezzogiorno"],
	"lampada": [Vector3(100.5, 0.9, 3.3), Vector3(100.0, 0.95, 0.0), 44.0, "buio"],
}
const PIECES := {
	"floe_ice_arch": [60.0, 0.5], "floe_ice_crystals_a": [100.0, 0.2],
	"floe_icicle_ledge": [120.0, 0.2], "floe_ice_cave": [140.0, 0.6]
}

var _bodies: Dictionary[String, Array] = {"oggi": [], "giro1": [], "giro2": []}


func _ready() -> void:
	var wanted := {}
	for word in OS.get_cmdline_user_args():
		wanted[word.get_slice("=", 0)] = word.get_slice("=", 1).split(",") if "=" in word else []
	if wanted.has("dump"):
		_dump_all()
		get_tree().quit()
		return
	_build_light()
	_ground()
	for piece: String in PIECES:
		_piece(piece, Vector3(PIECES[piece][0], 0.0, 0.0), PIECES[piece][1])
	_mouth()
	for piece: String in PIECES:
		_second(piece, Vector3(PIECES[piece][0], 0.0, 0.0))
	_second("bocca", Vector3(80.0, 0.0, 0.0))
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(101.6, 1.4, 1.6)
	lamp.omni_range = 5.0
	lamp.light_color = Color("#FFB060")
	lamp.light_energy = 3.0
	add_child(lamp)
	var camera := Camera3D.new()
	add_child(camera)
	var folder := ProjectSettings.globalize_path("res://tmp_assets/shots2")
	DirAccess.make_dir_recursive_absolute(folder)
	for shot: String in wanted.get("shots", ICE_SHOTS.keys()):
		var set_up: Array = ICE_SHOTS[shot]
		camera.fov = set_up[2]
		camera.look_at_from_position(set_up[0], set_up[1])
		_light(set_up[3])
		var preset: Array = LIGHTS[set_up[3]]
		var warm := Color(preset[0]).srgb_to_linear() * float(preset[1]) * sin(deg_to_rad(preset[5]))
		# 0.85 = snow, 0.15 = share of the ground around that the piece does not shade itself.
		warm = warm * (0.0 if set_up[3] == "ombra" else 0.85 * 0.15)
		for made in _living:
			made.set_shader_parameter("snow_light", Vector3(warm.r, warm.g, warm.b))
		lamp.visible = shot == "lampada"
		for look: String in wanted.get("looks", _bodies.keys()):
			for other: String in _bodies:
				for body: MeshInstance3D in _bodies[other]:
					body.visible = other == look
			for i in 3:
				await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [folder, shot, look])
	print("done")
	get_tree().quit()


## The two snows of round 1 (cap by path field) stay out of it: every look wears the same cap.
func _stand(mesh: Mesh, at: Vector3, looks: Array) -> void:
	if not (looks[0] is Dictionary):
		super(mesh, at, looks)
		return
	var by_look: Dictionary = looks[0]
	if not by_look.has("economico") or (by_look["dopo"] as ShaderMaterial).shader.resource_path.contains("neve"):
		super(mesh, at, [by_look["prima"]])
		return
	for pair: Array in [["oggi", "prima"], ["giro1", "dopo"]]:
		_bodies[pair[0]].append(_body(mesh, at, by_look[pair[1]]))


func _body(mesh: Mesh, at: Vector3, material: Material) -> MeshInstance3D:
	var body := MeshInstance3D.new()
	body.mesh = mesh
	body.position = at
	body.material_override = material
	add_child(body)
	return body


func _ground() -> void:
	var floor_ := PlaneMesh.new()
	floor_.size = Vector2(800.0, 800.0)
	_stand(floor_, Vector3.ZERO, [_material("prima/neve_terreno", ["snow_albedo", "snow_normal"])])


func _mouth() -> void:
	_stand(load(ASSETS + "campo_bocca.res"), Vector3(80.0, 0.0, 0.0), [_ice_looks()])


## The piece with the bytes of cuoci_2.py: 40 bytes of numbers and 8 of light a corner.
func _second(key: String, at: Vector3) -> void:
	var bytes := FileAccess.get_file_as_bytes(ASSETS + "luce_%s_ice.bin" % key)
	var count := bytes.size() / 48
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	var paths := PackedByteArray()
	var edges := PackedByteArray()
	for i in count:
		var n := bytes.slice(i * 48, i * 48 + 40).to_float32_array()
		points.append(Vector3(n[0], n[1], n[2]))
		normals.append(Vector3(n[3], n[4], n[5]))
		colours.append(Color(n[6], n[7], n[8], n[9]))
		paths.append_array(bytes.slice(i * 48 + 40, i * 48 + 44))
		edges.append_array(bytes.slice(i * 48 + 44, i * 48 + 48))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colours
	arrays[Mesh.ARRAY_CUSTOM0] = paths
	arrays[Mesh.ARRAY_CUSTOM1] = edges
	var mesh := ArrayMesh.new()
	var flags := Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	flags |= Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
	var body := _body(mesh, at, _material("ghiaccio_2", ["ice_albedo", "ice_normal"]))
	# The shader sends the lit faces out of the shadow map: the back ones must be drawn there.
	body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	_bodies["giro2"].append(body)


func _dump_all() -> void:
	for piece: String in PIECES:
		var parts := _read_glb(ASSETS + piece + ".glb")
		for kind: String in parts:
			_dump("%s_%s" % [piece, kind], parts[kind])
	var all := {"at": PackedVector3Array(), "normal": PackedVector3Array(), "colour": PackedColorArray()}
	for part in DemoShapes.ice_mouth():
		for key: String in all:
			all[key].append_array(part[key])
	_dump("bocca_ice", all)


func _dump(key: String, part: Dictionary) -> void:
	var values := PackedFloat32Array()
	for i in part["at"].size():
		var p: Vector3 = part["at"][i]
		var n: Vector3 = part["normal"][i]
		var c: Color = part["colour"][i]
		values.append_array([p.x, p.y, p.z, n.x, n.y, n.z, c.r, c.g, c.b, c.a])
	var file := FileAccess.open(ASSETS + "facce_%s.bin" % key, FileAccess.WRITE)
	file.store_buffer(values.to_byte_array())
	print("dumped ", key, " ", part["at"].size())
