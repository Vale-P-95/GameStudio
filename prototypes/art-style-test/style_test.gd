class_name StyleTest
extends Node3D
## Scena di prova dello stile "libro illustrato vivo" (D-026, variante c) su un angolo di Stillmere.
##
## Costruisce da codice un lago basso con canneti, capanne, una torre storta e un proxy del Bonnacon,
## e permette di accendere e spegnere i tre ingredienti dello stile per misurarne il costo.
##
## Comandi: I e O contorno, Q qualità alta/partenza, G resa colori nuova/vecchia (`--grade=old`),
## P grana di carta, M materiale del libro o materiale standard, B benchmark automatico,
## A e D ruotano la camera. Da riga di comando (dopo `--`): `--benchmark` esegue il benchmark e chiude, `--models` mostra (con `--focus=0..2` inquadra uno) hodag, kappa e Tarantasio al posto del proxy,
## `--screenshot=<file.png>` salva una immagine e chiude,
## `--orbit=<radianti>` l'angolo della camera (1.57 = vista laterale), `--bench-frames=<N>` i fotogrammi per configurazione.

## Spessore del contorno dei modelli veri per metro di lato più lungo (kappa 1,5 m: 0,006 m).
const OUTLINE_PER_METER: float = 0.004
const SHADER_DIR: String = "res://assets/art/shaders/"
const REED_COUNT: int = 6000
const BENCH_WARMUP_FRAMES: int = 60
const BENCH_FRAMES: int = 600
const BENCH_FRAMES_ARG: String = "--bench-frames="

var _world_mat: ShaderMaterial
var _outline_mat: ShaderMaterial
var _post: ColorRect
var _camera: Camera3D
var _creature: Node3D
var _outline_nodes: Array[MeshInstance3D] = []
var _styled_nodes: Array[MeshInstance3D] = []
var _std_materials: Dictionary = {}
var _styled_materials: Dictionary = {}
var _orbit: float = 0.6
var _bench_config: int = -1
var _bench_samples: PackedFloat32Array = PackedFloat32Array()
var _bench_results: Array[String] = []
var _bench_warmup: int = 0
var _screenshot_path: String = ""
var _screenshot_wait: int = 0
var _auto_orbit: bool = true
var _bench_frames: int = BENCH_FRAMES
var _show_models: bool = false
var _env: Environment
var _sun: DirectionalLight3D
var _quality_high: bool = true
var _grade_new: bool = true
var _sky_mat: ProceduralSkyMaterial
var _grade_old_requested: bool = false
var _grade_mats: Array[ShaderMaterial] = []
var _bench_quality_high: bool = false
var _cam_radius: float = 9.0
var _cam_center: Vector3 = Vector3(0.0, 1.5, 4.0)


func _ready() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	_world_mat = _make_material("storybook_world.gdshader")
	_outline_mat = _make_material("ink_outline.gdshader")
	_build_environment()
	_build_terrain()
	_build_village()
	_build_reeds()
	_creature = _build_creature()
	_show_models = OS.get_cmdline_user_args().has("--models")
	_grade_old_requested = OS.get_cmdline_user_args().has("--grade=old")
	if _show_models:
		_creature.visible = false
		_build_creature_models()
		_cam_radius = 34.0
		for arg: String in OS.get_cmdline_user_args():
			if arg.begins_with("--focus="):
				_focus_model(int(arg.get_slice("=", 1)))
	_build_camera()
	_build_post()
	if _grade_old_requested:
		_apply_grade(false)
	var run_benchmark: bool = false
	for arg: String in OS.get_cmdline_user_args():
		if arg == "--benchmark":
			run_benchmark = true
		elif arg.begins_with("--screenshot="):
			_screenshot_path = arg.get_slice("=", 1)
			_screenshot_wait = 8
			_auto_orbit = false
		elif arg == "--bench-quality=high":
			_bench_quality_high = true
		elif arg == "--quality=off":
			_apply_quality(false)
		elif arg.begins_with("--orbit="):
			_orbit = float(arg.get_slice("=", 1))
		elif arg.begins_with(BENCH_FRAMES_ARG):
			_bench_frames = maxi(10, int(arg.get_slice("=", 1)))
	if run_benchmark:
		_start_benchmark()


