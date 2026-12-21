class_name StyleTest
extends Node3D
## Scena di prova dello stile "libro illustrato vivo" (D-026, variante c) su un angolo di Stillmere.
##
## Costruisce da codice un lago basso con canneti, capanne, una torre storta e un proxy del Bonnacon,
## e permette di accendere e spegnere i tre ingredienti dello stile per misurarne il costo.
##
## Comandi: 1-4 stato della pagina (intera, tagliata, redatta, corretta), I e O contorno,
## P grana di carta, M materiale del libro o materiale standard, B benchmark automatico,
## A e D ruotano la camera. Da riga di comando (dopo `--`): `--benchmark` esegue il benchmark e chiude,
## `--screenshot=<file.png>` salva una immagine e chiude, `--state=<0..4>`, `--knowledge=<0..1>` sceglie lo stato iniziale,
## `--orbit=<radianti>` l'angolo della camera (1.57 = vista laterale), `--bench-frames=<N>` i fotogrammi per configurazione.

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
var _page_materials: Array[ShaderMaterial] = []
var _orbit: float = 0.6
var _bench_config: int = -1
var _bench_samples: PackedFloat32Array = PackedFloat32Array()
var _bench_results: Array[String] = []
var _bench_warmup: int = 0
var _screenshot_path: String = ""
var _screenshot_wait: int = 0
var _auto_orbit: bool = true
var _bench_frames: int = BENCH_FRAMES
var _knowledge: float = 0.0


func _ready() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	_world_mat = _make_material("storybook_world.gdshader")
	_outline_mat = _make_material("ink_outline.gdshader")
	_build_environment()
	_build_terrain()
	_build_village()
	_build_reeds()
	_creature = _build_creature()
	_build_camera()
	_build_post()
	var start_state: int = 0
	var start_knowledge: float = 0.0
	var run_benchmark: bool = false
	for arg: String in OS.get_cmdline_user_args():
		if arg == "--benchmark":
			run_benchmark = true
		elif arg.begins_with("--screenshot="):
			_screenshot_path = arg.get_slice("=", 1)
			_screenshot_wait = 8
			_auto_orbit = false
		elif arg.begins_with("--orbit="):
			_orbit = float(arg.get_slice("=", 1))
		elif arg.begins_with(BENCH_FRAMES_ARG):
			_bench_frames = maxi(10, int(arg.get_slice("=", 1)))
		elif arg.begins_with("--knowledge="):
			start_knowledge = arg.get_slice("=", 1).to_float()
		elif arg.begins_with("--state="):
			start_state = clampi(int(arg.get_slice("=", 1)), 0, 4)
	_set_page_state(start_state)
	_set_knowledge(start_knowledge)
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
		KEY_1: _set_page_state(0)
		KEY_2: _set_page_state(1)
		KEY_3: _set_page_state(2)
		KEY_4: _set_page_state(3)
		KEY_5: _set_page_state(4)
		KEY_K: _set_knowledge(_knowledge - 0.1)
		KEY_L: _set_knowledge(_knowledge + 0.1)
		KEY_I, KEY_O: _set_outline(not _outline_nodes[0].visible)
		KEY_P: _post.visible = not _post.visible
		KEY_M: _set_world_material(not (_styled_nodes[0].material_override is ShaderMaterial))
		KEY_B: _start_benchmark()
		KEY_A: _orbit -= 0.15
		KEY_D: _orbit += 0.15


## Sceglie lo stato della pagina del proxy (0 intera, 1 tagliata, 2 redatta, 3 corretta, 4 inchiostro).
func _set_knowledge(value: float) -> void:
	_knowledge = clampf(value, 0.0, 1.0)
	for mat: ShaderMaterial in _page_materials:
		mat.set_shader_parameter("page_knowledge", _knowledge)


## Sceglie lo stato della pagina del proxy.
func _set_page_state(state: int) -> void:
	for mat: ShaderMaterial in _page_materials:
		mat.set_shader_parameter("page_state", state)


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
	mat.set_shader_parameter("albedo_color", color)
	return mat


