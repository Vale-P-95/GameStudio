# PROTOTYPE - NOT FOR PRODUCTION
## Snow and ice, today's shaders and the new ones under the same sun, camera and exposure.
## Arguments after `--`: `shots=a,b` some of SHOTS, `looks=prima,dopo,economico`, `keep` to
## leave the window open, `bake` to redo the path fields.
extends Node3D

const ASSETS := "res://tmp_assets/"
## Light presets of the Floe (floe_light_presets.json): colour, energy, ambient, its energy,
## exposure, height and heading of the sun (degrees; 0 = behind the camera).
const LIGHTS := {
	"controluce": ["#FFA45A", 2.1, "#6682CC", 0.84, 1.15, 11.0, 168.0],
	"laterale": ["#FFE2B8", 1.7, "#86A4D0", 0.6, 1.0, 24.0, -82.0],
	"mezzogiorno": ["#FFE2B8", 1.7, "#86A4D0", 0.6, 0.95, 62.0, 14.0],
	"notte": ["#9CB8E8", 0.42, "#34507C", 0.7, 1.1, 35.0, 160.0],
	"mattina": ["#FFE2B8", 1.7, "#86A4D0", 0.6, 1.0, 24.0, 160.0],
	"buio": ["#9CB8E8", 0.0, "#34507C", 0.0, 1.1, 35.0, 160.0],
	"ombra": ["#FFA45A", 2.1, "#6682CC", 0.84, 1.15, 11.0, 168.0],
}
## Eye, target, field of view, light.
const SHOTS := {
	"neve_controluce": [Vector3(-0.9, 1.15, 4.0), Vector3(0.15, 0.3, 0.0), 46.0, "controluce"],
	"neve_laterale": [Vector3(-0.9, 1.15, 4.0), Vector3(0.15, 0.3, 0.0), 46.0, "laterale"],
	"neve_mezzogiorno": [Vector3(-0.9, 1.15, 4.0), Vector3(0.15, 0.3, 0.0), 46.0, "mezzogiorno"],
	"neve_notte": [Vector3(-0.9, 1.15, 4.0), Vector3(0.15, 0.3, 0.0), 46.0, "notte"],
	"neve_ombra": [Vector3(-0.9, 1.15, 4.0), Vector3(0.15, 0.3, 0.0), 46.0, "ombra"],
	"buca_laterale": [Vector3(0.6, 1.25, 2.6), Vector3(1.05, 0.0, 1.2), 42.0, "laterale"],
	"cornice_controluce": [Vector3(20.5, 0.75, 3.2), Vector3(20.0, 0.55, 0.0), 44.0, "controluce"],
	"cornice_laterale": [Vector3(20.5, 0.75, 3.2), Vector3(20.0, 0.55, 0.0), 44.0, "laterale"],
	"roccia_controluce": [Vector3(30.6, 1.5, 6.2), Vector3(30.0, 1.0, 0.0), 44.0, "controluce"],
	"arco_controluce": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "controluce"],
	"arco_laterale": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "laterale"],
	"arco_mezzogiorno": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "mezzogiorno"],
	"arco_notte": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "notte"],
	"arco_ombra": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "ombra"],
	"arco_buio": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "buio"],
	"arco_mattina": [Vector3(61.0, 1.7, 13.0), Vector3(60.0, 2.9, 0.0), 50.0, "mattina"],
	"parete_mattina": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "mattina"],
	"cristalli_mattina": [Vector3(100.4, 1.0, 4.4), Vector3(100.0, 0.85, 0.0), 44.0, "mattina"],
	"neve_mattina": [Vector3(-0.9, 1.15, 4.0), Vector3(0.15, 0.3, 0.0), 46.0, "mattina"],
	"cornice_mattina": [Vector3(20.5, 0.75, 3.2), Vector3(20.0, 0.55, 0.0), 44.0, "mattina"],
	"parete_controluce": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "controluce"],
	"parete_laterale": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "laterale"],
	"parete_mezzogiorno": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "mezzogiorno"],
	"parete_notte": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "notte"],
	"parete_ombra": [Vector3(80.6, 1.5, 6.0), Vector3(80.0, 1.65, 0.0), 44.0, "ombra"],
	"cristalli_controluce": [Vector3(100.4, 1.0, 4.4), Vector3(100.0, 0.85, 0.0), 44.0, "controluce"],
	"cristalli_mezzogiorno": [Vector3(100.4, 1.0, 4.4), Vector3(100.0, 0.85, 0.0), 44.0, "mezzogiorno"],
}
## Metres: where light has fallen to a third, full scale of the bytes, longest edge.
const SNOW_BAKE := [0.3, 1.2, 0.16]
const ICE_BAKE := [0.35, 1.6, 0.3]
## One metre of snow stops the light of this many metres of ice.
const SNOW_IN_ICE := 40.0

