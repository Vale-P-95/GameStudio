## Renders a model alone, in the renderer of the game, for the Blender vs Godot check and for the
## light tests before a merge. Called by model_lab.py; see README.md in this folder.
##
##   godot_forward.sh --path . -s res://tools/godot/model_lab/model_lab.gd -- <job.json>
##
## The job holds: model (res:// = as imported by the game, absolute path = the file itself), out,
## focus [x, y, z] and size in metres (glTF axes, Y up, the model faces +Z), yaws, lights,
## presets (light presets of a land, with its day_cycle).
extends SceneTree

## Hours of the three light tests. "noon_shade" puts a roof over the model.
const HOURS := {"morning": 10.5, "noon_shade": 12.0, "sunset": 17.2, "night": 23.0}
## Frames before a capture: shadows and exposure need a few to settle.
const SETTLE := 6

var _job: Dictionary
var _shots: Array = []
var _frame := 0
var _camera := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _rim := DirectionalLight3D.new()
var _world := WorldEnvironment.new()
var _roof := MeshInstance3D.new()


func _initialize() -> void:
	if RenderingServer.get_current_rendering_method() != "forward_plus":
		printerr("model_lab: not Forward+, the picture would not be the one of the game")
		quit(2)
		return
	_job = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	var model := _open(_job["model"])
	if model == null:
		printerr("model_lab: cannot open ", _job["model"])
		quit(3)
		return
	root.add_child(model)
	for node: Node in [_camera, _sun, _rim, _world, _roof]:
		root.add_child(node)
	_roof.mesh = PlaneMesh.new()
	(_roof.mesh as PlaneMesh).size = Vector2.ONE * float(_job["size"]) * 6.0
	_roof.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	# Same shadow quality as the game (DayNightCycle and the high preset).
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(
		RenderingServer.SHADOW_QUALITY_SOFT_HIGH
	)
	root.msaa_3d = Viewport.MSAA_4X
	for light: String in _job["lights"]:
		for yaw: float in _job["yaws"]:
			_shots.append([light, yaw])
	for view: int in (_job.get("concept", {}).get("views", []) as Array).size():
		_shots.append(["concept", float(view)])


func _process(_delta: float) -> bool:
	for layer in root.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).visible = false
	var index := _frame / SETTLE
	if index >= _shots.size():
		return true
	var light: String = _shots[index][0]
	var yaw: float = _shots[index][1]
	if _frame % SETTLE == 0:
		if light == "concept":
			_aim_as_concept(int(yaw))
		else:
			_aim_camera(yaw)
		_light(light)
	elif _frame % SETTLE == SETTLE - 1:
		var picture := root.get_texture().get_image()
		picture.save_png("%s/godot_%s_%d.png" % [_job["out"], light, int(yaw)])
	_frame += 1
	return false


func _open(path: String) -> Node:
	if path.begins_with("res://"):
		var scene := load(path) as PackedScene
		return scene.instantiate() if scene != null else null
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path, state) != OK:
		return null
	return document.generate_scene(state)


func _aim_camera(yaw: float) -> void:
	var size: float = _job["size"]
	var focus := Vector3(_job["focus"][0], _job["focus"][1], _job["focus"][2])
	var turn := Basis(Vector3.UP, deg_to_rad(yaw))
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_camera.size = size
	_camera.near = 0.01
	_camera.far = size * 6.0
	_camera.global_transform = Transform3D(turn, focus + turn.z * size * 2.0)
	_camera.make_current()
	_roof.position = focus + Vector3.UP * size * 1.5


## The camera of a concept view, measured on the picture: scale in pixels per metre on a side of
## 1000, and for each view yaw, pitch and the pixel of the origin (Blender axes, Z up).
func _aim_as_concept(index: int) -> void:
	var concept: Dictionary = _job["concept"]
	var scale: float = concept["scale"]
	var view: Dictionary = concept["views"][index]
	var yaw: float = view["yaw"]
	var pitch: float = view["pitch"]
	var right := Vector3(cos(yaw), 0.0, -sin(yaw))
	var up := Vector3(-sin(yaw) * sin(pitch), cos(pitch), -cos(yaw) * sin(pitch))
	var back := right.cross(up)
	var centre := right * (500.0 - float(view["cx"])) + up * (float(view["cy"]) - 500.0)
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_camera.size = 1000.0 / scale
	_camera.near = 0.01
	_camera.far = _camera.size * 6.0
	_camera.global_transform = Transform3D(
		Basis(right, up, back), centre / scale + back * _camera.size * 2.0
	)
	_camera.make_current()