func _add_mesh(parent: Node3D, mesh: Mesh, color: Color, outlined: bool, pos: Vector3) -> MeshInstance3D:
	var node: MeshInstance3D = MeshInstance3D.new()
	node.mesh = mesh
	node.position = pos
	var mat: ShaderMaterial = _tinted(color)
	_page_materials.append(mat)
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
	var sky_mat: ProceduralSkyMaterial = ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color("#a7b8b4")
	sky_mat.sky_horizon_color = Color("#e7d9b8")
	sky_mat.ground_horizon_color = Color("#a7b8b4")
	sky_mat.ground_bottom_color = Color("#7e8f5a")
	var sky: Sky = Sky.new()
	sky.sky_material = sky_mat
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.8
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_light_color = Color("#c9d4cf")
	env.fog_density = 0.012
	env.fog_sky_affect = 0.5
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-28.0, 42.0, 0.0)
	sun.light_color = Color("#ffe9c4")
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 90.0
	add_child(sun)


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
	_add_mesh(root, _masked(body, 1.2, true, 0.7), Color("#b98a4a"), true, Vector3(0.0, 1.45, 0.0)).scale = Vector3(0.95, 1.0, 1.55)
	_add_mesh(root, _masked(head, 0.0, false, 0.1), Color("#b98a4a"), true, Vector3(0.0, 1.55, -1.55))
	_add_mesh(root, _masked(mane, 0.0, false, 0.3), Color("#e6cf8c"), true, Vector3(0.0, 1.85, -1.1))
	for lx: float in [-0.5, 0.5]:
		for lz: float in [-0.85, 0.95]:
			_add_mesh(root, _masked(leg, 0.9 if lz > 0.0 else 0.0, true, 1.0 if lz > 0.0 else 0.5), Color("#7a5a32"), true, Vector3(lx, 0.6, lz))
	return root


## Copia la mesh e scrive la maschera nei colori dei vertici. `cut_z` > 0: la metà posteriore (z > 0) è la parte tagliata.
## `reveal_g`: ordine di rivelazione nello stato inchiostro (1 = prima, 0 = ultima; prima ciò che fa paura, per ultimo il volto).
## `redacted`: la parte è coperta dalle barre nello stato redatto (testa e criniera restano visibili).
func _masked(source: Mesh, cut_z: float, redacted: bool = true, reveal_g: float = 1.0) -> ArrayMesh:
	var arrays: Array = source.surface_get_arrays(0)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var colors: PackedColorArray = PackedColorArray()
	for v: Vector3 in verts:
		var intact: float = 0.0 if (cut_z > 0.0 and v.z > 0.0) else 1.0
		colors.append(Color(intact, reveal_g, 0.0 if redacted else 1.0, 1.0))
	arrays[Mesh.ARRAY_COLOR] = colors
	var out: ArrayMesh = ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return out


func _build_camera() -> void:
	_camera = Camera3D.new()
	_camera.fov = 55.0
	_camera.far = 400.0
	add_child(_camera)
	_update_camera()


func _update_camera() -> void:
	var center: Vector3 = Vector3(0.0, 1.5, 4.0)
	_camera.position = center + Vector3(sin(_orbit) * 9.0, 2.2, cos(_orbit) * 9.0)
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


# Benchmark: quattro configurazioni, 600 fotogrammi ciascuna dopo 60 di riscaldamento (`--bench-frames=N` per cambiarli).
# 0 materiale standard, 1 libro, 2 libro + contorno, 3 libro + contorno + grana di carta.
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
	var names: PackedStringArray = ["standard", "libro", "libro+contorno", "libro+contorno+carta"]
	_bench_results.append("%-22s media %.2f ms  p95 %.2f ms" % [names[_bench_config], total / _bench_samples.size(), sorted[int(sorted.size() * 0.95)]])
	if _bench_config < 3:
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
