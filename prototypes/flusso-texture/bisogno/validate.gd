# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## Compares SceneNeed with the level that the card really reads, pixel by pixel.
## Run: SCREEN=960x540 godot_forward.sh --path . validate.tscn -- [poses=294] [aniso=3] [trim=0]

const Shapes := preload("shapes.gd")
const SIZE := Vector2i(960, 540)
const FOV := 70.0
## How the picture stores a level: see true_level.gdshader.
const LIFT := 16.0

var _view := SubViewport.new()
var _camera := Camera3D.new()
var _options := {"poses": 294, "aniso": 3, "trim": 0.0, "verbose": 0, "bias": 0}


func _ready() -> void:
	for word in OS.get_cmdline_user_args():
		_options[word.get_slice("=", 0)] = float(word.get_slice("=", 1))
	_view.size = SIZE
	_view.use_hdr_2d = true
	_view.own_world_3d = true
	_view.anisotropic_filtering_level = int(_options.aniso) as Viewport.AnisotropicFiltering
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_view)
	_camera.fov = FOV
	_view.add_child(_camera)
	var around := WorldEnvironment.new()
	around.environment = Environment.new()
	around.environment.background_mode = Environment.BG_COLOR
	around.environment.background_color = Color.BLACK
	_view.add_child(around)
	if _options.bias:
		await _bias()
	else:
		await _validate()
	get_tree().quit()


func _validate() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 2026
	var need := SceneNeed.new()
	need.trim = _options.trim
	var rows: Dictionary[String, Dictionary] = {}
	var seen := 0
	var unseen := 0
	for i in int(_options.poses):
		var kind := Shapes.KINDS[i % Shapes.KINDS.size()]
		var side := Vector2i(4096, 1024) if kind == "stretched UV" else Vector2i(4096, 4096)
		var tiles := 1.0 if kind != "sphere" else 3.0
		var thing := Shapes.random(kind, dice)
		# The camera is anywhere, so that the transforms are tested too.
		_camera.global_transform = Transform3D(
			Basis(Shapes._direction(dice), dice.randf_range(0, TAU)),
			Shapes._direction(dice) * dice.randf_range(0.0, 50.0)
		)
		var body := MeshInstance3D.new()
		body.mesh = thing.mesh
		body.material_override = make_material(side, tiles)
		_view.add_child(body)
		body.global_transform = _camera.global_transform * (thing.place as Transform3D)
		var truth := lowest(await picture())
		var asked := need.needs(_camera, _view)
		var plain := raw(need, "res://plain%d.png" % side.y)
		var sharp := raw(need, "res://sharp%d.png" % side.y)
		if truth.x < INF:
			seen += 1
			var line: Dictionary = rows.get_or_add(kind, {
				"plain": [], "sharp": [], "formula": [], "contract": [], "one": [], "steps": []
			})
			line.plain.append(truth.x - plain)
			line.sharp.append(truth.y - sharp)
			line.formula.append(truth.z - plain)
			# Whole levels kept in memory and not used: what a streamer pays.
			line.steps.append(
				floorf(clampf(truth.x, 0, 12)) - floorf(asked["res://plain%d.png" % side.y])
			)
			_naive(line, body, side.y * tiles, truth.x)
			if _options.verbose:
				print(kind, " ", truth, " ", plain, " ", sharp)
		elif plain < INF:
			unseen += 1
		body.free()
	print("poses with the object in the picture: %d, aniso x%d, trim %.3f"
		% [seen, 1 << int(_options.aniso), need.trim])
	print("truth minus asked, in levels: negative = asked for too little")
	var all := {}
	for kind in rows:
		for column: String in rows[kind]:
			(all.get_or_add(column, []) as Array).append_array(rows[kind][column])
	print("asked for although nothing was drawn: %d" % unseen)
	rows["ALL"] = {}
	rows["ALL"].assign(all)
	for kind in rows:
		for column: String in rows[kind]:
			print("%-20s %-9s %s" % [kind, column, _describe(rows[kind][column])])


