## Grey playable version of La Sentina: the route, the three water heights and the sizes, tried
## with the real Wren before any modelling. Everything comes from data/sentina_layout.json.
## The boss, the kappa and the great sluice are single "use" points to be replaced.
class_name SentinaGraybox
extends Node3D

## The water finished moving to a new named height.
signal water_settled(level: String)
## A story flag of the dungeon was set.
signal flag_set(flag: StringName)

const PLAYER := preload("res://src/gameplay/player/player.tscn")
const WALL := 0.6
const WORLD_LAYER := 1
const SWIM_LAYER := 64
const USE_RANGE := 2.2
const WHEEL_BED := "res://audio/ambience/amb_sentina_wheel_01.ogg"
const RISE_SOUND := "res://audio/sfx/sfx_sentina_water_rise_01.wav"
const HANDWHEEL_SOUND := "res://audio/sfx/sfx_sentina_handwheel_01.wav"
const GATE_SOUNDS := "res://audio/sfx/sfx_sentina_gate_%02d.wav"
## The boat deck over the water it floats on (m).
const BOAT_FREEBOARD := 0.35
const COLORS := {
	"floor": Color(0.55, 0.57, 0.5),
	"wall": Color(0.42, 0.44, 0.4),
	"wood": Color(0.45, 0.32, 0.2),
	"gate": Color(0.6, 0.3, 0.2),
	"point": Color(0.9, 0.7, 0.2),
	"kappa": Color(0.35, 0.5, 0.3),
}

@export var with_player := true
## Ceilings hide the whole plan from above; screenshots of the plan turn them off.
@export var with_ceilings := true

var layout: SentinaLayout
var player: Player
var water_level := 0.0
var water_name := "mid"
var flags: Dictionary[StringName, bool] = {}
var boat: AnimatableBody3D

var _water: MeshInstance3D
var _swim: AnimatableBody3D
var _wheel: Node3D
var _gates: Dictionary[StringName, Array] = {}
var _materials: Dictionary[String, StandardMaterial3D] = {}
var _from := 0.0
var _to := 0.0
var _clock := -1.0


func _ready() -> void:
	layout = SentinaLayout.load_from()
	water_name = layout.data["water"]["start"]
	water_level = layout.water_height(water_name)
	_build_light()
	for entry: Dictionary in layout.data["spaces"]:
		_build_space(entry)
	for pit: Dictionary in layout.data["pits"]:
		var rect := SentinaLayout.rect_of(pit)
		_slab(rect, float(pit["floor"]) - WALL, float(pit["floor"]), "floor")
		_pit_walls(rect, float(pit["floor"]), float(layout.space(pit["space"])["floor"]) - WALL)
	for ramp: Dictionary in layout.data["ramps"]:
		_build_ramp(_vec(ramp["from"]), _vec(ramp["to"]), float(ramp["width"]))
	for block: Dictionary in layout.data["blocks"]:
		_slab(SentinaLayout.rect_of(block), block["y0"], block["y1"], "wood")
	for gate: Dictionary in layout.data["gates"]:
		var body := _slab(SentinaLayout.rect_of(gate), gate["y0"], gate["y1"], "gate")
		var held: Array = _gates.get_or_add(StringName(gate["flag"]), [])
		held.append(body)
	for point: Dictionary in layout.data["points"]:
		_build_point(point)
	for prop: Dictionary in layout.data["props"]:
		_build_prop(prop["kind"], _vec(prop["at"]))
	for placed: Dictionary in layout.data["models"]:
		_build_model(placed)
	_build_boat()
	_build_wheel()
	_build_water()
	if with_player:
		_build_player()


func _physics_process(delta: float) -> void:
	_wheel.rotate_x(delta * (0.0 if has_flag(&"ruota_ferma") else 0.35))
	if _clock >= 0.0:
		_move_water(delta)
	if player == null:
		return
	var depth := water_level - player.global_position.y
	player.environment_speed_scale = StillmereWater.speed_scale(depth)
	player.sprint_allowed = not StillmereWater.blocks_sprint(depth)
	player.water_surface_y = water_level if depth > 0.0 else NAN


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"interact"):
		interact()


## Uses the nearest point within reach. Returns its id, empty if there is none.
func interact() -> StringName:
	if player == null:
		return &""
	for point: Dictionary in layout.data["points"]:
		if player.global_position.distance_to(_vec(point["at"])) <= USE_RANGE:
			return StringName(point["id"]) if use(point["id"]) else &""
	return &""


