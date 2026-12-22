## Photographs the villagers in the game's renderer.
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --rendering-driver opengl3 \
##     -s res://tools/godot/capture_villagers.gd \
##     -- <out folder> <mode>
## Modes: "row" (all eight, front and back), "faces" (one close-up each),
## "bodies" (each figure from four sides), "walk" (each figure over one
## stride), "table" (four of them seated),
## "portraits" (1024 px round pictures for the dialogue box), "far" (the
## distance versions side by side).
extends SceneTree

const WORLD_LIGHT := Color(1.0, 0.95, 0.86)
const BENCH := "res://assets/art/3d/environments/hollow_plains/interiors/furniture/%s.glb"
const PORTRAIT := 1024
## Portrait framing where it differs: distance factor, height above the head centre.
const PORTRAIT_FRAMES := {
	"pim": [1.35, 0.05],
	"herder": [1.35, -0.06],
	"reed_cutter": [1.4, 0.03],
	"woodcutter": [1.15, 0.0],
	"basket_elder": [0.95, -0.035],
	"net_mender": [0.95, -0.03],
	"rack_woman": [0.95, -0.02],
	"boatman": [1.08, 0.0],
}
const PAPER := Color("e8d6b2")

var _stage: Node3D
var _camera: Camera3D
var _view: SubViewport
var _out := ""


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	DirAccess.make_dir_recursive_absolute(_out)
	_run.call_deferred(args[1] if args.size() > 1 else "row")


func _run(mode: String) -> void:
	_build_stage(mode)
	match mode:
		"row":
			await _row()
		"faces":
			await _faces()
		"bodies":
			await _bodies()
		"walk":
			await _walk()
		"table":
			await _table()
		"portraits":
			await _portraits()
		"far":
			await _far()
	quit()


func _build_stage(mode: String) -> void:
	_view = SubViewport.new()
	var close := mode in ["portraits", "faces"]
	_view.size = Vector2i(PORTRAIT, PORTRAIT) if close else Vector2i(1920, 1080)
	_view.msaa_3d = Viewport.MSAA_4X
	_view.own_world_3d = true
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	_stage = Node3D.new()
	_view.add_child(_stage)
	var world := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = PAPER if mode == "portraits" else Color("9aa7a0")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("c9cfdf")
	environment.ambient_light_energy = 0.75
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	# The game's white point (day_night_cycle.gd), so skin and wool do not burn.
	environment.tonemap_white = 4.0
	environment.tonemap_exposure = 1.0
	world.environment = environment
	_stage.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.light_color = WORLD_LIGHT
	sun.light_energy = 0.9
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 30.0
	sun.rotation_degrees = Vector3(-42.0, -32.0, 0.0)
	_stage.add_child(sun)
	if mode == "portraits":
		# A softer light, from the front, so that hats and hair do not cut the face.
		sun.rotation_degrees = Vector3(-24.0, -38.0, 0.0)
		sun.light_energy = 0.65
		sun.shadow_opacity = 0.45
		sun.shadow_blur = 3.0
		var rim := DirectionalLight3D.new()
		rim.light_color = Color("bcd0e6")
		rim.light_energy = 0.5
		rim.rotation_degrees = Vector3(-20.0, 150.0, 0.0)
		_stage.add_child(rim)
	else:
		var floor_mesh := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(40.0, 40.0)
		floor_mesh.mesh = plane
		var ground := StandardMaterial3D.new()
		ground.albedo_color = Color("8a8468")
		ground.roughness = 1.0
		floor_mesh.material_override = ground
		_stage.add_child(floor_mesh)
	_camera = Camera3D.new()
	_stage.add_child(_camera)
	_camera.fov = 20.0 if mode == "portraits" else 28.0


func _add(figure: String, at: Vector3, clip: StringName = &"", phase: float = 0.0) -> Villager:
	var villager := Villager.create(StringName(figure), clip)
	_stage.add_child(villager)
	villager.position = at
	villager.animator.seek(phase * villager.animator.current_animation_length, true)
	villager.animator.pause()
	return villager


func _look(from: Vector3, to: Vector3) -> void:
	_camera.look_at_from_position(from, to)


func _shoot(name: String, round_picture: bool = false) -> void:
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture := _view.get_texture().get_image()
	if round_picture:
		picture.convert(Image.FORMAT_RGBA8)
		_cut_round(picture)
		picture.save_png("%s/%s.png" % [_out, name])
	else:
		picture.save_jpg("%s/%s.jpg" % [_out, name], 0.92)


func _cut_round(picture: Image) -> void:
	var half := picture.get_width() / 2.0
	for y in picture.get_height():
		for x in picture.get_width():
			var edge := half - Vector2(x + 0.5 - half, y + 0.5 - half).length()
			if edge < 1.0:
				var pixel := picture.get_pixel(x, y)
				pixel.a = clampf(edge, 0.0, 1.0)
				picture.set_pixel(x, y, pixel)


