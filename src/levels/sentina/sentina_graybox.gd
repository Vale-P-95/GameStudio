## The playable plan of La Sentina: the route, the three water heights, the painted walls and the
## furnishings. Everything comes from data/sentina_layout.json.
## The boss, the kappa and the great sluice are single "use" points to be replaced.
class_name SentinaGraybox
extends Node3D

## The water finished moving to a new named height.
signal water_settled(level: String)
## A story flag of the dungeon was set.
signal flag_set(flag: StringName)

const PLAYER := preload("res://src/gameplay/player/player.tscn")
## The Tarantasio that only watches in the Throat: its painted model and idle clip, no brain.
const WATCHER := preload("res://assets/art/creatures/tarantasio/tarantasio_rigged.glb")
const WALL := 0.6
## Height of the unseen solid over each ceiling (m), more than Wren's ledge grab reaches.
const CEILING_DEPTH := 4.0
const WORLD_LAYER := 1
const SWIM_LAYER := 64
const USE_RANGE := 2.2
const WHEEL_BED := "res://audio/ambience/amb_sentina_wheel_01.ogg"
const RISE_SOUND := "res://audio/sfx/sfx_sentina_water_rise_01.wav"
const HANDWHEEL_SOUND := "res://audio/sfx/sfx_sentina_handwheel_01.wav"
const GATE_SOUNDS := "res://audio/sfx/sfx_sentina_gate_%02d.wav"
## The boat deck over the water it floats on (m).
const BOAT_FREEBOARD := 0.35
## Painted surfaces of the plan: texture, metres covered by one tile, tint. Triplanar, so a box of
## any size keeps the stones at their real size.
const SURFACES := {
	"floor": ["ashlar", 6.0, Color(0.52, 0.5, 0.58)],
	"floor_wet": ["ashlar", 6.0, Color(0.42, 0.42, 0.52)],
	"wall": ["ashlar", 4.0, Color(0.66, 0.64, 0.76)],
	"wall_wet": ["ashlar_moss", 6.0, Color(0.62, 0.67, 0.7)],
	"ceiling": ["wood_dark", 4.0, Color(0.5, 0.48, 0.56)],
	"wood": ["wood", 4.0, Color(0.74, 0.6, 0.47)],
	"gate": ["wood_dark", 2.0, Color(1.0, 0.75, 0.62)],
}
## Spaces whose floor is below this are the wet ones, with mossy walls (m).
const WET_BELOW := 0.5
## Run of one step drawn on a ramp; Wren still walks the smooth slope underneath (m).
const TREAD := 0.5
## Frame height and width of the doorway model (m).
const DOOR := Vector2(4.0, 3.4)
## Where the furnishings of each zone are listed.
const DRESSING := "res://src/levels/sentina/data/dressing/"
## Pieces that hang on a wall or a vault and stick out of it: the camera meets them as drawn.
const CAMERA_WALLS: Array[String] = [
	"approdo_stair_arch",
	"chiuse_gears",
	"chiuse_lunette",
	"chiuse_vault",
	"chiuse_weights",
	"chiuse_winch",
	"east_hall_door",
	"east_pit_arch",
	"east_vault_rib",
	"east_wheel_door",
	"gola_wall_door",
	"kappa_arch",
	"kappa_grate_winch",
	"kappa_niche",
	"sala_gable_frame",
	"sala_gallery",
	"sala_hearth_dress",
	"sala_window",
	"sala_window_low",
	"scala_rampa_north",
	"scala_rampa_south",
	"scala_salita_east",
	"scala_salita_west",
	"sotto_corridor_brace",
	"sotto_door_head",
	"sotto_rib",
	"sotto_rib_door",
	"sotto_shield_rail",
	"sotto_vault_boards",
	"volte_arch",
	"volte_recess",
	"volte_vault_a",
	"volte_vault_b",
	"volte_vault_c",
	"volte_vault_end",
	"west_gable_truss",
	"west_vault",
	"west_vault_end",
]
## Grates, full of gaps: for the camera each is one box.
const CAMERA_BOXES: Array[String] = [
	"approdo_gate",
	"east_big_grate",
	"gola_portcullis",
]
## Furnishings that give light: position in the model, energy and reach.
const LAMPS := {
	"wall_lantern": [Vector3(0.0, -0.2, 0.6), 1.5, 7.5],
	"brazier": [Vector3(0.0, 1.7, 0.0), 2.2, 10.0],
	"stove": [Vector3(0.0, 0.7, 0.9), 1.0, 5.0],
}
## Flames against the violet shadows of the plates: their colour, and how much they are raised.
const LAMP_WARM := Color(1.0, 0.64, 0.32)
const LAMP_BOOST := 1.25
## Furnishings lit by the sky or through coloured glass, not by a flame.
const LAMP_TINTS: Dictionary[String, Color] = {
	"east_skylight": Color(0.76, 0.85, 1.0),
	"east_window": Color(0.68, 0.58, 1.0),
	"west_window": Color(0.68, 0.58, 1.0),
}
## Beams under the skylight grates of the wheel hall and of the kappa well: top, radius at the
## top, radius at the floor and height (m).
const SHAFTS: Array = [
	[Vector3(12.0, 17.6, 12.0), 1.4, 4.2, 17.6],
	[Vector3(51.0, 8.6, 12.0), 1.4, 3.0, 8.6],
]
## The water of the sluices: dark green, clear over the first step, with the lamps broken on it.
const WATER_LOOK := {
	"deep_color": Color("#12302F"),
	"shallow_color": Color("#2C5C55"),
	"foam_color": Color("#B9CCC8"),
	"depth_fade": 2.6,
	"alpha_shallow": 0.25,
	"alpha_deep": 0.9,
	"sky_shine": 0.5,
	"foam_distance": 0.07,
	"foam_strength": 0.4,
	"shore_fade": 0.3,
	"wave_scale": 0.2,
	"wave_strength": 0.35,
	"fresnel_strength": 0.0,
	"reflection_strength": 1.0,
}
const COLORS := {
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
var boss: SentinaBoss
## Buckets fallen off the chain: they float, and Wren rides them up to the balcony.
var floats: Array[AnimatableBody3D] = []
var watcher: Node3D
## Where Wren comes back after a fall; the landing until something else sets it.
var restart_at := Vector3.ZERO
var _was_dead := false

var _water: MeshInstance3D
var _swim: AnimatableBody3D
var _wheel: Node3D
var _gates: Dictionary[StringName, Array] = {}
var _materials: Dictionary[String, StandardMaterial3D] = {}
var _camera_walls := CameraWalls.new()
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
		_slab(rect, float(pit["floor"]) - WALL, float(pit["floor"]), "floor_wet")
		_pit_walls(rect, float(pit["floor"]), float(layout.space(pit["space"])["floor"]) - WALL)
	for link: Dictionary in layout.data["links"]:
		_build_doorway(link)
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
	_build_dressings()
	_build_boat()
	_build_wheel()
	_build_floats()
	_build_watcher()
	_build_water()
	_build_shafts()
	boss = SentinaBoss.new()
	boss.name = "Boss"
	add_child(boss)
	boss.setup(self, _wheel)
	if with_player:
		_build_player()
	add_child(PaintWarmup.new())


func _physics_process(delta: float) -> void:
	# During the fight the boss drives the wheel itself.
	var voice := get_node_or_null(^"WheelSound") as Node3D
	if voice != null:
		voice.position = _wheel.position
	if not boss.active:
		_wheel.rotate_x(delta * (0.0 if has_flag(&"ruota_ferma") else 0.35))
	if _clock >= 0.0:
		_move_water(delta)
	if player == null:
		return
	var dead := player.state == Player.State.DEAD
	if _was_dead and not dead:
		player.global_position = restart_at
		player.reset_physics_interpolation()
		if player.camera_rig != null:
			player.camera_rig.snap()
	_was_dead = dead
	var depth := water_level - player.global_position.y
	player.environment_speed_scale = StillmereWater.speed_scale(depth)
	player.sprint_allowed = not StillmereWater.blocks_sprint(depth)
	player.water_surface_y = water_level if depth > 0.0 else NAN


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"interact"):
		interact()