## Does what the point with this id does, wherever Wren is. False if it cannot be used yet.
func use(id: String) -> bool:
	for point: Dictionary in layout.data["points"]:
		if point["id"] != id:
			continue
		if point.has("needs") and not has_flag(StringName(point["needs"])):
			return false
		if point.has("water"):
			_play(load(HANDWHEEL_SOUND), _vec(point["at"]) + Vector3.UP)
			set_water(point["water"])
		if point.has("flag"):
			set_flag(StringName(point["flag"]))
		if point.has("to") and player != null:
			player.global_position = _vec(point["to"])
			player.velocity = Vector3.ZERO
			player.reset_physics_interpolation()
		return true
	return false


## Starts moving the water to "low", "mid" or "high", after the delay of the chain bell.
func set_water(level: String) -> void:
	if level == water_name and _clock < 0.0:
		return
	water_name = level
	_from = water_level
	_to = layout.water_height(level)
	_clock = 0.0
	# Only the rising water has a voice for now.
	if _to > _from:
		_play(load(RISE_SOUND), Vector3(_water.position.x, _to, _water.position.z), 80.0)


## True while the water has not reached its new height.
func is_water_moving() -> bool:
	return _clock >= 0.0


func has_flag(flag: StringName) -> bool:
	return flags.get(flag, false)


## Sets a story flag and opens the gates that waited for it.
func set_flag(flag: StringName) -> void:
	if has_flag(flag):
		return
	flags[flag] = true
	var opened: Array = _gates.get(flag, [])
	if not opened.is_empty():
		_play(load(GATE_SOUNDS % randi_range(1, 2)), (opened[0] as Node3D).position)
	for body: Node in opened:
		body.queue_free()
	var wheel_voice := get_node_or_null(^"WheelSound") as LandSpot
	if flag == &"ruota_ferma" and wheel_voice != null:
		wheel_voice.stop()
	flag_set.emit(flag)


func _move_water(delta: float) -> void:
	var water: Dictionary = layout.data["water"]
	_clock += delta
	var t := clampf((_clock - float(water["delay"])) / float(water["seconds"]), 0.0, 1.0)
	water_level = lerpf(_from, _to, t)
	_place_water()
	if t >= 1.0:
		_clock = -1.0
		water_settled.emit(water_name)


func _place_water() -> void:
	_water.position.y = water_level
	# Wren floats with her head out: an unseen floor keeps her at swimming depth.
	_swim.position.y = water_level - StillmereWater.DEEP_MIN - 0.5
	var rest: float = layout.data["boat"]["rest"]
	boat.position.y = maxf(rest + 0.3, water_level + BOAT_FREEBOARD) - 0.3


## One sound at one place, freed when it ends.
func _play(stream: AudioStream, at: Vector3, reach := 40.0) -> void:
	var voice := AudioStreamPlayer3D.new()
	voice.stream = stream
	voice.bus = &"SFX"
	voice.position = at
	voice.unit_size = reach / 8.0
	voice.max_distance = reach
	add_child(voice)
	voice.finished.connect(voice.queue_free)
	voice.play()


func _build_space(entry: Dictionary) -> void:
	var rect := SentinaLayout.rect_of(entry)
	var low: float = entry["floor"]
	var high: float = entry["ceiling"]
	for piece in layout.floor_rects(entry):
		_slab(piece, low - WALL, low, "floor")
	if with_ceilings:
		_slab(rect, high, high + WALL, "wall", false)
	for side in SentinaLayout.SIDES:
		_build_wall(entry["id"], side, rect, low, high)
	if entry["name"] != "":
		var at := rect.get_center()
		_label(entry["name"], Vector3(at.x, low + 3.0, at.y))


## One wall of a space, just outside its footprint, with its doorways left open.
func _build_wall(id: String, side: StringName, rect: Rect2, low: float, high: float) -> void:
	var along_z := side == &"west" or side == &"east"
	var start := rect.position.y if along_z else rect.position.x
	var end := rect.end.y if along_z else rect.end.x
	var at := start
	for door in layout.openings(id, side):
		_wall_piece(side, rect, at, door["from"], low - WALL, high)
		_wall_piece(side, rect, door["from"], door["to"], low - WALL, door["y0"])
		_wall_piece(side, rect, door["from"], door["to"], door["y1"], high)
		at = door["to"]
	_wall_piece(side, rect, at, end, low - WALL, high)


