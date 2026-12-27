## The outside of Wyrmcrest (plates 305, 321, 322, 323): the castle on its crag in the lake, the
## causeway, the water gate with dock and boats, and the misty marsh around them. Environment art
## only. Everything is placed from data/sentina_exterior.json, written by
## tools/blender/sentina_exterior_layout.py.
class_name SentinaExterior
extends Node3D

const PLAYER := preload("res://src/gameplay/player/player.tscn")
const LAYOUT := "res://src/levels/sentina/data/sentina_exterior.json"
## Entries added by zone, on top of the layout.
const EXTRAS := "res://src/levels/sentina/data/exterior/"
const WORLD_LAYER := 1
const SWIM_LAYER := 64
## Half side of the lake (m): beyond it the fog has swallowed everything.
const LAKE_HALF := 450.0
## Colours of the lake: deep water, shallows and the foam on the rocks.
const WATER_DEEP := Color("#263844")
const WATER_SHALLOW := Color("#4A605E")
const WATER_FOAM := Color("#D5DEDF")
## Trees of the far marsh wear a bluish leaf.
const FAR_LEAF := "#AFC0BC"
## Models seen only from far away: they cast no shadow.
const NO_SHADOW: Array[String] = ["out_marsh_willow_far"]
const RAIN_DROPS := 2600
## Falls up to this width (m) are the clear jets of the heron spouts, not sheets of water.
const THIN_JET := 0.5
const JET_RADIUS := 0.028
const JET_THROW := 0.55
const JET_ROWS := 24
const JET_SIDES := 8
## Big or far models drawn without the ink line: its second pass would double their triangles.
const NO_INK: Array[String] = [
	"out_castle", "out_crag", "out_causeway", "out_wheel_arch", "out_marsh_willow_far"
]

## Looks of the dungeon that change in the daylight, and the dark oak of the crane house.
const DAY_LOOKS: Dictionary[String, String] = {
	"ashlar_moss": "ashlar_lichen", "plaster": "plaster_day"
}
const CRANE_LOOKS: Dictionary[String, String] = {
	"wood_salt": "oak_dark", "wood_salt_scuro": "oak_dark"
}

@export var with_player := true
## Light of the plates: "golden", "day", "dawn", "night" or "rain".
## Empty takes the one of the layout.
@export var preset := ""

var data: Dictionary = {}
var player: Player

var _clock := 0.0
var _environment: Environment
var _sky: Sky
var _sun: DirectionalLight3D
var _lamps: Array[OmniLight3D] = []
var _mist: Node3D
var _plain: Dictionary[String, StandardMaterial3D] = {}
var _rain: GPUParticles3D


func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	_merge_extras()
	if preset == "":
		preset = data["preset"]
	_build_sky()
	_build_lake()
	_build_models()
	_build_marsh()
	_build_trees()
	_build_reeds()
	_build_water_and_smoke()
	_build_lamps()
	for box: Array in data["solids"]:
		_build_solid(box)
	apply_preset(preset)
	if with_player:
		_build_player()
	add_child(PaintWarmup.new())


func _process(delta: float) -> void:
	_clock += delta
	RenderingServer.global_shader_parameter_set(&"water_time", _clock)
	if _rain != null and _rain.visible:
		var camera := get_viewport().get_camera_3d()
		if camera != null:
			_rain.global_position = camera.global_position + Vector3(0.0, 9.0, 0.0)


func _physics_process(_delta: float) -> void:
	if player == null:
		return
	var depth := -player.global_position.y
	player.environment_speed_scale = StillmereWater.speed_scale(depth)
	player.sprint_allowed = not StillmereWater.blocks_sprint(depth)
	player.water_surface_y = 0.0 if depth > 0.0 else NAN


## Sets sky, sun, fog, mist, lamps and rain to one of the lights of the layout.
func apply_preset(light: String) -> void:
	var values: Dictionary = data["presets"][light]
	preset = light
	StorybookAtmosphere.apply_sky(_sky, values)
	_sun.light_color = Color(values["light_color"])
	_sun.light_energy = values["energy"]
	_sun.rotation_degrees = Vector3(values["rot"][0], values["rot"][1], 0.0)
	_environment.ambient_light_color = Color(values["ambient_color"])
	_environment.ambient_light_energy = values["ambient_energy"]
	_environment.fog_light_color = Color(values["fog_color"])
	_environment.fog_density = values["fog_density"]
	for lamp in _lamps:
		lamp.light_energy = float(lamp.get_meta(&"base")) * float(values["lamp"])
	if _mist != null:
		_mist.free()
	var points := PackedVector3Array()
	for at: Array in data["mist"]:
		points.append(_vec(at))
	_mist = StorybookAtmosphere.build_mist(
		self, points, Vector2(30.0, 6.5), Color(values["mist_color"]), values["mist"]
	)
	_set_rain(values["rain"])


## Camera of a named view of the layout: [position, target, field of view].
func view(view_name: String) -> Array:
	var entry: Array = data["views"][view_name]
	return [_vec(entry[0]), _vec(entry[1]), float(entry[2])]


