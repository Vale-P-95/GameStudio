# PROTOTYPE - NOT FOR PRODUCTION
## Shoots the same head under the shader of today and under the light in the skin, with the same
## camera, sun and exposure. Arguments after `--`:
##   subject=wren|camazotz|forms  looks=before,after,sg  shots=side,ear,...  scale=1.0  out=<dir>
##   art=<folder assets/art of the game with the LFS files>
extends Node3D

const FIRST := "res://shaders/"
## Sun colour, energy, elevation; ambient colour, energy; exposure (day_cycle of Stillmere).
const HOURS := {
	"noon": ["#FFD89C", 1.7, 62.0, "#929EC0", 0.52, 0.82],
	"day": ["#FFC480", 1.65, 34.0, "#8D8DB6", 0.5, 0.95],
	"low": ["#FFB074", 1.2, 13.0, "#A093A6", 0.62, 1.2],
	"night": ["#9FB4E0", 0.35, 40.0, "#4A5A86", 0.6, 1.3],
}
## Hour, bearing of the sun, camera (from the point looked at), point, vertical angle, wall.
const SHOTS := {
	"wren":
	{
		"side": ["day", 88.0, Vector3(0.22, 0.02, 0.85), Vector3(0.0, 1.525, 0.06), 18.0, false],
		"noon": ["noon", 12.0, Vector3(0.0, 0.0, 0.9), Vector3(0.0, 1.525, 0.06), 18.0, false],
		"ear": ["low", 158.0, Vector3(0.62, 0.03, 0.55), Vector3(0.07, 1.525, 0.03), 11.0, false],
		"nose": ["day", 100.0, Vector3(0.12, -0.02, 0.6), Vector3(0.0, 1.505, 0.1), 9.0, false],
		"back_ear": ["low", 20.0, Vector3(0.42, 0.02, -0.5), Vector3(0.09, 1.505, 0.02), 9.0, false],
		"bare_ear": ["low", 150.0, Vector3(0.3, 0.0, 0.6), Vector3(0.085, 1.51, 0.03), 9.0, false],
		"shade": ["day", 88.0, Vector3(0.22, 0.02, 0.85), Vector3(0.0, 1.525, 0.06), 18.0, true],
		"night": ["night", 60.0, Vector3(0.22, 0.02, 0.85), Vector3(0.0, 1.525, 0.06), 18.0, false],
		"brim": ["noon", 40.0, Vector3(0.2, 0.0, 0.85), Vector3(0.0, 1.525, 0.06), 18.0, false],
		"hands": ["low", 175.0, Vector3(0.05, 0.05, 0.8), Vector3(0.36, 0.86, 0.06), 17.0, false],
	},
	"camazotz":
	{
		"wing": ["low", 172.0, Vector3(0.5, 0.0, 2.6), Vector3(-0.45, 0.85, 0.0), 24.0, false],
		"back": ["low", 172.0, Vector3(0.3, -0.2, 5.4), Vector3(0.0, 1.25, 0.0), 26.0, false],
		"ears": ["low", 165.0, Vector3(0.2, 0.1, 2.4), Vector3(0.0, 1.95, 0.0), 20.0, false],
		"side": ["day", 85.0, Vector3(0.6, 0.1, 2.6), Vector3(0.0, 1.75, 0.0), 24.0, false],
		"noon": ["noon", 12.0, Vector3(0.0, 0.1, 5.4), Vector3(0.0, 1.2, 0.0), 26.0, false],
		"shade": ["low", 172.0, Vector3(0.3, -0.2, 5.4), Vector3(0.0, 1.25, 0.0), 26.0, true],
	},
}
## Plain shapes of a few millimetres: ball, finger, wedge from 1 to 12 mm, horn.
const FORMS_SHOTS := {
	"behind": ["low", 180.0, Vector3(0.0, 0.0, 0.32), Vector3(0.0, 0.0, 0.0), 15.0, false],
	"beside": ["day", 90.0, Vector3(0.0, 0.0, 0.32), Vector3(0.0, 0.0, 0.0), 15.0, false],
}
const WREN_SKIN: PackedInt32Array = [8, 7, 11, 12, 3]
const WREN_BLOCK: PackedInt32Array = [9, 10]
const SHADE_SKIN := Color(0.72, 0.68, 0.72)