func _process(delta: float) -> void:
	if _auto_orbit:
		_orbit += delta * 0.12
	_update_camera()
	if _bench_config >= 0:
		_bench_step(delta)
	if _screenshot_path != "":
		_screenshot_wait -= 1
		if _screenshot_wait <= 0:
			get_viewport().get_texture().get_image().save_png(_screenshot_path)
			get_tree().quit()


func _unhandled_key_input(event: InputEvent) -> void:
	var key: InputEventKey = event as InputEventKey
	if key == null or not key.pressed:
		return
	match key.keycode:
		KEY_I, KEY_O: _set_outline(not _outline_nodes[0].visible)
		KEY_P: _post.visible = not _post.visible
		KEY_Q: _apply_quality(not _quality_high)
		KEY_G: _apply_grade(not _grade_new)
		KEY_M: _set_world_material(not (_styled_nodes[0].material_override is ShaderMaterial))
		KEY_B: _start_benchmark()
		KEY_A: _orbit -= 0.15
		KEY_D: _orbit += 0.15


## Livello di qualità grafica (D-026, aumento moderato del 21/12/2026). `high` = ombre morbide su atlas 4096,
## MSAA 2x, anisotropico 8x, bagliore leggero sull'oro (SSAO tolta dopo la misura). `false` = valori di partenza (misurati il 20/12).
## Misura: il benchmark confronta la configurazione 3 (partenza) con la 4 (qualità alta) sullo stesso percorso.
func _apply_quality(high: bool) -> void:
	_quality_high = high
	RenderingServer.directional_shadow_atlas_set_size(4096 if high else 2048, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(
		RenderingServer.SHADOW_QUALITY_SOFT_HIGH if high else RenderingServer.SHADOW_QUALITY_SOFT_LOW
	)
	_sun.shadow_blur = 1.6 if high else 1.0
	var vp: Viewport = get_viewport()
	vp.msaa_3d = Viewport.MSAA_2X if high else Viewport.MSAA_DISABLED
	vp.anisotropic_filtering_level = Viewport.ANISOTROPY_8X if high else Viewport.ANISOTROPY_DISABLED
	# SSAO tolto il 21/12/2026: misurato +2,35 ms con tutto il resto (soglia +2 ms); si riprova solo se resta margine
	_env.ssao_enabled = false
	_env.ssao_radius = 1.2
	_env.ssao_intensity = 1.4
	_env.ssao_power = 1.6
	_env.glow_enabled = high
	_env.glow_intensity = 0.35
	_env.glow_bloom = 0.0
	_env.glow_hdr_threshold = 1.0


## Resa colori: `true` = grading del 22/12/2026 (più vivo, vicino ai render Higgsfield/Blender), `false` = quello del
## 20/12/2026 (opaco, per il confronto prima/dopo). Tasto `G`, oppure `--grade=old` da riga di comando.
func _apply_grade(new_look: bool) -> void:
	_grade_new = new_look
	_env.tonemap_mode = Environment.TONE_MAPPER_ACES if new_look else Environment.TONE_MAPPER_FILMIC
	_env.tonemap_exposure = 1.0
	_env.adjustment_enabled = new_look
	_env.adjustment_saturation = 1.1
	_env.adjustment_contrast = 1.05
	_env.ambient_light_energy = 1.0 if new_look else 0.8
	_env.fog_density = 0.005 if new_look else 0.012
	_env.fog_light_color = Color("#bcd2dc") if new_look else Color("#c9d4cf")
	_env.fog_sky_affect = 0.35 if new_look else 0.5
	_sun.light_energy = 1.15 if new_look else 1.0
	_sky_mat.sky_top_color = Color("#8fb4cc") if new_look else Color("#a7b8b4")
	_sky_mat.sky_horizon_color = Color("#f2e3bf") if new_look else Color("#e7d9b8")
	var sat: float = 1.25 if new_look else 1.0
	var shadow: Color = Color(0.64, 0.62, 0.84) if new_look else Color(0.50, 0.54, 0.68)
	var mid: Color = Color(1.0, 0.97, 0.94) if new_look else Color(0.86, 0.82, 0.78)
	var light: Color = Color(1.12, 1.05, 0.92) if new_look else Color(1.0, 0.96, 0.88)
	for mat: ShaderMaterial in _grade_mats:
		mat.set_shader_parameter("albedo_saturation", sat)
		mat.set_shader_parameter("shadow_tint", shadow)
		mat.set_shader_parameter("mid_tint", mid)
		mat.set_shader_parameter("light_tint", light)
		mat.set_shader_parameter("spec_strength", (0.45 if mat.has_meta("creature") else 0.12) if new_look else 0.0)
	var post: ShaderMaterial = _post.material as ShaderMaterial
	if post != null:
		post.set_shader_parameter("grain_strength", 0.035 if new_look else 0.07)
		post.set_shader_parameter("paper_mix", 0.07 if new_look else 0.22)
		post.set_shader_parameter("vignette", 0.12 if new_look else 0.28)
		post.set_shader_parameter("pigment", 0.30 if new_look else 0.35)


func _set_outline(enabled: bool) -> void:
	for node: MeshInstance3D in _outline_nodes:
		node.visible = enabled


func _set_world_material(styled: bool) -> void:
	for node: MeshInstance3D in _styled_nodes:
		node.material_override = _styled_materials[node] if styled else _std_materials[node]


func _make_material(shader_file: String) -> ShaderMaterial:
	var mat: ShaderMaterial = ShaderMaterial.new()
	mat.shader = load(SHADER_DIR + shader_file) as Shader
	return mat


func _tinted(color: Color) -> ShaderMaterial:
	var mat: ShaderMaterial = _world_mat.duplicate() as ShaderMaterial
	_grade_mats.append(mat)
	mat.set_shader_parameter("albedo_color", color)
	return mat


func _add_mesh(parent: Node3D, mesh: Mesh, color: Color, outlined: bool, pos: Vector3) -> MeshInstance3D:
	var node: MeshInstance3D = MeshInstance3D.new()
	node.mesh = mesh
	node.position = pos
	var mat: ShaderMaterial = _tinted(color)
	_styled_materials[node] = mat
	node.material_override = mat
	parent.add_child(node)
	_styled_nodes.append(node)
	var std: StandardMaterial3D = StandardMaterial3D.new()
	std.albedo_color = color
	std.roughness = 1.0
	_std_materials[node] = std
	if outlined:
		var line: MeshInstance3D = MeshInstance3D.new()
		line.mesh = mesh
		line.material_override = _outline_mat
		line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(line)
		_outline_nodes.append(line)
	return node


func _build_environment() -> void:
	var env: Environment = Environment.new()
	_env = env
	var sky_mat: ProceduralSkyMaterial = ProceduralSkyMaterial.new()
	_sky_mat = sky_mat
	sky_mat.sky_top_color = Color("#8fb4cc")
	sky_mat.sky_horizon_color = Color("#f2e3bf")
	sky_mat.ground_horizon_color = Color("#a7b8b4")
	sky_mat.ground_bottom_color = Color("#7e8f5a")
	var sky: Sky = Sky.new()
	sky.sky_material = sky_mat
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 1.0
	# Resa colori (22/12/2026): ACES dà contrasto e colori pieni, il Filmic li spegneva; regolazione finale leggera
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.0
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.1
	env.adjustment_contrast = 1.05
	env.fog_enabled = true
	env.fog_light_color = Color("#bcd2dc")
	env.fog_density = 0.005
	env.fog_sky_affect = 0.35
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	_sun = sun
	sun.rotation_degrees = Vector3(-28.0, 42.0, 0.0)
	sun.light_color = Color("#ffe9c4")
	sun.light_energy = 1.15
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 90.0
	add_child(sun)
	_apply_quality(true)


func _build_terrain() -> void:
	var noise: FastNoiseLite = FastNoiseLite.new()
	noise.frequency = 0.012
	var size: float = 240.0
	var steps: int = 120
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var step_len: float = size / float(steps)
	for z: int in steps:
		for x: int in steps:
			var corners: Array[Vector3] = []
			for o: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
				var px: float = (x + o.x) * step_len - size * 0.5
				var pz: float = (z + o.y) * step_len - size * 0.5
				var h: float = noise.get_noise_2d(px, pz) * 7.0 - 2.2
				corners.append(Vector3(px, h, pz))
			for idx: int in [0, 2, 1, 1, 2, 3]:
				st.set_color(Color.WHITE)
				st.add_vertex(corners[idx])
	st.generate_normals()
	var mesh: ArrayMesh = st.commit()
	_add_mesh(self, mesh, Color("#7e8f5a"), false, Vector3.ZERO)
	var water: PlaneMesh = PlaneMesh.new()
	water.size = Vector2(size, size)
	_add_mesh(self, water, Color("#8da6a6"), false, Vector3(0.0, -0.6, 0.0))


func _build_village() -> void:
	var hut_body: BoxMesh = BoxMesh.new()
	hut_body.size = Vector3(4.0, 2.4, 3.2)
	var roof: PrismMesh = PrismMesh.new()
	roof.size = Vector3(4.8, 1.8, 3.8)
	for i: int in 14:
		var pos: Vector3 = Vector3(-18.0 + i * 3.1 + sin(i * 2.3) * 2.0, 0.4, -14.0 + cos(i * 1.7) * 5.0)
		var hut: Node3D = Node3D.new()
		hut.position = pos
		hut.rotation.y = sin(i * 1.3) * 0.5
		add_child(hut)
		_add_mesh(hut, hut_body, Color("#a98b5f"), true, Vector3(0.0, 1.2, 0.0))
		_add_mesh(hut, roof, Color("#c9a961"), true, Vector3(0.0, 3.3, 0.0))
	var tower: BoxMesh = BoxMesh.new()
	tower.size = Vector3(2.2, 9.0, 2.2)
	var tower_node: MeshInstance3D = _add_mesh(self, tower, Color("#8a6c47"), true, Vector3(-6.0, 4.5, -22.0))
	tower_node.rotation_degrees.z = 7.0
	var tower_roof: PrismMesh = PrismMesh.new()
	tower_roof.size = Vector3(3.2, 2.2, 3.2)
	_add_mesh(self, tower_roof, Color("#c9a961"), true, Vector3(-6.6, 10.0, -22.0)).rotation_degrees.z = 7.0


func _build_reeds() -> void:
	var cone: CylinderMesh = CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = 0.07
	cone.height = 2.2
	cone.radial_segments = 4
	cone.rings = 1
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = cone
	mm.instance_count = REED_COUNT
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 20261220
	for i: int in REED_COUNT:
		var angle: float = rng.randf() * TAU
		var radius: float = 6.0 + rng.randf() * 40.0
		var tilt: Basis = Basis.from_euler(Vector3(rng.randf_range(-0.18, 0.18), rng.randf() * TAU, rng.randf_range(-0.18, 0.18)))
		var s: float = rng.randf_range(0.7, 1.5)
		mm.set_instance_transform(i, Transform3D(tilt.scaled(Vector3(s, s, s)), Vector3(cos(angle) * radius, 0.5, sin(angle) * radius + 8.0)))
	var inst: MultiMeshInstance3D = MultiMeshInstance3D.new()
	inst.multimesh = mm
	inst.material_override = _tinted(Color("#c9a961"))
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(inst)


## Proxy del Bonnacon fatto di forme semplici. La maschera di pagina sta nel colore dei vertici:
## R = 0 sulla parte posteriore (dimenticata dalla pagina), B = 0 sul corpo (coperto dalle barre).
func _build_creature() -> Node3D:
	var root: Node3D = Node3D.new()
	root.position = Vector3(0.0, 0.0, 4.0)
	add_child(root)
	var body: SphereMesh = SphereMesh.new()
	body.radius = 0.95
	body.height = 1.9
	var head: SphereMesh = SphereMesh.new()
	head.radius = 0.5
	head.height = 1.0
	var mane: SphereMesh = SphereMesh.new()
	mane.radius = 0.8
	mane.height = 1.2
	var leg: CapsuleMesh = CapsuleMesh.new()
	leg.radius = 0.2
	leg.height = 1.2
	_add_mesh(root, body, Color("#b98a4a"), true, Vector3(0.0, 1.45, 0.0)).scale = Vector3(0.95, 1.0, 1.55)
	_add_mesh(root, head, Color("#b98a4a"), true, Vector3(0.0, 1.55, -1.55))
	_add_mesh(root, mane, Color("#e6cf8c"), true, Vector3(0.0, 1.85, -1.1))
	for lx: float in [-0.5, 0.5]:
		for lz: float in [-0.85, 0.95]:
			_add_mesh(root, leg, Color("#7a5a32"), true, Vector3(lx, 0.6, lz))
	return root



## Carica i modelli veri (hodag, kappa, Tarantasio) con il materiale del libro e il contorno a inchiostro.
## Si legge il GLB a runtime (GLTFDocument) per non dipendere dall'importazione; la texture colore del modello
## diventa `albedo_tex` dello shader `storybook_world`.
func _build_creature_models() -> void:
	var entries: Array = [
		["res://assets/art/creatures/hodag/hodag.glb", Vector3(-12.0, 0.0, 4.0)],
		["res://assets/art/creatures/kappa/kappa.glb", Vector3(0.0, 0.0, 4.0)],
		["res://assets/art/creatures/tarantasio/tarantasio.glb", Vector3(14.0, 0.0, 4.0)],
	]
	for entry: Array in entries:
		var doc: GLTFDocument = GLTFDocument.new()
		var state: GLTFState = GLTFState.new()
		var err: int = doc.append_from_file(ProjectSettings.globalize_path(entry[0] as String), state)
		if err != OK:
			push_warning("Modello non caricato: %s (errore %d)" % [entry[0], err])
			continue
		var root: Node = doc.generate_scene(state)
		if root == null:
			continue
		var holder: Node3D = Node3D.new()
		holder.position = entry[1] as Vector3
		holder.add_child(root)
		add_child(holder)
		for mi: MeshInstance3D in _find_meshes(root):
			_style_model_mesh(mi)


## Inquadra un modello: 0 hodag, 1 kappa, 2 Tarantasio, altro = tutti.
func _focus_model(index: int) -> void:
	match index:
		0:
			_cam_center = Vector3(-12.0, 2.0, 4.0)
			_cam_radius = 13.0
		1:
			_cam_center = Vector3(0.0, 0.7, 4.0)
			_cam_radius = 4.5
		2:
			_cam_center = Vector3(14.0, 8.0, 4.0)
			_cam_radius = 42.0


func _find_meshes(node: Node) -> Array[MeshInstance3D]:
	var found: Array[MeshInstance3D] = []
	if node is MeshInstance3D:
		found.append(node as MeshInstance3D)
	for child: Node in node.get_children():
		found.append_array(_find_meshes(child))
	return found


func _style_model_mesh(mi: MeshInstance3D) -> void:
	var tex: Texture2D = null
	var src: StandardMaterial3D = mi.get_active_material(0) as StandardMaterial3D
	if src != null:
		tex = src.albedo_texture
	var mat: ShaderMaterial = _world_mat.duplicate() as ShaderMaterial
	_grade_mats.append(mat)
	mat.set_shader_parameter("albedo_tex", tex)
	mat.set_shader_parameter("albedo_color", Color.WHITE)
	mat.set_shader_parameter("spec_strength", 0.45 if _grade_new else 0.0)
	mat.set_meta("creature", true)
	mi.material_override = mat
	var line: MeshInstance3D = MeshInstance3D.new()
	line.mesh = mi.mesh
	# Lo spessore del contorno segue la taglia del modello: un kappa di 1,1 m con lo spessore di un Tarantasio sembra annerito
	var outline: ShaderMaterial = _outline_mat.duplicate() as ShaderMaterial
	var longest: float = maxf(mi.get_aabb().size.x, maxf(mi.get_aabb().size.y, mi.get_aabb().size.z))
	outline.set_shader_parameter("width", longest * OUTLINE_PER_METER)
	outline.set_shader_parameter("distance_gain", 0.002)
	line.material_override = outline
	line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.add_child(line)
	_outline_nodes.append(line)


func _build_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 55.0
	_camera.far = 400.0
	add_child(_camera)
	_update_camera()


func _update_camera() -> void:
	var center: Vector3 = _cam_center
	_camera.position = center + Vector3(sin(_orbit) * _cam_radius, 2.2, cos(_orbit) * _cam_radius)
	_camera.look_at(center)


func _build_post() -> void:
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	_post = ColorRect.new()
	_post.set_anchors_preset(Control.PRESET_FULL_RECT)
	_post.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_post.material = _make_material("paper_post.gdshader")
	layer.add_child(_post)


# Benchmark: cinque configurazioni, 600 fotogrammi ciascuna dopo 60 di riscaldamento (`--bench-frames=N` per cambiarli).
# 0 materiale standard, 1 libro, 2 libro + contorno, 3 libro + contorno + grana di carta, 4 = tutto più qualità alta (ombre morbide, MSAA 2x, bagliore). Con `--bench-quality=high` anche le configurazioni 0-3 girano a qualità alta.
func _start_benchmark() -> void:
	_auto_orbit = false
	_bench_results.clear()
	_enter_bench_config(0)


func _enter_bench_config(config: int) -> void:
	_bench_config = config
	_bench_samples = PackedFloat32Array()
	_bench_warmup = BENCH_WARMUP_FRAMES
	_set_world_material(config >= 1)
	_set_outline(config >= 2)
	_post.visible = config >= 3
	_apply_quality(config >= 4 or _bench_quality_high)


func _bench_step(delta: float) -> void:
	if _bench_warmup > 0:
		_bench_warmup -= 1
		return
	_bench_samples.append(delta * 1000.0)
	if _bench_samples.size() < _bench_frames:
		return
	var sorted: PackedFloat32Array = _bench_samples.duplicate()
	sorted.sort()
	var total: float = 0.0
	for s: float in _bench_samples:
		total += s
	var names: PackedStringArray = ["standard", "libro", "libro+contorno", "libro+contorno+carta", "tutto + qualità alta"]
	_bench_results.append("%-22s media %.2f ms  p95 %.2f ms" % [names[_bench_config], total / _bench_samples.size(), sorted[int(sorted.size() * 0.95)]])
	if _bench_config < 4:
		_enter_bench_config(_bench_config + 1)
		return
	_bench_config = -1
	var report: String = "Benchmark stile (%s, %s):\n%s" % [RenderingServer.get_video_adapter_name(), DisplayServer.window_get_size(), "\n".join(_bench_results)]
	print(report)
	var file: FileAccess = FileAccess.open("user://style_benchmark.txt", FileAccess.WRITE)
	if file != null:
		file.store_string(report + "\n")
	if "--benchmark" in OS.get_cmdline_user_args():
		get_tree().quit()
