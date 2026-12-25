# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Headless tests of the walk through a scene: MultiMesh, shaders, triplanar, prediction.
## Run: godot --headless --path . -s test_scene.gd      (exit code 1 when something fails)

const Shapes := preload("shapes.gd")

var _failed := 0
var _world := Node3D.new()
var _camera := Camera3D.new()


func _initialize() -> void:
	# The tree is not running yet: without this the nodes have no global transform.
	await process_frame
	root.add_child(_world)
	root.add_child(_camera)
	_camera.fov = 70.0
	_many()
	_materials()
	_ahead()
	print("FAILED: %d" % _failed if _failed else "all passed")
	quit(1 if _failed else 0)


func _check(good: bool, what: String) -> void:
	if not good:
		_failed += 1
	print("%s  %s" % ["ok  " if good else "FAIL", what])


static func texture(path: String, side := 1024) -> Texture2D:
	var made := PlaceholderTexture2D.new()
	made.size = Vector2(side, side)
	made.take_over_path(path)
	return made


## A MultiMesh must ask exactly what the same objects ask one by one.
func _many() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 3
	var alone := StandardMaterial3D.new()
	alone.albedo_texture = texture("res://alone.png", 8192)
	var together := StandardMaterial3D.new()
	together.albedo_texture = texture("res://together.png", 8192)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = Shapes.rock(2)
	many.instance_count = 600
	var buffer := PackedFloat32Array()
	for i in 600:
		var turn := Basis(Shapes._direction(dice), dice.randf_range(0, TAU))
		var place := Transform3D(
			turn * dice.randf_range(0.3, 3.0),
			Vector3(dice.randf_range(-60, 60), 0.0, dice.randf_range(-60, 60))
		)
		var turned := place.basis.transposed()
		for row in 3:
			var line := turned[row]
			buffer.append_array([line.x, line.y, line.z, place.origin[row]])
		var single := MeshInstance3D.new()
		single.mesh = many.mesh
		single.material_override = alone
		single.transform = place
		_world.add_child(single)
	many.buffer = buffer
	var group := MultiMeshInstance3D.new()
	group.multimesh = many
	group.material_override = together
	_world.add_child(group)
	var need := SceneNeed.new()
	need.height = 1440.0
	need.refresh(_world)
	var worst := 0.0
	var opened := 0
	for i in 40:
		_camera.position = Vector3(dice.randf_range(-70, 70), 1.7, dice.randf_range(-70, 70))
		_camera.rotation = Vector3(0.0, dice.randf_range(0, TAU), 0.0)
		var poses := need.poses(_camera)
		need.begin(poses)
		need.step(0)
		worst = maxf(worst, absf(
			need.levels.get("res://alone.png", -9.0) - need.levels.get("res://together.png", -9.0)
		))
		opened += poses[0].looked_at
	_check(worst < 0.4, "MultiMesh against 600 single objects: largest difference %.3f" % worst)
	_empty()