var _pictures: Dictionary[String, Texture2D] = {}
var _sun := DirectionalLight3D.new()
var _wall := MeshInstance3D.new()
var _environment := Environment.new()
## Every surface that changes: [MeshInstance3D, surface, {look: material}].
var _dressed: Array = []
var _living: Array[ShaderMaterial] = []
var _again := false


func _ready() -> void:
	var wanted := {}
	for word in OS.get_cmdline_user_args():
		wanted[word.get_slice("=", 0)] = word.get_slice("=", 1).split(",") if "=" in word else []
	_again = wanted.has("bake")
	_build_light()
	_build_snow()
	_build_ice()
	var shots: Array = wanted.get("shots", SHOTS.keys())
	var looks: Array = wanted.get("looks", ["prima", "dopo", "economico"])
	var camera := Camera3D.new()
	add_child(camera)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tmp_assets/shots"))
	for shot: String in shots:
		var set_up: Array = SHOTS[shot]
		camera.fov = set_up[2]
		camera.look_at_from_position(set_up[0], set_up[1])
		_light(set_up[3])
		for look: String in looks:
			_wear(look)
			for i in 3:
				await RenderingServer.frame_post_draw
			var path := "res://tmp_assets/shots/%s_%s.png" % [shot, look]
			get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(path))
			print("saved ", path)
	if not wanted.has("keep"):
		get_tree().quit()


func _picture(name_: String) -> Texture2D:
	if not _pictures.has(name_):
		var image := Image.load_from_file(ProjectSettings.globalize_path(ASSETS + name_ + ".webp"))
		image.generate_mipmaps()
		_pictures[name_] = ImageTexture.create_from_image(image)
	return _pictures[name_]


func _build_light() -> void:
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sun.directional_shadow_max_distance = 26.0
	_sun.shadow_blur = 1.0
	add_child(_sun)
	# A cliff out of sight between the sun and the scene, for the full shade.
	var slab := BoxMesh.new()
	slab.size = Vector3(400.0, 60.0, 1.0)
	_wall.mesh = slab
	_wall.position = Vector3(50.0, 0.0, -9.0)
	_wall.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(_wall)
	_environment.background_mode = Environment.BG_COLOR
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.tonemap_white = 4.0
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)


func _light(preset: String) -> void:
	var p: Array = LIGHTS[preset]
	var up := deg_to_rad(p[5])
	var turn := deg_to_rad(p[6])
	var to_sun := Vector3(sin(turn) * cos(up), sin(up), cos(turn) * cos(up))
	_sun.look_at_from_position(Vector3.ZERO, -to_sun)
	_sun.light_color = Color(p[0])
	_sun.light_energy = p[1]
	_wall.visible = preset == "ombra"
	var ambient := Color(p[2])
	_environment.ambient_light_color = ambient
	_environment.ambient_light_energy = p[3]
	_environment.background_color = ambient.lerp(Color(p[0]), 0.35 if preset == "controluce" else 0.1)
	if preset == "notte":
		_environment.background_color = Color("#1D3552")
	elif preset == "buio":
		_environment.background_color = Color.BLACK
	_environment.tonemap_exposure = p[4]
	var sky := ambient.srgb_to_linear() * float(p[3])
	for made in _living:
		made.set_shader_parameter("to_sun", to_sun)
		made.set_shader_parameter("sky_light", Vector3(sky.r, sky.g, sky.b))