## Uses the nearest point within reach. Returns its id, empty if there is none.
func interact() -> StringName:
	if player == null or player.state == Player.State.DEAD:
		return &""
	if boss.hook():
		return &"pertica"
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
		if point.has("boss"):
			boss.start()
		if point.has("stops_water"):
			return boss.stop_water()
		if point.has("water"):
			_play(load(HANDWHEEL_SOUND), _vec(point["at"]) + Vector3.UP)
			set_water(point["water"])
		if point.has("flag"):
			set_flag(StringName(point["flag"]))
		if point.has("to") and player != null:
			player.global_position = _vec(point["to"])
			player.velocity = Vector3.ZERO
			player.reset_physics_interpolation()
			if player.camera_rig != null:
				player.camera_rig.snap()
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
	# Head and neck stay above the water, whatever its height.
	watcher.position.y = water_level - float(layout.data["watcher"]["depth"])
	for bucket in floats:
		bucket.position.y = maxf(0.0, water_level + BOAT_FREEBOARD - 0.55)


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
		_slab(piece, low - WALL, low, "floor_wet" if low < WET_BELOW else "floor")
	if with_ceilings:
		_slab(rect, high, high + WALL, "ceiling", false)
	# Solid even when not drawn, or Wren climbs over the walls; deep, so that she finds no
	# ledge on top of a low passage from the taller room beside it.
	var lid := Vector3(rect.size.x, CEILING_DEPTH, rect.size.y)
	var middle := rect.get_center()
	_block(lid, Vector3(middle.x, high + CEILING_DEPTH * 0.5, middle.y))
	for side in SentinaLayout.SIDES:
		_build_wall(entry, side, "wall_wet" if low < WET_BELOW else "wall")