func _row() -> void:
	var x := -3.85
	var people: Array[Villager] = []
	for figure in Villager.figures():
		people.append(_add(figure, Vector3(x, 0.0, 0.0)))
		x += 1.1
	_look(Vector3(0.0, 1.35, 10.4), Vector3(0.0, 1.0, 0.0))
	await _shoot("fila_davanti")
	for villager in people:
		villager.rotation_degrees.y = 150.0
	await _shoot("fila_dietro")
	for i in people.size():
		people[i].visible = i < 4
		people[i].rotation_degrees.y = -20.0
	_look(Vector3(-2.2, 1.35, 5.4), Vector3(-2.2, 1.02, 0.0))
	await _shoot("quattro_a")
	for i in people.size():
		people[i].visible = i >= 4
	_look(Vector3(2.2, 1.35, 5.4), Vector3(2.2, 1.02, 0.0))
	await _shoot("quattro_b")


## Middle of the head in the current pose (the head bone starts at the neck).
func _head_centre(villager: Villager) -> Vector3:
	var bone := villager.skeleton.find_bone("DEF-head")
	var head := villager.skeleton.global_transform * villager.skeleton.get_bone_global_pose(bone)
	return head * Vector3(0.0, 0.12, 0.05)


func _faces() -> void:
	for figure in Villager.figures():
		var villager := _add(figure, Vector3.ZERO)
		await process_frame
		var aim := _head_centre(villager)
		_look(aim + Vector3(-0.45, -0.08, 1.35), aim)
		await _shoot("volto_%s" % figure)
		villager.free()


## Each figure close enough to read cloth and hands, from both sides.
func _bodies() -> void:
	for figure in Villager.figures():
		var people: Array[Villager] = []
		for i in 4:
			var villager := _add(figure, Vector3(-1.8 + i * 1.2, 0.0, 0.0))
			villager.rotation_degrees.y = [0.0, 60.0, 180.0, -60.0][i]
			people.append(villager)
		_look(Vector3(0.0, 1.2, 5.2), Vector3(0.0, 0.95, 0.0))
		await _shoot("figura_%s" % figure)
		for villager in people:
			villager.free()


func _portraits() -> void:
	for figure in Villager.figures():
		var villager := _add(figure, Vector3.ZERO, &"Idle")
		await process_frame
		var frame: Array = PORTRAIT_FRAMES.get(figure, [1.0, 0.0])
		var aim := _head_centre(villager) + Vector3(0.0, frame[1], 0.0)
		_look(aim + Vector3(-0.36, -0.10, 1.32) * float(frame[0]), aim)
		await _shoot(figure, true)
		villager.free()


func _walk() -> void:
	for figure in Villager.figures():
		var people: Array[Villager] = []
		var speed := 0.0
		var clip := &"Walk"
		for step in 8:
			var villager := _add(figure, Vector3.ZERO, clip, step / 8.0)
			speed = villager.walk_speed()
			villager.rotation_degrees.y = 90.0
			villager.position.x = -3.6 + step * 1.0
			people.append(villager)
		_look(Vector3(0.0, 1.2, 10.0), Vector3(0.0, 0.9, 0.0))
		await _shoot("passo_%s_%.2f" % [figure, speed])
		for villager in people:
			villager.free()


func _table() -> void:
	for piece: Array in [
		["long_table", Vector3.ZERO],
	]:
		var model := (load(BENCH % piece[0]) as PackedScene).instantiate() as Node3D
		model.position = piece[1]
		_stage.add_child(model)
		for node in model.find_children("*", "MeshInstance3D", true, false):
			print(piece[0], " ", (node as MeshInstance3D).get_aabb())
	var seats := {
		"woodcutter": Vector3(-0.4, 0.45, -0.72),
		"rack_woman": Vector3(0.4, 0.45, -0.72),
		"boatman": Vector3(-0.4, 0.45, 0.72),
		"pim": Vector3(0.4, 0.45, 0.72),
	}
	for figure: String in seats:
		var clip := &"Sitting_Talking" if figure == "pim" else &"Sitting_Idle"
		var villager := _add(figure, Vector3.ZERO, clip, 0.2)
		var seat: Vector3 = seats[figure]
		villager.sit(seat, Vector3(0.0, 0.0, -signf(seat.z)), clip)
		villager.animator.pause()
	_look(Vector3(-4.6, 2.3, 4.6), Vector3(0.0, 0.7, 0.0))
	await _shoot("tavola_comune")
	_look(Vector3(5.2, 1.3, 0.2), Vector3(0.0, 0.7, 0.0))
	await _shoot("tavola_comune_lato")


func _far() -> void:
	for level in 3:
		var x := -3.85
		var people: Array[Villager] = []
		for figure in Villager.figures():
			var villager := _add(figure, Vector3(x, 0.0, 0.0))
			for node in villager.model.find_children("Body_LOD*", "MeshInstance3D", true, false):
				var mesh := node as MeshInstance3D
				mesh.visible = mesh.name == "Body_LOD%d" % level
				mesh.visibility_range_begin = 0.0
				mesh.visibility_range_end = 0.0
			people.append(villager)
			x += 1.1
		_look(Vector3(0.0, 1.35, 10.4), Vector3(0.0, 1.0, 0.0))
		await _shoot("livello_%d" % level)
		for villager in people:
			villager.free()