func _materials() -> void:
	var body := MeshInstance3D.new()
	body.mesh = Shapes.quad(Vector2(2.0, 2.0), Vector2.ONE, 2)
	body.position.z = -20.0
	_world.add_child(body)
	_camera.transform = Transform3D()
	var base := _level_with(body, "UV")
	var cases: Dictionary[String, float] = {
		"UV * 4.0": 2.0,
		"UV * tiles": 3.0,
		"UV * tiles + offset": 3.0,
		"at": 1.0,
	}
	for code in cases:
		var gain := _level_with(body, code) - base
		_check(absf(gain - cases[code]) < 0.01, "shader reading at %s: %+.2f" % [code, gain])
	# The dummy renderer of --headless does not know the default of a uniform: safe, level 0.
	var by_default := _level_with(body, "UV * pair") - base
	var blind := DisplayServer.get_name() == "headless"
	_check(blind or absf(by_default - 1.0) < 0.01, "scale left at the default of the shader")
	for code: String in ["UV + texture(other, UV).rg", "SCREEN_UV", "UV * COLOR.r", "fract(UV)"]:
		_check(_level_with(body, code) == 0.0, "unknown read %s stays at level 0" % code)
	var tiled := StandardMaterial3D.new()
	tiled.albedo_texture = texture("res://tiled.png")
	tiled.uv1_scale = Vector3(4.0, 4.0, 1.0)
	var laid := StandardMaterial3D.new()
	laid.albedo_texture = texture("res://laid.png")
	laid.uv1_triplanar = true
	laid.uv1_world_triplanar = true
	body.material_override = tiled
	var need := SceneNeed.new()
	need.height = 1440.0
	var level: float = need.needs(_camera, _world)["res://tiled.png"]
	_check(absf(level - base - 2.0) < 0.01, "uv1_scale of 4: +2 levels")
	body.material_override = laid
	var first: float = need.needs(_camera, _world)["res://laid.png"]
	_check(need.triplanar.has("res://laid.png"), "triplanar is listed apart")
	body.scale = Vector3.ONE * 2.0
	var second: float = need.needs(_camera, _world)["res://laid.png"]
	_check(absf(first - second) < 0.2, "world triplanar ignores the scale of the object")
	body.position.z = 20.0
	_check(need.needs(_camera, _world).is_empty(), "behind the camera: nothing asked")
	_empty()


func _level_with(body: MeshInstance3D, read: String) -> float:
	var shader := Shader.new()
	shader.code = """shader_type spatial;
	uniform sampler2D map : filter_linear_mipmap;
	uniform sampler2D other;
	uniform float tiles = 2.0;
	uniform vec2 pair = vec2(2.0, 2.0);
	uniform vec2 offset;
	void fragment() {
		vec2 at = UV * 2.0;
		// texture(map, UV * 99.0) in a comment does not count
		ALBEDO = texture(map, %s).rgb;
	}""" % read
	var material := ShaderMaterial.new()
	material.shader = shader
	material.set_shader_parameter("map", texture("res://map.png"))
	material.set_shader_parameter("tiles", 8.0)
	body.material_override = material
	var need := SceneNeed.new()
	need.height = 1440.0
	return need.needs(_camera, _world)["res://map.png"]


## Something to the side and behind: asked for only when the turn is known in advance.
func _ahead() -> void:
	var body := MeshInstance3D.new()
	body.mesh = BoxMesh.new()
	var material := StandardMaterial3D.new()
	material.albedo_texture = texture("res://side.png")
	body.material_override = material
	body.position = Vector3(10.0, 0.0, 0.0)
	_world.add_child(body)
	var need := SceneNeed.new()
	need.height = 1440.0
	_check(need.needs(_camera, _world).is_empty(), "object at the side: not asked now")
	var turning := need.needs(_camera, _world, Vector3.ZERO, Vector3(0.0, -3.0, 0.0), 0.5)
	_check(turning.has("res://side.png"), "a turn of 86 degrees in half a second asks for it")
	body.position = Vector3(0.0, 0.0, -12.0)
	var still: float = need.needs(_camera, _world)["res://side.png"]
	var running: float = need.needs(
		_camera, _world, Vector3(0.0, 0.0, -12.0), Vector3.ZERO, 0.5
	)["res://side.png"]
	_check(absf(still - running - 1.0) < 0.35, "halving the distance: %.2f levels finer"
		% (still - running))
	body.position = Vector3(0.0, 0.0, 12.0)
	need.refresh(_world)
	need.begin(need.poses(_camera, Vector3.ZERO, Vector3.ZERO, 0.0, PI, 0.0))
	var calls := 1
	while not need.step(1):
		calls += 1
	_check(need.levels.has("res://side.png"), "guard of a full turn covers what is behind")
	_empty()


func _empty() -> void:
	for child in _world.get_children():
		child.free()