var _args := {}
var _sun := DirectionalLight3D.new()
var _camera := Camera3D.new()
var _env := Environment.new()
var _wall := MeshInstance3D.new()
var _body: MeshInstance3D
var _scale := 1.0


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=", true, 1)
		_args[pair[0]] = pair[1] if pair.size() > 1 else ""
	_scale = float(_args.get("scale", "1.0"))
	_stage()
	var subject: String = _args.get("subject", "wren")
	_load(subject)
	var out: String = _args.get("out", "user://")
	var looks: PackedStringArray = (_args.get("looks", "before,after") as String).split(",")
	var shots: Dictionary = FORMS_SHOTS if subject == "forms" else SHOTS[subject]
	var wanted: PackedStringArray = (_args.get("shots", ",".join(shots.keys())) as String).split(",")
	for look in looks:
		_paint(subject, look)
		for shot in wanted:
			_aim(shots[shot])
			for i in 5:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var path := "%s/%s_%s_%s.png" % [out, subject, shot, look]
			get_viewport().get_texture().get_image().save_png(path)
			print("saved ", path)
	get_tree().quit()


func _stage() -> void:
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	_sun.directional_shadow_max_distance = 140.0
	_sun.directional_shadow_split_1 = 0.07
	_sun.directional_shadow_split_2 = 0.18
	_sun.directional_shadow_split_3 = 0.45
	_sun.shadow_normal_bias = 1.6
	_sun.shadow_blur = 1.6
	add_child(_sun)
	add_child(_camera)
	_camera.near = 0.05
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.tonemap_white = 4.0
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.background_mode = Environment.BG_COLOR
	var world := WorldEnvironment.new()
	world.environment = _env
	add_child(world)
	var box := BoxMesh.new()
	box.size = Vector3(8.0, 8.0, 0.3)
	_wall.mesh = box
	_wall.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(_wall)


func _aim(shot: Array) -> void:
	var hour: Array = HOURS[shot[0]]
	var turn := deg_to_rad(float(_args.get("turn", shot[1])))
	var up := deg_to_rad(hour[2])
	var to_sun := Vector3(sin(turn) * cos(up), sin(up), cos(turn) * cos(up))
	_sun.basis = Basis.looking_at(-to_sun, Vector3.UP)
	_sun.light_color = Color(hour[0])
	_sun.light_energy = hour[1]
	RenderingServer.global_shader_parameter_set(&"sun_glint", Vector4(to_sun.x, to_sun.y, to_sun.z, 0.5))
	_env.ambient_light_color = Color(hour[3])
	_env.ambient_light_energy = hour[4]
	_env.tonemap_exposure = hour[5]
	_env.background_color = Color(hour[3]).darkened(0.35)
	var at: Vector3 = shot[3]
	_camera.position = at + shot[2]
	_camera.look_at(at)
	_camera.fov = shot[4]
	_wall.visible = shot[5]
	_wall.position = at + to_sun * 3.0
	_wall.basis = _sun.basis


