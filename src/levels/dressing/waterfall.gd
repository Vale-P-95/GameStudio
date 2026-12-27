## A waterfall: two torn sheets that leave the lip in a curve, foam that boils on the pool, spray
## that rises, and an arc of colours when the sun shines on it. It faces +Z at yaw 0; its origin
## is the lip of the fall, at the level of the water above.
class_name Waterfall
extends Node3D

const SHEET := preload("res://assets/art/shaders/waterfall.gdshader")
const BOIL := preload("res://assets/art/shaders/fall_boil.gdshader")
const RAINBOW := preload("res://assets/art/shaders/rainbow.gdshader")
const SPRAY := preload("res://assets/art/shaders/hearth_smoke.gdshader")
const NOISE := ChimneySmoke.FLOW_NOISE
const ROWS := 26
const COLUMNS := 14
const VISIBLE_TO := 420.0
## Cells per side of the disc of foam: enough for its heaps to rise and sink.
const BOIL_CELLS := 20
const SPRAY_TO := 150.0
## How far the water runs over the lip before it falls, and how far it is thrown (m).
const LIP := 1.0
const THROW := 1.1
const SPRAY_COLOR := Color("#F4FAFF")
const SPRAY_SHADE := Color("#C4DCEA")
## Hours between which the sun can draw the arc.
const BOW_HOURS := Vector2(8.0, 16.5)

## A jet out of a spout has a shorter lip and throws the water less: set them before `setup`.
var lip := LIP
var throw := THROW

var _bow: MeshInstance3D
var _clock: DayNightCycle


## `width` and `drop` of the fall in metres; `bow` is the radius of the arc of colours (0: none).
## A small fall, such as the water over a lock, raises no spray. `look` sets uniforms of the
## sheets; "soft_foot" also thins the foam against the banks, "mist" and "mist_depth" are the
## density of the spray and how softly it meets the stones (m).
func setup(width: float, drop: float, bow := 0.0, with_spray := true, look := {}) -> void:
	for sheet in 2:
		var part := MeshInstance3D.new()
		part.name = "Sheet%d" % sheet
		part.mesh = _sheet(width * (1.0 - 0.14 * sheet), drop, float(sheet))
		var water := ShaderMaterial.new()
		water.shader = SHEET
		water.render_priority = sheet
		water.set_shader_parameter("flow_noise", NOISE)
		water.set_shader_parameter("width", width)
		for key: String in look:
			water.set_shader_parameter(key, look[key])
		part.material_override = water
		_place(part, VISIBLE_TO)
	var foot := Vector3(0.0, 0.05 - drop, throw + lip * 0.6)
	_add_boil(foot, width, look)
	if with_spray:
		_add_spray(foot, width, drop, look)
	if bow > 0.0:
		_add_bow(foot, bow)


func _process(_delta: float) -> void:
	if _clock == null:
		_clock = _find_clock()
		if _clock == null:
			set_process(false)
			return
	if _bow != null:
		_bow.visible = _clock.time_of_day > BOW_HOURS.x and _clock.time_of_day < BOW_HOURS.y


func _find_clock() -> DayNightCycle:
	var land := get_parent()
	while land != null:
		for child in land.get_children():
			if child is DayNightCycle:
				return child
		land = land.get_parent()
	return null