func _build_sky() -> void:
	_sky = StorybookAtmosphere.make_sky()
	_environment = Environment.new()
	_environment.background_mode = Environment.BG_SKY
	_environment.sky = _sky
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.fog_enabled = true
	_environment.fog_aerial_perspective = 0.25
	_environment.fog_sky_affect = 0.12
	_environment.glow_enabled = true
	_environment.glow_intensity = 0.5
	_environment.glow_bloom = 0.02
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	_sun = DirectionalLight3D.new()
	_sun.shadow_enabled = true
	_sun.shadow_blur = 1.5
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_sun.directional_shadow_max_distance = 110.0
	add_child(_sun)


## The painted water at y = 0 over a dark bed, and the unseen floor at swimming depth.
func _build_lake() -> void:
	var water := StorybookAtmosphere.make_water_material("lake")
	water.set_shader_parameter("deep_color", WATER_DEEP)
	water.set_shader_parameter("shallow_color", WATER_SHALLOW)
	water.set_shader_parameter("foam_color", WATER_FOAM)
	water.set_shader_parameter("foam_distance", 0.55)
	water.set_shader_parameter("foam_strength", 0.75)
	water.set_shader_parameter("wave_strength", 0.55)
	_plane(0.0, water)
	var bed := StandardMaterial3D.new()
	bed.albedo_color = Color(0.09, 0.12, 0.12)
	bed.roughness = 1.0
	_plane(-3.2, bed)
	var floor_body := _build_solid([0.0, -1.8, 0.0, 240.0, 1.0, 240.0, 0.0, 0.0])
	floor_body.collision_layer = SWIM_LAYER


func _plane(height: float, material: Material) -> void:
	var mesh := PlaneMesh.new()
	mesh.size = Vector2.ONE * LAKE_HALF * 2.0
	var view_of := MeshInstance3D.new()
	view_of.mesh = mesh
	view_of.material_override = material
	view_of.position.y = height
	view_of.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(view_of)


## The models of tools/blender and the props of the dungeon: [name, x, y, z, turn, size].
## Every file of EXTRAS adds its own entries to the lists of the layout, one file per zone.
func _merge_extras() -> void:
	if not DirAccess.dir_exists_absolute(EXTRAS):
		return
	for file in DirAccess.get_files_at(EXTRAS):
		if not file.ends_with(".json"):
			continue
		var zone: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(EXTRAS + file))
		for key: String in zone:
			if data.has(key) and data[key] is Array:
				(data[key] as Array).append_array(zone[key])
			elif data.has(key) and data[key] is Dictionary:
				(data[key] as Dictionary).merge(zone[key], true)


func _build_models() -> void:
	for item: Array in data["models"]:
		var model := SentinaProps.create(item[0])
		model.position = Vector3(item[1], item[2], item[3])
		model.rotation_degrees.y = item[4]
		model.scale = Vector3.ONE * float(item[5])
		add_child(model, true)
		_swap_looks(model, DAY_LOOKS)
		if item[0] == "out_crane_gate":
			_swap_looks(model, CRANE_LOOKS)
		if item[0] in NO_INK:
			_without_ink(model)
		if item[0] in NO_SHADOW:
			for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _swap_looks(model: Node3D, looks: Dictionary[String, String]) -> void:
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var paint := part.get_surface_override_material(i)
			if paint != null and looks.has(paint.resource_name):
				part.set_surface_override_material(
					i, SentinaProps.material(looks[paint.resource_name])
				)


func _without_ink(model: Node3D) -> void:
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var paint := part.get_surface_override_material(i) as StandardMaterial3D
			if paint == null or paint.next_pass == null:
				continue
			var key := paint.resource_name
			if not _plain.has(key):
				var copy := paint.duplicate() as StandardMaterial3D
				copy.next_pass = null
				_plain[key] = copy
			part.set_surface_override_material(i, _plain[key])


## The pieces of the Stillmere kit, with their levels of detail: [piece, x, y, z, turn, size].
func _build_marsh() -> void:
	for item: Array in data["marsh"]:
		var at := Vector3(item[1], item[2], item[3])
		SinkProps.add_piece(self, item[0], item[0], at, item[4], item[5], false)


## The far marsh: alders of the tree library, without shadows.
func _build_trees() -> void:
	var index := 0
	for item: Array in data["trees"]:
		var at := Transform3D(
			Basis(Vector3.UP, deg_to_rad(item[4])), Vector3(item[1], item[2], item[3])
		)
		var spec := {"model": item[0], "atlas": "alder", "leaf_tint": FAR_LEAF, "scale": item[5]}
		var tree := TreeLibrary.build(spec, at, index)
		var shadow := tree.get_node_or_null(^"Shadow")
		if shadow != null:
			shadow.free()
		add_child(tree)
		index += 1