func _forms() -> ArrayMesh:
	var ball := SphereMesh.new()
	ball.radius = 0.012
	ball.height = 0.024
	var finger := CapsuleMesh.new()
	finger.radius = 0.0065
	finger.height = 0.055
	finger.radial_segments = 40
	finger.rings = 24
	var horn := CylinderMesh.new()
	horn.top_radius = 0.0003
	horn.bottom_radius = 0.009
	horn.height = 0.055
	horn.rings = 30
	var box := BoxMesh.new()
	box.size = Vector3(0.05, 0.05, 1.0)
	box.subdivide_width = 40
	box.subdivide_height = 40
	var wedge := box.get_mesh_arrays()
	var points: PackedVector3Array = wedge[Mesh.ARRAY_VERTEX]
	for i in points.size():
		points[i].z *= lerpf(0.001, 0.012, points[i].x / 0.05 + 0.5)
	wedge[Mesh.ARRAY_VERTEX] = points
	var made := ArrayMesh.new()
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.86, 0.66, 0.55)
	paint.roughness = 0.6
	var at := -0.058
	for arrays: Array in [ball.get_mesh_arrays(), finger.get_mesh_arrays(), wedge, horn.get_mesh_arrays()]:
		var moved: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in moved.size():
			moved[i].x += at
		arrays[Mesh.ARRAY_VERTEX] = moved
		at += 0.026 if made.get_surface_count() == 0 else 0.042
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		made.surface_set_material(made.get_surface_count() - 1, paint)
	return made


func _load(subject: String) -> void:
	if subject == "forms":
		_body = MeshInstance3D.new()
		var shapes := _forms()
		var each := PackedInt32Array([0, 1, 2, 3])
		_body.mesh = SkinBake.attach(shapes, each, SkinBake.bake(shapes, each, PackedInt32Array(), 1.05 * _scale, 60.0, 1.0))
		add_child(_body)
		return
	var art: String = _args.get("art", ProjectSettings.globalize_path("res://../../../assets/art"))
	var file := "3d/characters/wren/outfits/wren_outfit_default.glb"
	if subject == "camazotz":
		file = "creatures/camazotz/camazotz_LOD1.glb"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(art.path_join(file), state, 8) != OK:
		push_error("model not found under " + art)
		get_tree().quit(1)
		return
	var root := doc.generate_scene(state)
	add_child(root)
	_body = root.find_children("*", "MeshInstance3D", true, false)[0]
	var skin: PackedInt32Array = WREN_SKIN if subject == "wren" else PackedInt32Array([0])
	var block: PackedInt32Array = (PackedInt32Array([9]) if _args.has("bare") else WREN_BLOCK) if subject == "wren" else PackedInt32Array()
	var thin := float(_args.get("thin", "1.0" if subject == "wren" else "0.12"))
	# The head of Wren is one bone: the bake may see all of it. On a body the step of the shader.
	var near := 400.0 if subject == "wren" else 60.0
	var red := 1.05 * _scale
	var kept := "user://%s%s_%.2f_%.2f.bin" % [subject, "_bare" if _args.has("bare") else "", _scale, thin]
	var bytes: Array[PackedByteArray] = []
	if FileAccess.file_exists(kept):
		bytes.assign(FileAccess.open(kept, FileAccess.READ).get_var())
	else:
		var since := Time.get_ticks_msec()
		bytes = SkinBake.bake(_body.mesh, skin, block, red, near, thin)
		print("baked in ", Time.get_ticks_msec() - since, " ms")
		FileAccess.open(kept, FileAccess.WRITE).store_var(bytes)
	_body.mesh = SkinBake.attach(_body.mesh, skin, bytes)
	if _args.has("bare"):
		_shave()


## The head without its loose locks, to look at the ear alone.
func _shave() -> void:
	var made := ArrayMesh.new()
	var whole: ArrayMesh = _body.mesh
	for s in whole.get_surface_count():
		var called := whole.surface_get_material(s).resource_name
		if called.ends_with("_Locks_Hair"):
			continue
		var shape: int = whole.surface_get_format(s) & (Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, whole.surface_get_arrays(s), [], {}, shape)
		made.surface_set_material(made.get_surface_count() - 1, whole.surface_get_material(s))
	_body.mesh = made