## The sheet: level over the lip, then the arc of falling water. UV.y counts metres along it.
func _sheet(width: float, drop: float, front: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	var last := Vector2(-lip, 0.0)
	var bulk := minf(throw / THROW, 1.0)
	for row in ROWS + 1:
		var share := float(row) / ROWS
		var fall := pow(share, 1.5)
		var out := lerpf(-lip, 0.0, minf(share * 8.0, 1.0)) + throw * sqrt(fall)
		var spot := Vector2(out + front * 0.22 * bulk, 0.06 - fall * (drop + 0.25))
		along += spot.distance_to(last)
		last = spot
		var flare := 1.0 + 0.16 * fall
		for column in COLUMNS + 1:
			var across := float(column) / COLUMNS
			var bulge := cos((across - 0.5) * PI) * 0.45 * bulk * sqrt(fall)
			var fold := sin(across * 17.0 + front * 2.0) * 0.12 * bulk * sqrt(fall)
			tool.set_color(Color(fall, front, 0.0))
			tool.set_uv(Vector2(across, along))
			tool.add_vertex(Vector3((across - 0.5) * width * flare, spot.y, spot.x + bulge + fold))
	var side := COLUMNS + 1
	for row in ROWS:
		for column in COLUMNS:
			var a := row * side + column
			for index: int in [a, a + 1, a + side, a + 1, a + side + 1, a + side]:
				tool.add_index(index)
	tool.generate_normals()
	return tool.commit()


func _add_boil(foot: Vector3, width: float, look: Dictionary) -> void:
	var disc := PlaneMesh.new()
	disc.size = Vector2.ONE * width * 2.3
	disc.subdivide_width = BOIL_CELLS
	disc.subdivide_depth = BOIL_CELLS
	var foam := ShaderMaterial.new()
	foam.shader = BOIL
	foam.render_priority = 2
	foam.set_shader_parameter("flow_noise", NOISE)
	foam.set_shader_parameter("metres", width * 2.3)
	foam.set_shader_parameter("finer", clampf(4.0 / width, 1.0, 2.5))
	foam.set_shader_parameter("heave", minf(width * 0.05, 0.22))
	foam.set_shader_parameter("soft_foot", float(look.get("soft_foot", 0.0)))
	if look.has("boil_color"):
		foam.set_shader_parameter("foam_color", look["boil_color"])
	disc.material = foam
	var part := MeshInstance3D.new()
	part.name = "Boil"
	part.mesh = disc
	part.position = foot + Vector3(0.0, 0.05, width * 0.25)
	_place(part, VISIBLE_TO)


func _add_spray(foot: Vector3, width: float, drop: float, sheets: Dictionary) -> void:
	var spray := GPUParticles3D.new()
	spray.name = "Spray"
	spray.amount = 34
	spray.lifetime = 3.4
	spray.preprocess = 3.4
	spray.randomness = 0.5
	spray.position = foot
	spray.visibility_aabb = AABB(
		Vector3(-width * 1.4, -1.0, -3.0), Vector3(width * 2.8, drop * 0.7 + 3.0, 9.0)
	)
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = Vector3(width * 0.55, 0.2, 0.6)
	motion.direction = Vector3(0.0, 0.8, 0.6)
	motion.spread = 32.0
	motion.initial_velocity_min = 0.5
	motion.initial_velocity_max = 1.5
	motion.gravity = Vector3(0.05, -0.1, 0.0)
	motion.scale_min = 0.7
	motion.scale_max = 1.5
	var growth := Curve.new()
	growth.max_value = 2.4
	growth.add_point(Vector2(0.0, 0.8))
	growth.add_point(Vector2(1.0, 2.4))
	var grown := CurveTexture.new()
	grown.curve = growth
	motion.scale_curve = grown
	spray.process_material = motion
	var card := QuadMesh.new()
	card.size = Vector2.ONE * clampf(width * 0.42, 1.2, 2.6)
	var look := ShaderMaterial.new()
	look.shader = SPRAY
	look.render_priority = 3
	look.set_shader_parameter("flow_noise", NOISE)
	look.set_shader_parameter("lit_color", SPRAY_COLOR)
	look.set_shader_parameter("cool_color", SPRAY_SHADE)
	look.set_shader_parameter("density", float(sheets.get("mist", 0.34)))
	look.set_shader_parameter("soft_depth", float(sheets.get("mist_depth", 0.2)))
	card.material = look
	spray.draw_pass_1 = card
	_place(spray, SPRAY_TO)


func _add_bow(foot: Vector3, radius: float) -> void:
	var card := QuadMesh.new()
	card.size = Vector2(radius * 2.0, radius)
	var look := ShaderMaterial.new()
	look.shader = RAINBOW
	look.render_priority = 4
	look.set_shader_parameter("flow_noise", NOISE)
	card.material = look
	_bow = MeshInstance3D.new()
	_bow.name = "Rainbow"
	_bow.mesh = card
	_bow.position = foot + Vector3(radius * 0.15, radius * 0.5, 2.6)
	_place(_bow, SPRAY_TO)


func _place(part: GeometryInstance3D, reach: float) -> void:
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.visibility_range_end = reach
	add_child(part)