## One wall of a space, just outside its footprint, with its doorways left open.
func _build_wall(entry: Dictionary, side: StringName, look: String) -> void:
	var rect := SentinaLayout.rect_of(entry)
	var low: float = entry["floor"]
	var high: float = entry["ceiling"]
	var along_z := side == &"west" or side == &"east"
	var start := rect.position.y if along_z else rect.position.x
	var end := rect.end.y if along_z else rect.end.x
	var at := start
	for door in layout.openings(entry["id"], side):
		_wall_piece(side, rect, Vector4(at, door["from"], low - WALL, high), look)
		_wall_piece(side, rect, Vector4(door["from"], door["to"], low - WALL, door["y0"]), look)
		_wall_piece(side, rect, Vector4(door["from"], door["to"], door["y1"], high), look)
		at = door["to"]
	_wall_piece(side, rect, Vector4(at, end, low - WALL, high), look)


## `span` is (from, to) along the wall and (bottom, top).
func _wall_piece(side: StringName, rect: Rect2, span: Vector4, look: String) -> void:
	var a := span.x
	var b := span.y
	if b - a < 0.01 or span.w - span.z < 0.01:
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
	_slab(piece, span.z, span.w, look)


func _pit_walls(rect: Rect2, bottom: float, top: float) -> void:
	for piece: Rect2 in [
		Rect2(rect.position.x - WALL, rect.position.y, WALL, rect.size.y),
		Rect2(rect.end.x, rect.position.y, WALL, rect.size.y),
		Rect2(rect.position.x, rect.position.y - WALL, rect.size.x, WALL),
		Rect2(rect.position.x, rect.end.y, rect.size.x, WALL),
	]:
		_slab(piece, bottom, top, "wall_wet")


func _slab(rect: Rect2, y0: float, y1: float, look: String, solid := true) -> Node3D:
	var size := Vector3(rect.size.x, y1 - y0, rect.size.y)
	var center := Vector3(rect.get_center().x, (y0 + y1) * 0.5, rect.get_center().y)
	return _box(size, Transform3D(Basis.IDENTITY, center), look, solid)


## A smooth slope to walk on, drawn as a stair.
func _build_ramp(from: Vector3, to: Vector3, width: float) -> void:
	var run := to - from
	var forward := run.normalized()
	var right := forward.cross(Vector3.UP).normalized()
	var up := right.cross(forward)
	var slope := Basis(right, up, -forward)
	var center := (from + to) * 0.5 - up * 0.15
	var size := Vector3(width, 0.3, run.length())
	var body := StaticBody3D.new()
	body.collision_layer = WORLD_LAYER
	body.collision_mask = 0
	body.transform = Transform3D(slope, center)
	body.add_child(_shape(size))
	add_child(body)
	var level := Vector3(run.x, 0.0, run.z)
	var steps := ceili(level.length() / TREAD)
	var flat := Basis.looking_at(level.normalized(), Vector3.UP)
	var step := Vector3(width, 0.45, level.length() / steps)
	for i in steps:
		var at := from.lerp(to, (i + 0.5) / steps) - Vector3.UP * (step.y * 0.5)
		_box(step, Transform3D(flat, at), "floor", false)