func _paint(subject: String, look: String) -> void:
	var folder := FIRST + ("before/" if look == "before" else "after/")
	for s in _body.mesh.get_surface_count():
		var plain := _body.mesh.surface_get_material(s) as BaseMaterial3D
		var paint := _wren(plain, folder) if subject == "wren" else _creature(plain, folder)
		if look != "before":
			paint.set_shader_parameter(&"flesh_scale", _scale)
			paint.set_shader_parameter(&"bake_length", 1.05 * _scale)
			paint.set_shader_parameter(&"flesh_model", 1 if look == "sg" else 0)
			for key: String in _args:
				if key.begins_with("u_"):
					paint.set_shader_parameter(key.substr(2), float(_args[key]))
		_body.set_surface_override_material(s, paint)


## The same choices as WrenLook.painted.
func _wren(plain: BaseMaterial3D, folder: String) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	var kind := "body"
	var called := plain.resource_name
	if called.ends_with("_Skin_Head"):
		kind = "skin"
	elif called.ends_with("_Eyes_Head"):
		kind = "eye"
	elif called.ends_with("_Face_Head") or called.ends_with("_Locks_Hair"):
		kind = "hair"
	var file := "wren_%s.gdshader" % kind
	if folder.ends_with("after/"):
		if called.ends_with("_Mani"):
			file = "wren_hand.gdshader"
		elif kind == "body" or kind == "eye":
			folder = FIRST + "before/"
	paint.shader = load(folder + file)
	paint.set_shader_parameter(&"tint", plain.albedo_color)
	paint.set_shader_parameter(&"roughness", plain.roughness)
	paint.set_shader_parameter(&"metallic", plain.metallic)
	paint.set_shader_parameter(&"shine", plain.metallic_specular)
	paint.set_shader_parameter(&"relief", plain.normal_scale)
	paint.set_shader_parameter(&"base_tex", plain.albedo_texture)
	if plain.normal_enabled and plain.normal_texture != null:
		paint.set_shader_parameter(&"relief_tex", plain.normal_texture)
	if plain.roughness_texture != null:
		paint.set_shader_parameter(&"orm_tex", plain.roughness_texture)
	if plain.ao_enabled and plain.ao_texture != null:
		paint.set_shader_parameter(&"occlusion_tex", plain.ao_texture)
	if kind == "body" or kind == "hair":
		var line := ShaderMaterial.new()
		line.shader = load(FIRST + "before/wren_ink.gdshader")
		line.set_shader_parameter(&"hair_only", kind == "hair")
		line.set_shader_parameter(&"skin", plain.albedo_texture)
		paint.next_pass = line
	match kind:
		"body":
			paint.set_shader_parameter(&"shade_tint", Color(0.68, 0.65, 0.72))
		"skin", "hair":
			paint.set_shader_parameter(&"wrap", 0.35)
			paint.set_shader_parameter(&"blush_edge", Color(0.07, 0.03, 0.025))
			paint.set_shader_parameter(&"shade_tint", SHADE_SKIN)
			paint.set_shader_parameter(&"hair_shade_tint", Color(0.66, 0.62, 0.68))
			paint.set_shader_parameter(&"all_hair", 1.0 if called.ends_with("_Locks_Hair") else 0.0)
			if kind == "skin":
				var image := Image.load_from_file("res://shaders/before/wren_socket_gain.png")
				paint.set_shader_parameter(&"socket_gain", ImageTexture.create_from_image(image))
		"eye":
			paint.set_shader_parameter(&"shade_tint", Color(0.82, 0.76, 0.76))
	return paint


## The same choices as CreaturePaint.painted.
func _creature(plain: BaseMaterial3D, folder: String) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = load(folder + "creature_paint_thin.gdshader")
	paint.set_shader_parameter(&"tint", plain.albedo_color)
	paint.set_shader_parameter(&"roughness", plain.roughness)
	paint.set_shader_parameter(&"relief", plain.normal_scale)
	if plain.albedo_texture != null:
		paint.set_shader_parameter(&"skin_tex", plain.albedo_texture)
		paint.set_shader_parameter(&"relief_tex", plain.normal_texture)
		paint.set_shader_parameter(&"orm_tex", plain.roughness_texture)
	paint.set_shader_parameter(&"occlusion", 1.0 if plain.ao_enabled else 0.0)
	return paint