func _light(light: String) -> void:
	_rim.visible = light == "concept"
	var env := Environment.new()
	_world.environment = env
	_roof.visible = light == "noon_shade"
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = float(_job["size"]) * 4.0
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sun.shadow_blur = 1.6
	if light == "neutral":
		_neutral(env)
		return
	if light == "concept":
		_as_concept(env)
		return
	_sun.shadow_normal_bias = 1.6
	var cycle: GDScript = load("res://src/levels/atmosphere/day_night_cycle.gd")
	var presets: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_job["presets"]))
	var day: Dictionary = presets["day_cycle"]
	var keys: Array = cycle.build_keys(presets["presets"], day)
	var hour: float = HOURS[light]
	var values: Dictionary = cycle.sample(keys, hour)
	var game: Node = cycle.new()
	var high: float = cycle.shaft_strength(hour)
	var ray: Dictionary = cycle.light_at(hour, game.noon_elevation)
	_sun.light_color = values["light_color"]
	_sun.light_energy = float(values["energy"]) * float(ray["fade"])
	# The game turns the character, not the sun: here the face looks 35 degrees off the sun.
	var toward: Vector3 = ray["to_light"]
	var flat := Vector2(toward.x, toward.z).length()
	toward = Vector3(-sin(deg_to_rad(35.0)) * flat, toward.y, cos(deg_to_rad(35.0)) * flat)
	_sun.basis = Basis.looking_at(-toward, Vector3.UP)
	_surround(env, values["fog_color"], values["ambient_energy"])
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = game.tonemap_white
	var exposure: Array = day.get("exposure", [game.exposure_low_sun, game.exposure_high_sun])
	env.tonemap_exposure = lerpf(float(exposure[0]), float(exposure[1]), high)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = values["ambient_color"]
	env.ambient_light_energy = (
		float(values["ambient_energy"]) * lerpf(game.low_sun_fill, 1.0, high)
	)
	game.free()


## An even sky. A plain background colour is not reflected by the surfaces, a sky is: without it
## rough dark hair comes out much darker than in the game and in Blender.
func _surround(env: Environment, color: Color, energy: float) -> void:
	var even := ProceduralSkyMaterial.new()
	even.sky_top_color = color
	even.sky_horizon_color = color
	even.ground_bottom_color = color
	even.ground_horizon_color = color
	even.sun_angle_max = 0.0
	env.sky = Sky.new()
	env.sky.sky_material = even
	env.sky.process_mode = Sky.PROCESS_MODE_REALTIME
	env.sky.radiance_size = Sky.RADIANCE_SIZE_256
	env.background_mode = Environment.BG_SKY
	env.background_energy_multiplier = energy
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY


## The light that Blender repeats exactly: one white sun from the upper left of the camera, white
## ambient, no tone mapping. Energies divided by PI: Blender counts the sun in watts.
func _neutral(env: Environment) -> void:
	_surround(env, Color.WHITE, 0.45)
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.WHITE
	env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_sun.light_color = Color.WHITE
	_sun.light_energy = 2.0 / PI
	_sun.shadow_normal_bias = 0.4
	var turn := _camera.global_transform.basis
	_sun.basis = Basis.looking_at(-(turn.z + turn.y * 0.7 - turn.x * 0.5), Vector3.UP)


## The studio light of the character concepts: soft warm key from the upper left of the camera and
## a warm rim from behind on the same side.
func _as_concept(env: Environment) -> void:
	_surround(env, Color(0.78, 0.70, 0.64), 0.62)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.78, 0.70, 0.64)
	env.ambient_light_energy = 0.62
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.66, 0.62, 0.58)
	env.background_energy_multiplier = 1.0
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_sun.light_color = Color(1.0, 0.86, 0.72)
	_sun.light_energy = 1.5 / PI
	_sun.shadow_normal_bias = 0.4
	_rim.light_color = Color(1.0, 0.78, 0.55)
	_rim.light_energy = 3.2 / PI
	_rim.shadow_enabled = true
	_rim.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_rim.directional_shadow_max_distance = _sun.directional_shadow_max_distance
	_rim.shadow_normal_bias = 0.4
	var turn := _camera.global_transform.basis
	_sun.basis = Basis.looking_at(-(turn.z + turn.y * 0.75 - turn.x * 0.5), Vector3.UP)
	_rim.basis = Basis.looking_at(-(turn.y * 0.35 - turn.x - turn.z * 0.45), Vector3.UP)
