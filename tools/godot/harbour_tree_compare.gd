## The new trees of the harbour against its pines, one at a time on an empty field: how much the
## picture costs and how much it flickers while the camera walks by at 1.5 m a second.
##
## Usage: godot --path . --rendering-method forward_plus --fixed-fps 30 \
##   res://tools/godot/harbour_tree_compare.tscn -- <folder> <kind,kind> <metres> <mode> <level>
## The kinds are those of the libraries (pino_a, leccio) or "vuoto" for the empty field; with
## "+netto" the needles of a pine are cut sharp, as the leaves of the other trees are. The mode is
## nativo, fsr (FSR 2 at 67%) or rif (twice the size: the still picture to hold the others against).
extends Node

const MATERIALS := "res://assets/art/environments/narrows_riva/%s.tres"
const LIBRARIES: Array[String] = [
	"res://assets/art/environments/narrows_riva/alberi_porto.glb",
	"res://assets/art/environments/narrows_riva/piante_rupe.glb",
]
const EMPTY := "vuoto"
const SHARP := "+netto"
const SOFT_NEEDLES := "foglie_alte"
const SHARP_SHADER := "res://assets/art/environments/narrows_riva/foglie_porto.gdshader"
const SIZE := Vector2i(960, 720)
const WARM_UP := 8
const FRAMES := 24
## Metres walked between one frame and the next.
const STEP := 0.05

var _meshes: Dictionary[String, Mesh] = {}
var _camera := Camera3D.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 5:
		push_error("usage: folder kinds metres mode level")
		get_tree().quit(1)
		return
	DirAccess.make_dir_recursive_absolute(args[0])
	get_window().size = SIZE * 2 if args[3] == "rif" else SIZE
	if args[3] == "fsr":
		get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
		get_viewport().scaling_3d_scale = 0.67
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(1.0, 0.0, 1.0, 0.3))
	_build_field()
	_read_libraries()
	for kind in args[1].split(","):
		await _walk_by(kind, args[2].to_float(), args[3], args[4].to_int(), args[0])
	get_tree().quit()


func _build_field() -> void:
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.background_color = Color(0.55, 0.7, 0.88)
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color(0.6, 0.7, 0.85)
	sky.environment.ambient_light_energy = 0.8
	add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-45.0, 30.0, 0.0)
	sun.light_energy = 1.6
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 130.0
	add_child(sun)
	_camera.fov = 60.0
	add_child(_camera)
	_camera.current = true


func _read_libraries() -> void:
	for path in LIBRARIES:
		var built := (load(path) as PackedScene).instantiate()
		for found: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
			for i in found.mesh.get_surface_count():
				var worn := found.mesh.surface_get_material(i).resource_name
				if not worn.is_empty():
					found.mesh.surface_set_material(i, load(MATERIALS % worn) as Material)
			_meshes[String(found.name)] = found.mesh
		built.free()


func _walk_by(kind: String, metres: float, mode: String, level: int, folder: String) -> void:
	var tree := MeshInstance3D.new()
	var tall := 8.0
	var needles := load(MATERIALS % SOFT_NEEDLES) as ShaderMaterial
	var soft := needles.shader
	var title := kind
	if kind.ends_with(SHARP):
		needles.shader = load(SHARP_SHADER)
		kind = kind.trim_suffix(SHARP)
	if kind != EMPTY:
		tree.mesh = _meshes["%s_l%d" % [kind, level]]
		tall = tree.mesh.get_aabb().end.y
		if level == 0:
			# as in the harbour, where the nearest level throws the shadow of the next one
			var shade := MeshInstance3D.new()
			shade.mesh = _meshes["%s_l1" % kind]
			shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			tree.add_child(shade)
	add_child(tree)
	var times: Array[float] = []
	var port := get_viewport().get_viewport_rid()
	var up := minf(tall * 0.55, 1.2 + metres * 0.35) - 1.6
	for i in WARM_UP + FRAMES:
		_camera.position = Vector3(-0.4 + STEP * (i - WARM_UP), 1.6, metres)
		_camera.look_at(_camera.position + Vector3(0.0, up, -metres))
		# the menus of a first start would cover the picture
		for panel: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
			panel.visible = false
		await RenderingServer.frame_post_draw
		if i >= WARM_UP:
			times.append(RenderingServer.viewport_get_measured_render_time_gpu(port))
			var path := "%s/%s_%d_%s_%02d.webp" % [folder, title, int(metres), mode, i - WARM_UP]
			get_viewport().get_texture().get_image().save_webp(path)
	times.sort()
	var triangles := RenderingServer.viewport_get_render_info(
		port,
		RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
		RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
	)
	@warning_ignore("integer_division")
	var middle := times[times.size() / 2]
	print(
		(
			"%s %d m %s l%d: %d triangoli, %.1f ms"
			% [title, int(metres), mode, level, triangles, middle]
		)
	)
	needles.shader = soft
	tree.queue_free()