func _wall_piece(side: StringName, rect: Rect2, a: float, b: float, y0: float, y1: float) -> void:
	if b - a < 0.01 or y1 - y0 < 0.01:
		return
	# Half thickness: the neighbour builds the other half on its own side of the shared edge.
	var thick := WALL * 0.5
	var piece: Rect2
	match side:
		&"west":
			piece = Rect2(rect.position.x, a, thick, b - a)
		&"east":
			piece = Rect2(rect.end.x - thick, a, thick, b - a)
		&"north":
			piece = Rect2(a, rect.position.y, b - a, thick)
		&"south":
			piece = Rect2(a, rect.end.y - thick, b - a, thick)
	_slab(piece, y0, y1, "wall")


func _pit_walls(rect: Rect2, bottom: float, top: float) -> void:
	for piece: Rect2 in [
		Rect2(rect.position.x - WALL, rect.position.y, WALL, rect.size.y),
		Rect2(rect.end.x, rect.position.y, WALL, rect.size.y),
		Rect2(rect.position.x, rect.position.y - WALL, rect.size.x, WALL),
		Rect2(rect.position.x, rect.end.y, rect.size.x, WALL),
	]:
		_slab(piece, bottom, top, "wall")


func _slab(rect: Rect2, y0: float, y1: float, look: String, solid := true) -> Node3D:
	var size := Vector3(rect.size.x, y1 - y0, rect.size.y)
	var center := Vector3(rect.get_center().x, (y0 + y1) * 0.5, rect.get_center().y)
	return _box(size, Transform3D(Basis.IDENTITY, center), look, solid)


func _build_ramp(from: Vector3, to: Vector3, width: float) -> void:
	var run := to - from
	var forward := run.normalized()
	var right := forward.cross(Vector3.UP).normalized()
	var up := right.cross(forward)
	var basis := Basis(right, up, -forward)
	var center := (from + to) * 0.5 - up * 0.15
	_box(Vector3(width, 0.3, run.length()), Transform3D(basis, center), "wood", true)


func _box(size: Vector3, at: Transform3D, look: String, solid: bool) -> Node3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = _material(look)
	var view := MeshInstance3D.new()
	view.mesh = mesh
	if not solid:
		view.transform = at
		add_child(view)
		return view
	var body := StaticBody3D.new()
	body.collision_layer = WORLD_LAYER
	body.collision_mask = 0
	body.transform = at
	body.add_child(view)
	body.add_child(_shape(size))
	add_child(body)
	return body


func _shape(size: Vector3) -> CollisionShape3D:
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	return shape


func _material(look: String) -> StandardMaterial3D:
	if not _materials.has(look):
		var material := StandardMaterial3D.new()
		material.albedo_color = COLORS[look]
		material.roughness = 0.9
		_materials[look] = material
	return _materials[look]


func _label(text: String, at: Vector3) -> void:
	var label := Label3D.new()
	label.text = text
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.pixel_size = 0.008
	label.outline_size = 8
	label.position = at
	add_child(label)


func _build_point(point: Dictionary) -> void:
	var at := _vec(point["at"])
	if point.has("water"):
		var sluice := SentinaProps.create("hand_wheel")
		sluice.position = at
		add_child(sluice)
	else:
		var post := Vector3(0.25, 1.0, 0.25)
		_box(post, Transform3D(Basis.IDENTITY, at + Vector3.UP * 0.5), "point", false)
	_label(point["label"], at + Vector3.UP * 1.7)
	var lamp := OmniLight3D.new()
	lamp.light_color = Color(1.0, 0.8, 0.45)
	lamp.omni_range = 6.0
	lamp.position = at + Vector3.UP * 1.4
	add_child(lamp)


func _build_prop(kind: String, at: Vector3) -> void:
	match kind:
		"bed":
			_box(
				Vector3(1.0, 0.5, 2.0),
				Transform3D(Basis.IDENTITY, at + Vector3(0, 0.25, 0.6)),
				"wood",
				true
			)
		"kappa":
			_box(
				Vector3(0.6, 1.0, 0.5),
				Transform3D(Basis.IDENTITY, at + Vector3.UP * 0.5),
				"kappa",
				false
			)
		"fire":
			_box(
				Vector3(0.8, 0.3, 0.8),
				Transform3D(Basis.IDENTITY, at + Vector3.UP * 0.15),
				"gate",
				false
			)
			var light := OmniLight3D.new()
			light.light_color = Color(1.0, 0.6, 0.3)
			light.light_energy = 2.0
			light.omni_range = 10.0
			light.position = at + Vector3.UP
			add_child(light)