## Cattails, all in one MultiMesh: [x, y, z, turn, size].
func _build_reeds() -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = LandDressing.mesh_from_scene(SentinaProps.MODELS % "out_cattails")
	var spots: Array = data["reeds"]
	many.instance_count = spots.size()
	for i in spots.size():
		var spot: Array = spots[i]
		var basis_of := Basis(Vector3.UP, deg_to_rad(spot[3])).scaled(Vector3.ONE * float(spot[4]))
		many.set_instance_transform(i, Transform3D(basis_of, _vec(spot)))
	var reeds := MultiMeshInstance3D.new()
	reeds.name = "Cattails"
	reeds.multimesh = many
	reeds.material_override = SentinaProps.material("cattail")
	add_child(reeds)


## Water leaving the sluices [x, y, z, turn, width, drop] and smoke of the chimneys.
func _build_water_and_smoke() -> void:
	for item: Array in data["falls"]:
		if item[4] <= THIN_JET:
			_build_jet(item)
			continue
		var fall := Waterfall.new()
		fall.position = _vec(item)
		fall.rotation_degrees.y = item[3]
		add_child(fall, true)
		fall.setup(item[4], item[5])
	for at: Array in data["smoke"]:
		var smoke := ChimneySmoke.new()
		smoke.position = _vec(at)
		smoke.size = 0.9
		add_child(smoke, true)


## A clear jet that leaves a spout in a curve and frays a little on the way down.
func _build_jet(item: Array) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for row in JET_ROWS + 1:
		var share := float(row) / JET_ROWS
		var center := Vector3(0.0, -share * share * float(item[5]), share * JET_THROW)
		var radius := JET_RADIUS * (1.0 + 0.7 * share + 0.22 * sin(share * 31.0))
		for side in JET_SIDES + 1:
			var out := Vector3.RIGHT.rotated(Vector3.UP, TAU * side / JET_SIDES)
			tool.set_normal(out)
			tool.add_vertex(center + out * radius)
	for row in JET_ROWS:
		for side in JET_SIDES:
			var a := row * (JET_SIDES + 1) + side
			for index: int in [
				a, a + 1, a + JET_SIDES + 1, a + 1, a + JET_SIDES + 2, a + JET_SIDES + 1
			]:
				tool.add_index(index)
	var jet := MeshInstance3D.new()
	jet.name = "Jet"
	jet.mesh = tool.commit()
	jet.material_override = SentinaProps.material("water")
	jet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	jet.position = _vec(item)
	jet.rotation_degrees.y = item[3]
	add_child(jet, true)


## Warm lights of lanterns and fires: [x, y, z, energy, reach].
func _build_lamps() -> void:
	for item: Array in data["lamps"]:
		var lamp := OmniLight3D.new()
		lamp.light_color = Color(1.0, 0.66, 0.34)
		lamp.position = _vec(item)
		lamp.omni_range = item[4]
		lamp.set_meta(&"base", item[3])
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = 90.0
		add_child(lamp)
		_lamps.append(lamp)


## An unseen box to walk on or bump into: [x, y, z, width, height, depth, turn, pitch].
func _build_solid(box: Array) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = WORLD_LAYER
	body.collision_mask = 0
	body.position = _vec(box)
	body.rotation_degrees = Vector3(box[7], box[6], 0.0)
	var shape := CollisionShape3D.new()
	var slab := BoxShape3D.new()
	slab.size = Vector3(box[3], box[4], box[5])
	shape.shape = slab
	body.add_child(shape)
	add_child(body)
	return body


## Thin falling streaks around the camera.
func _set_rain(raining: bool) -> void:
	if _rain != null:
		_rain.visible = raining
		return
	if not raining:
		return
	_rain = GPUParticles3D.new()
	_rain.name = "Rain"
	_rain.amount = RAIN_DROPS
	_rain.lifetime = 1.0
	_rain.preprocess = 1.0
	_rain.local_coords = false
	_rain.visibility_aabb = AABB(Vector3(-25.0, -25.0, -25.0), Vector3(50.0, 35.0, 50.0))
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = Vector3(22.0, 2.0, 22.0)
	motion.direction = Vector3(0.12, -1.0, 0.05)
	motion.spread = 2.0
	motion.initial_velocity_min = 16.0
	motion.initial_velocity_max = 20.0
	motion.gravity = Vector3.ZERO
	motion.particle_flag_align_y = true
	_rain.process_material = motion
	var streak := QuadMesh.new()
	streak.size = Vector2(0.006, 0.55)
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.albedo_color = Color(0.78, 0.84, 0.95, 0.26)
	# The drops right in front of the eye would read as white bars.
	paint.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	paint.distance_fade_min_distance = 2.0
	paint.distance_fade_max_distance = 7.0
	streak.material = paint
	_rain.draw_pass_1 = streak
	add_child(_rain)


func _build_player() -> void:
	player = PLAYER.instantiate()
	player.position = _vec(data["spawn"])
	add_child(player)
	player.collision_mask |= SWIM_LAYER
	player.global_position = _vec(data["spawn"])
	player.reset_physics_interpolation()
	if player.camera_rig != null:
		player.camera_rig.yaw = deg_to_rad(data["spawn_yaw_deg"])


func _vec(value: Array) -> Vector3:
	return Vector3(value[0], value[1], value[2])