## The stone and oak frame of the doorway between two spaces, on the edge they share.
func _build_doorway(link: Dictionary) -> void:
	var a := SentinaLayout.rect_of(layout.space(link["a"]))
	var side := SentinaLayout.side_towards(a, SentinaLayout.rect_of(layout.space(link["b"])))
	var middle: float = (float(link["from"]) + float(link["to"])) * 0.5
	var frame := SentinaProps.create("doorframe")
	match side:
		&"west":
			frame.position = Vector3(a.position.x, link["y0"], middle)
		&"east":
			frame.position = Vector3(a.end.x, link["y0"], middle)
		&"north":
			frame.position = Vector3(middle, link["y0"], a.position.y)
		&"south":
			frame.position = Vector3(middle, link["y0"], a.end.y)
	if side == &"west" or side == &"east":
		frame.rotation_degrees.y = 90.0
	frame.scale = Vector3(
		(float(link["to"]) - float(link["from"])) / DOOR.x,
		(float(link["y1"]) - float(link["y0"])) / DOOR.y,
		1.0
	)
	add_child(frame)


## The furnishings of each zone: every file of DRESSING holds "dressing" as [model, x, y, z, turn],
## "solids" as the box to bump into by model, and "lamps" as [x, y, z, energy, reach] by model.
func _build_dressings() -> void:
	for file in DirAccess.get_files_at(DRESSING):
		if not file.ends_with(".json"):
			continue
		var zone: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DRESSING + file))
		var lamps := LAMPS.duplicate()
		for piece: String in zone["lamps"]:
			var lamp: Array = zone["lamps"][piece]
			lamps[piece] = [_vec(lamp.slice(0, 3)), lamp[3], lamp[4]]
		for item: Array in zone["dressing"]:
			_build_dressing(item, zone["solids"], lamps)


## One furnishing: [model, x, y, z, turn], with the box to bump into and the light of its kind.
func _build_dressing(item: Array, boxes: Dictionary, lamps: Dictionary) -> void:
	var piece: String = item[0]
	var solids: Array = []
	if boxes.has(piece):
		solids.append(boxes[piece])
	_build_model({"model": piece, "at": item.slice(1, 4), "turn": item[4], "solids": solids})
	if not lamps.has(piece):
		return
	var lamp := OmniLight3D.new()
	lamp.light_color = LAMP_TINTS.get(piece, LAMP_WARM)
	lamp.light_energy = lamps[piece][1] * (1.0 if LAMP_TINTS.has(piece) else LAMP_BOOST)
	lamp.omni_range = lamps[piece][2]
	var turned := Basis(Vector3.UP, deg_to_rad(item[4]))
	lamp.position = _vec(item.slice(1, 4)) + turned * (lamps[piece][0] as Vector3)
	add_child(lamp)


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
		material.albedo_color = COLORS.get(look, Color.WHITE)
		if SURFACES.has(look):
			var entry: Array = SURFACES[look]
			material.albedo_texture = load(SentinaProps.PAINT % entry[0])
			material.normal_enabled = true
			var normal := "wood" if String(entry[0]).begins_with("wood") else String(entry[0])
			material.normal_texture = load(SentinaProps.PAINT % (normal + "_normal"))
			material.uv1_triplanar = true
			material.uv1_world_triplanar = true
			material.uv1_scale = Vector3.ONE / float(entry[1])
			material.albedo_color = entry[2]
		# The stones of the dungeon catch the lamps; in the damp rooms puddles mirror them.
		material.roughness = 0.55 if look == "floor" else 0.9
		if look == "floor_wet":
			_wet(material)
		_materials[look] = material
	return _materials[look]


## Patches of standing water on the stones: a world-space noise drives the roughness.
func _wet(material: StandardMaterial3D) -> void:
	var noise := FastNoiseLite.new()
	noise.frequency = 0.012
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0.4, 0.62])
	ramp.colors = PackedColorArray([Color(0.1, 0.1, 0.1), Color(0.75, 0.75, 0.75)])
	var puddles := NoiseTexture2D.new()
	puddles.seamless = true
	puddles.noise = noise
	puddles.color_ramp = ramp
	material.roughness = 1.0
	material.roughness_texture = puddles
	material.metallic_specular = 0.7