## What the settings of the viewport add to the level: the plain filter against the formula.
func _bias() -> void:
	var sheet := MeshInstance3D.new()
	sheet.mesh = Shapes.quad(Vector2(2.0, 2.0), Vector2.ONE, 1)
	sheet.material_override = make_material(Vector2i(4096, 4096), 1.0)
	sheet.position = Vector3(0.0, 0.0, -3.0)
	_view.add_child(sheet)
	for setting: Array in [
		["scaling_3d_scale", 1.0], ["use_taa", true], ["screen_space_aa", 1],
		["screen_space_aa", 2], ["msaa_3d", 1], ["scaling_3d_scale", 0.5],
		["texture_mipmap_bias", -1.0]
	]:
		var before: Variant = _view.get(setting[0])
		_view.set(setting[0], setting[1])
		for i in 3:
			await picture()
		var centre := (await picture()).get_pixel(480, 270)
		print("%-22s %-5s adds %.3f, viewport_bias() says %.3f"
			% [setting[0], setting[1], centre.r - centre.b, NeededLevel.viewport_bias(_view)])
		_view.set(setting[0], before)


## What the two functions of the contract say with one distance for the whole object.
func _naive(line: Dictionary, body: MeshInstance3D, texels: float, truth: float) -> void:
	var box := body.global_transform * body.mesh.get_aabb()
	var eye := _camera.global_position
	var scale_of := body.global_basis.get_scale().abs()
	var stretch := scale_of[scale_of.max_axis_index()]
	var f := NeededLevel.pixels_per_metre(SIZE.y, deg_to_rad(FOV))
	var density := NeededLevel.mesh_density(body.mesh, 0) / stretch
	var centre := maxf(0.05, eye.distance_to(box.get_center()))
	line.contract.append(truth - NeededLevel.raw_level(texels * density * centre / f))
	var near := maxf(0.05, eye.distance_to(eye.clamp(box.position, box.end)))
	near *= NeededLevel.edge_factor(deg_to_rad(FOV), 16.0 / 9.0)
	density = NeededLevel.safe_density(body.mesh, 0) / stretch
	line.one.append(truth - NeededLevel.raw_level(texels * density * near / f))


func _describe(values: Array) -> String:
	var sorted := values.duplicate()
	sorted.sort()
	var sum := 0.0
	var short := 0
	for value: float in sorted:
		sum += value
		if value < -0.01:
			short += 1
	return "n %3d  too little %3d  min %6.2f  median %5.2f  mean %5.2f  95%% %5.2f  max %5.2f" % [
		sorted.size(), short, sorted[0], sorted[sorted.size() / 2], sum / sorted.size(),
		sorted[int((sorted.size() - 1) * 0.95)], sorted[-1]
	]


## The level before it is cut to the range of the texture; INF when not asked.
static func raw(need: SceneNeed, path: String) -> float:
	return need.raw_level(path)


static var _materials: Dictionary[Vector2i, ShaderMaterial] = {}


static func make_material(side: Vector2i, tiles: float) -> ShaderMaterial:
	if not _materials.has(side):
		var made := ShaderMaterial.new()
		made.shader = load("res://true_level.gdshader")
		for slot: String in ["plain", "sharp"]:
			var map := ImageTexture.create_from_image(
				Image.create_empty(side.x, side.y, true, Image.FORMAT_R8)
			)
			map.take_over_path("res://%s%d.png" % [slot, side.y])
			made.set_shader_parameter(slot + "_map", map)
		_materials[side] = made
	_materials[side].set_shader_parameter("tiles", tiles)
	return _materials[side]


func picture() -> Image:
	for i in 2:
		await RenderingServer.frame_post_draw
	return _view.get_texture().get_image()


## Finest level in the picture for each channel; INF without any drawn pixel.
static func lowest(image: Image) -> Vector3:
	image.convert(Image.FORMAT_RGBF)
	var data := image.get_data().to_float32_array()
	var least := Vector3.INF
	for at in range(0, data.size(), 3):
		if data[at] > 1.0:
			least = least.min(Vector3(data[at], data[at + 1], data[at + 2]))
	return least - Vector3.ONE * LIFT