func _wear(look: String) -> void:
	for row: Array in _dressed:
		var by_look: Dictionary = row[2]
		(row[0] as MeshInstance3D).set_surface_override_material(
			row[1], by_look.get(look, by_look["dopo"])
		)


func _material(path: String, textures: Array, values := {}) -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = load("res://%s.gdshader" % path)
	for name_: String in textures:
		made.set_shader_parameter(name_, _picture(name_))
	for key: String in values:
		made.set_shader_parameter(key, values[key])
	if not path.begins_with("prima/"):
		_living.append(made)
	return made


func _stand(mesh: Mesh, at: Vector3, looks: Array) -> void:
	var body := MeshInstance3D.new()
	body.mesh = mesh
	body.position = at
	add_child(body)
	for i in looks.size():
		if looks[i] is Dictionary:
			_dressed.append([body, i, looks[i]])
		else:
			body.set_surface_override_material(i, looks[i])


func _snow_looks(before: Material) -> Dictionary:
	var made := {"prima": before}
	for cheap: bool in [false, true]:
		made["economico" if cheap else "dopo"] = _material(
			"neve_corpo", ["snow_albedo"], {"span": SNOW_BAKE[1], "cheap": cheap}
		)
	return made


func _ice_looks() -> Dictionary:
	var both := ["ice_albedo", "ice_normal"]
	return {
		"prima": _material("prima/floe_ice", both),
		"dopo": _material("ghiaccio", both, {"span": ICE_BAKE[1]}),
		"economico": _material("ghiaccio", both, {"span": ICE_BAKE[1], "cheap": true}),
	}


## The mesh of `key` with its path field, from the last run if there is one.
func _baked(key: String, make: Callable) -> ArrayMesh:
	var path := ASSETS + "campo_%s.res" % key
	if not _again and FileAccess.file_exists(path):
		return load(path)
	var start := Time.get_ticks_msec()
	var made: ArrayMesh = make.call()
	ResourceSaver.save(made, path)
	var count := 0
	for i in made.get_surface_count():
		count += made.surface_get_array_len(i)
	print("baked %s: %d corners, %.1f s" % [key, count, (Time.get_ticks_msec() - start) / 1000.0])
	return made


func _bake_one(corners: Dictionary, numbers: Array) -> ArrayMesh:
	var bake := PathBake.new([PathBake.Shell.new(corners["at"])] as Array[PathBake.Shell])
	return bake.dress(PathBake.split(corners, numbers[2]), numbers[0], numbers[1])


func _build_snow() -> void:
	var before := _material("prima/neve_terreno", ["snow_albedo", "snow_normal"])
	var image := DemoShapes.height_image()
	var after := _material(
		"neve_campo", ["snow_albedo", "snow_normal"],
		{
			"heights": ImageTexture.create_from_image(image), "field_size": DemoShapes.FIELD,
			"field_texel": DemoShapes.FIELD / DemoShapes.CELLS
		}
	)
	_stand(DemoShapes.snowfield(image), Vector3.ZERO, [{"prima": before, "dopo": after}])
	var cornice := _baked("cornice", func() -> ArrayMesh: return _bake_one(DemoShapes.cornice(), SNOW_BAKE))
	_stand(cornice, Vector3(20.0, 0.0, 0.0), [_snow_looks(before)])
	# Plain ground under the pieces; it wears the snow of today in every look.
	for strip: Array in [[-300, -4, -300, 300], [4, 400, -300, 300], [-4, 4, -300, -4], [-4, 4, 4, 300]]:
		var floor_ := PlaneMesh.new()
		floor_.size = Vector2(strip[1] - strip[0], strip[3] - strip[2])
		_stand(floor_, Vector3((strip[0] + strip[1]) * 0.5, 0.0, (strip[2] + strip[3]) * 0.5), [before])
	_piece("floe_snow_rock_a", Vector3(30.0, 0.0, 0.0), SNOW_BAKE[2])