## Soft beams falling from the skylight grates: two unshaded cones, no extra lights.
func _build_shafts() -> void:
	var beam := SentinaProps.material("shaft").duplicate() as ShaderMaterial
	beam.set_shader_parameter(&"fade", 0.7)
	for shaft: Array in SHAFTS:
		var cone := CylinderMesh.new()
		cone.top_radius = shaft[1]
		cone.bottom_radius = shaft[2]
		cone.height = shaft[3]
		cone.cap_top = false
		cone.cap_bottom = false
		cone.material = beam
		var view := MeshInstance3D.new()
		view.mesh = cone
		view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		view.position = (shaft[0] as Vector3) - Vector3.UP * (cone.height * 0.5)
		add_child(view)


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
	if point.has("water") or point.has("stops_water"):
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
		"kappa":
			_box(
				Vector3(0.6, 1.0, 0.5),
				Transform3D(Basis.IDENTITY, at + Vector3.UP * 0.5),
				"kappa",
				false
			)


## A painted model of the plan, with its boxes to bump into: [x, y, z, side] is a cube and
## [x, y, z, width, height, depth] a box, both in the space of the model.
func _build_model(placed: Dictionary) -> void:
	var model := SentinaProps.create(placed["model"])
	model.position = _vec(placed["at"])
	model.rotation_degrees.y = placed["turn"]
	add_child(model)
	var boxed: bool = placed["model"] in CAMERA_BOXES
	if boxed or placed["model"] in CAMERA_WALLS:
		var drawn := _camera_walls.box_of(model) if boxed else _camera_walls.body_of(model)
		drawn.transform = model.transform
		add_child(drawn)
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


## The dragon of the lake, on the far side of the Throat: it looks and does not strike.
func _build_watcher() -> void:
	var info: Dictionary = layout.data["watcher"]
	watcher = WATCHER.instantiate()
	watcher.name = "Watcher"
	watcher.position = _vec(info["at"])
	watcher.rotation_degrees.y = info["turn"]
	add_child(watcher)
	var clips := watcher.find_children("*", "AnimationPlayer", true, false)
	if not clips.is_empty():
		var player_of_clips := clips[0] as AnimationPlayer
		player_of_clips.get_animation(&"Idle").loop_mode = Animation.LOOP_LINEAR
		player_of_clips.play(&"Idle")


func _build_floats() -> void:
	for spot: Array in layout.data["floats"]:
		var bucket := AnimatableBody3D.new()
		bucket.collision_layer = WORLD_LAYER
		bucket.collision_mask = 0
		bucket.add_child(SentinaProps.create("float_bucket"))
		var shape := _shape(Vector3(1.5, 0.55, 1.5))
		shape.position.y = 0.275
		bucket.add_child(shape)
		bucket.position = Vector3(spot[0], 0.0, spot[1])
		add_child(bucket)
		floats.append(bucket)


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
	var material := StorybookAtmosphere.make_water_material("lake")
	for key: String in WATER_LOOK:
		material.set_shader_parameter(key, WATER_LOOK[key])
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


## Violet shadows and a violet haze, as on plates 319 and 324; the warmth comes from the lamps.
func _build_light() -> void:
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.06, 0.05, 0.12)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.55, 0.48, 0.92)
	environment.ambient_light_energy = 0.65
	environment.fog_enabled = true
	environment.fog_light_color = Color(0.17, 0.13, 0.33)
	environment.fog_density = 0.008
	var sky := WorldEnvironment.new()
	sky.environment = environment
	add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -30, 0)
	sun.light_color = Color(0.72, 0.7, 1.0)
	sun.light_energy = 0.38
	add_child(sun)


func _build_player() -> void:
	player = PLAYER.instantiate()
	restart_at = _vec(layout.data["spawn"])
	# Set before the Player is ready, which keeps it as her own restart point.
	player.position = restart_at
	add_child(player)
	player.collision_mask |= SWIM_LAYER
	player.global_position = _vec(layout.data["spawn"])
	player.reset_physics_interpolation()
	if player.camera_rig != null:
		player.camera_rig.yaw = deg_to_rad(layout.data["spawn_yaw_deg"])
		player.camera_rig.drawn_walls = true
		player.camera_rig.water = func(_at: Vector3) -> float: return water_level


func _vec(value: Array) -> Vector3:
	return Vector3(value[0], value[1], value[2])