## A painted model of the plan, with its boxes to bump into: [x, y, z, side] is a cube and
## [x, y, z, width, height, depth] a box, both in the space of the model.
func _build_model(placed: Dictionary) -> void:
	var model := SentinaProps.create(placed["model"])
	model.position = _vec(placed["at"])
	model.rotation_degrees.y = placed["turn"]
	add_child(model)
	for box: Array in placed["solids"]:
		var size := Vector3(box[3], box[3], box[3])
		if box.size() > 4:
			size = Vector3(box[3], box[4], box[5])
		var at := model.transform * Vector3(box[0], box[1], box[2])
		_block((model.basis * size).abs(), at)


func _build_boat() -> void:
	var info: Dictionary = layout.data["boat"]
	var size := Vector3(info["size"][0], 0.3, info["size"][1])
	boat = AnimatableBody3D.new()
	boat.name = "Boat"
	boat.collision_layer = WORLD_LAYER
	boat.collision_mask = 0
	var shape := _shape(size)
	shape.position.y = 0.15
	boat.add_child(SentinaProps.create("punt"))
	boat.add_child(shape)
	boat.position = Vector3(info["at"][0], 0.0, info["at"][1])
	add_child(boat)


func _build_wheel() -> void:
	var info: Dictionary = layout.data["wheel"]
	var center := _vec(info["center"])
	var radius: float = info["radius"]
	_wheel = Node3D.new()
	_wheel.name = "Wheel"
	_wheel.position = center
	add_child(_wheel)
	_wheel.add_child(SentinaProps.create("great_wheel"))
	var ground := Vector3(center.x, 0.0, center.z)
	var frame := SentinaProps.create("wheel_frame")
	frame.position = ground
	add_child(frame)
	# Wren stops at the frame and at the low part of the rim.
	var reach := float(info["width"]) + 1.1
	_block(Vector3(reach, 2.0, radius * 1.32), ground + Vector3.UP)
	var chain := SentinaProps.create("bucket_chain")
	chain.position = _vec(info["buckets"])
	add_child(chain)
	var voice := LandSpot.new()
	voice.name = "WheelSound"
	voice.stream = load(WHEEL_BED)
	voice.position = center
	voice.unit_size = 6.0
	voice.max_distance = 60.0
	add_child(voice)
	_block(Vector3(2.6, 2.0, 4.6), chain.position + Vector3(0, 1.0, 1.4))


## An unseen solid box: the collision of a model.
func _block(size: Vector3, center: Vector3) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = WORLD_LAYER
	body.collision_mask = 0
	body.position = center
	body.add_child(_shape(size))
	add_child(body)


func _build_water() -> void:
	var bounds := SentinaLayout.rect_of(layout.data["spaces"][0])
	for entry: Dictionary in layout.data["spaces"]:
		bounds = bounds.merge(SentinaLayout.rect_of(entry))
	var mesh := PlaneMesh.new()
	mesh.size = bounds.size
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.12, 0.28, 0.26, 0.72)
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.roughness = 0.15
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.material = material
	_water = MeshInstance3D.new()
	_water.mesh = mesh
	_water.position = Vector3(bounds.get_center().x, water_level, bounds.get_center().y)
	add_child(_water)
	_swim = AnimatableBody3D.new()
	_swim.name = "SwimDepth"
	_swim.collision_layer = SWIM_LAYER
	_swim.collision_mask = 0
	_swim.add_child(_shape(Vector3(bounds.size.x, 1.0, bounds.size.y)))
	_swim.position = Vector3(bounds.get_center().x, 0.0, bounds.get_center().y)
	add_child(_swim)
	_place_water()


func _build_light() -> void:
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.08, 0.09, 0.12)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.75, 0.75, 0.85)
	environment.ambient_light_energy = 0.55
	var sky := WorldEnvironment.new()
	sky.environment = environment
	add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -30, 0)
	sun.light_energy = 0.5
	add_child(sun)


func _build_player() -> void:
	player = PLAYER.instantiate()
	add_child(player)
	player.collision_mask |= SWIM_LAYER
	player.global_position = _vec(layout.data["spawn"])
	player.reset_physics_interpolation()
	if player.camera_rig != null:
		player.camera_rig.yaw = deg_to_rad(layout.data["spawn_yaw_deg"])


func _vec(value: Array) -> Vector3:
	return Vector3(value[0], value[1], value[2])