func _build_ice() -> void:
	_piece("floe_ice_arch", Vector3(60.0, 0.0, 0.0), 0.5)
	_piece("floe_ice_crystals_a", Vector3(100.0, 0.0, 0.0), 0.2)
	var mouth := _baked("bocca", func() -> ArrayMesh:
		var shells: Array[PathBake.Shell] = []
		var all := {"at": PackedVector3Array(), "normal": PackedVector3Array(), "colour": PackedColorArray()}
		for part in DemoShapes.ice_mouth():
			shells.append(PathBake.Shell.new(part["at"]))
			for key: String in all:
				all[key].append_array(part[key])
		return PathBake.new(shells).dress(PathBake.split(all, ICE_BAKE[2]), ICE_BAKE[0], ICE_BAKE[1])
	)
	_stand(mouth, Vector3(80.0, 0.0, 0.0), [_ice_looks()])


## A piece of the game: its ice, its snow and its rock block each other's light.
func _piece(label: String, at: Vector3, limit: float) -> void:
	var parts := _read_glb(ASSETS + label + ".glb")
	for kind: String in parts:
		if kind == "rock":
			var mesh := ArrayMesh.new()
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = parts[kind]["at"]
			arrays[Mesh.ARRAY_NORMAL] = parts[kind]["normal"]
			arrays[Mesh.ARRAY_COLOR] = parts[kind]["colour"]
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			_stand(mesh, at, [_material("prima/floe_rock", ["rock_albedo", "rock_normal", "snow_albedo"])])
			continue
		var numbers := SNOW_BAKE if kind == "snow" else ICE_BAKE
		var make := func() -> ArrayMesh:
			var shells: Array[PathBake.Shell] = []
			for other: String in parts:
				var weight := 1.0
				if other == "rock":
					weight = PathBake.OPAQUE
				elif other == "snow" and kind == "ice":
					weight = SNOW_IN_ICE
				elif other == "ice" and kind == "snow":
					weight = 1.0 / SNOW_IN_ICE
				shells.append(PathBake.Shell.new(parts[other]["at"], weight))
			return PathBake.new(shells).dress(PathBake.split(parts[kind], limit), numbers[0], numbers[1])
		var mesh := _baked("%s_%s" % [label, kind], make)
		if kind == "ice":
			_stand(mesh, at, [_ice_looks()])
		else:
			# Today the caps wear the kit atlas (kit_surface.gdshader: plain Burley light).
			var kit := StandardMaterial3D.new()
			kit.albedo_color = Color(0.86, 0.92, 1.0)
			kit.vertex_color_use_as_albedo = true
			kit.roughness = 0.9
			kit.metallic_specular = 0.3
			_stand(mesh, at, [_snow_looks(kit)])


func _read_glb(path: String) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	var bytes := file.get_buffer(file.get_length())
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	document.append_from_buffer(bytes, ProjectSettings.globalize_path(ASSETS), state)
	var scene := document.generate_scene(state)
	var parts := {}
	for node in scene.find_children("*", "", true, false):
		var mesh: Mesh = null
		if node is ImporterMeshInstance3D:
			mesh = (node as ImporterMeshInstance3D).mesh.get_mesh()
		elif node is MeshInstance3D:
			mesh = (node as MeshInstance3D).mesh
		if mesh == null:
			continue
		for i in mesh.get_surface_count():
			var name_ := mesh.surface_get_material(i).resource_name
			var kind: String = {
				"M_HP_FloeIce": "ice", "M_HP_FloeRock": "rock", "M_HP_HouseKit": "snow"
			}.get(name_, "")
			if kind == "":
				continue
			if not parts.has(kind):
				parts[kind] = {
					"at": PackedVector3Array(), "normal": PackedVector3Array(), "colour": PackedColorArray()
				}
			var arrays := mesh.surface_get_arrays(i)
			for k: int in arrays[Mesh.ARRAY_INDEX]:
				parts[kind]["at"].append((node as Node3D).transform * arrays[Mesh.ARRAY_VERTEX][k])
				parts[kind]["normal"].append(arrays[Mesh.ARRAY_NORMAL][k])
				parts[kind]["colour"].append(arrays[Mesh.ARRAY_COLOR][k])
	scene.free()
	return parts
