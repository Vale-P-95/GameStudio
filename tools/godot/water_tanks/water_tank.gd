## One tank of the water study: grey shapes, the water of a level and one true sky, in a world of
## its own. No light of a tank reaches the others. All tanks have the same shapes and waves.
## The long side runs along x: the swell comes from the west and ends on the ramp.
class_name WaterTank
extends SubViewport

const SEA := preload("res://assets/art/shaders/harbour_sea.gdshader")
const GREY := preload("res://src/levels/narrows_porto/greybox.gdshader")
const SKY := preload("res://tools/godot/water_tanks/tank_sky.gdshader")
const FOLDER := "res://tools/godot/water_tanks/"
## Inside of the tank (m): x, z of the first corner and size. As in prepara.py.
const POOL := Rect2(-24.0, -6.0, 38.0, 12.0)
const MAP_SIDE := 64
## Cells on a side of the map of what stands in the water, over the same square.
const EDGE_CELLS := 512
const MAP_CORNER := Vector2(-32.0, -32.0)
## Still water, floor, foot of the ramp and its top (m).
const LEVEL := 0.0
const FLOOR := -2.4
const RAMP_FOOT := -2.0
const RAMP_TOP := 0.6
## Top of the quay on the north side, of the low wall on the south side and of the west end (m).
const QUAY := 1.2
const LOW_WALL := 0.35
const WALL := 1.0
const PERSON := 1.8
const SWELL := 0.22
## Where the wind blows in all the tanks (x, z).
const WIND := Vector2(0.94, 0.34)
const LAMPS: Array[Vector3] = [Vector3(-14.0, 3.4, -6.4), Vector3(-2.0, 3.4, -6.4)]

static var _ripples_a: ImageTexture
static var _ripples_b: ImageTexture
static var _lace: ImageTexture

var title := ""
var eye: Camera3D
var paint: ShaderMaterial
var map: Image
var environment: Environment
var float_box: Node3D
var next_quay: MeshInstance3D

var _greys: Array[ShaderMaterial] = []
var _chart: ImageTexture
var _edges: ImageTexture


static func create(spec: Dictionary, picture: Vector2i) -> WaterTank:
	var tank := WaterTank.new()
	tank.title = spec["nome"]
	tank.name = tank.title
	tank.size = picture
	tank.own_world_3d = true
	tank.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	tank._load_map()
	tank._light(spec)
	tank._build_shapes()
	tank._fill(spec)
	tank.eye = Camera3D.new()
	tank.eye.far = 400.0
	tank.add_child(tank.eye)
	return tank


## Puts the floating box on the wave of this moment, by the same sums as the water.
func ride(time: float) -> void:
	var at := Vector2(float_box.position.x, float_box.position.z)
	var side := 0.35
	var middle := height_at(at, time)
	var lean := (
		Vector2(
			height_at(at + Vector2(side, 0.0), time) - height_at(at - Vector2(side, 0.0), time),
			height_at(at + Vector2(0.0, side), time) - height_at(at - Vector2(0.0, side), time)
		)
		/ (side * 2.0)
	)
	float_box.position.y = middle + 0.12
	float_box.basis = Basis(Quaternion(Vector3.UP, Vector3(-lean.x, 1.0, -lean.y).normalized()))
	var push := HarbourSwell.push_of((height_at(at, time + 0.1) - middle) / 0.1)
	paint.set_shader_parameter(&"floats", PackedVector4Array([Vector4(at.x, at.y, 0.3, push)]))
	paint.set_shader_parameter(&"float_count", 1)


## Height of the water over a point (m), long swell and short waves.
func height_at(at: Vector2, time: float) -> float:
	var cell := Vector2i((at - MAP_CORNER).floor()).clamp(
		Vector2i.ZERO, Vector2i.ONE * (MAP_SIDE - 1)
	)
	var here := map.get_pixelv(cell)
	return (
		LEVEL
		+ HarbourSwell.height(at, here, time, LEVEL, SWELL)
		+ HarbourSwell.chop(at, here, time, LEVEL, WIND)
	)


func _load_map() -> void:
	var bytes := FileAccess.get_file_as_bytes(FOLDER + "vasca_mare.bin")
	map = Image.create_from_data(MAP_SIDE, MAP_SIDE, false, Image.FORMAT_RGBAH, bytes)
	_chart = ImageTexture.create_from_image(map)
	var edges := FileAccess.get_file_as_bytes(FOLDER + "vasca_sponde.bin")
	_edges = ImageTexture.create_from_image(
		Image.create_from_data(EDGE_CELLS, EDGE_CELLS, false, Image.FORMAT_RH, edges)
	)


func _light(spec: Dictionary) -> void:
	var photo := Image.load_from_file(FOLDER + "cieli/%s.hdr" % spec["cielo"])
	# View A looks to the west: the column asked for has to stand there, three quarters of a turn on.
	var turn := float(spec["guarda"]) - 0.75
	var sky := ShaderMaterial.new()
	sky.shader = SKY
	sky.set_shader_parameter(&"photo", ImageTexture.create_from_image(photo))
	sky.set_shader_parameter(&"turn", turn)
	sky.set_shader_parameter(&"gain", float(spec["guadagno"]))
	sky.set_shader_parameter(&"ceiling", float(spec["tetto"]))
	environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = Sky.new()
	environment.sky.sky_material = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	# The rest as in narrows_porto.tscn.
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environment.ssao_enabled = true
	environment.ssao_radius = 1.2
	environment.ssao_light_affect = 0.35
	environment.glow_enabled = true
	environment.glow_bloom = 0.0
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)
	var toward := sun_direction(spec, turn)
	var power := float(spec["sole_forza"])
	if power > 0.0:
		var sun := DirectionalLight3D.new()
		sun.basis = Basis.looking_at(-toward)
		sun.light_energy = power
		sun.light_color = Color(
			spec["sole_colore"][0], spec["sole_colore"][1], spec["sole_colore"][2]
		)
		sun.light_angular_distance = 0.5
		sun.shadow_enabled = true
		sun.directional_shadow_max_distance = 80.0
		sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
		add_child(sun)


## Toward the sun of a sky turned by `turn`.
static func sun_direction(spec: Dictionary, turn: float) -> Vector3:
	var around := (float(spec["sole_colonna"]) - turn) * TAU
	var up := deg_to_rad(float(spec["sole_gradi"]))
	return Vector3(sin(around) * cos(up), sin(up), -cos(around) * cos(up))


func _build_shapes() -> void:
	var stone := _grey(Color(0.36, 0.36, 0.36))
	var wood := _grey(Color(0.42, 0.32, 0.22))
	var white := _grey(Color(0.85, 0.85, 0.83))
	var west := POOL.position.x
	var east := POOL.end.x
	var north := POOL.position.y
	var south := POOL.end.y
	_box(Vector3(west - WALL, FLOOR - 0.5, north), Vector3(east + 4.0, FLOOR, south), stone)
	_box(Vector3(west - WALL, FLOOR - 0.5, north - 3.0), Vector3(east + 4.0, QUAY, north), stone)
	_box(
		Vector3(west - WALL, FLOOR - 0.5, south), Vector3(east + 4.0, LOW_WALL, south + WALL), stone
	)
	_box(Vector3(west - WALL, FLOOR - 0.5, north), Vector3(west, LOW_WALL, south), stone)
	_box(Vector3(east, FLOOR, north), Vector3(east + 4.0, RAMP_TOP, south), stone)
	# The side of the next quay, seen only in the row: it takes no light away.
	next_quay = _box(
		Vector3(west - WALL, FLOOR, south + WALL - 0.02),
		Vector3(east + 4.0, QUAY, south + WALL),
		stone
	)
	next_quay.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	next_quay.visible = false
	var ramp := PrismMesh.new()
	ramp.left_to_right = 1.0
	ramp.size = Vector3(east - RAMP_FOOT, RAMP_TOP - FLOOR, south - north)
	_place(ramp, Vector3((east + RAMP_FOOT) * 0.5, (RAMP_TOP + FLOOR) * 0.5, 0.0), stone)
	# Steps from the quay down into the water, along its wall.
	for i in 9:
		var top := QUAY - 0.2 * (i + 1)
		_box(
			Vector3(-11.0 + i * 0.35, FLOOR, north),
			Vector3(-10.65 + i * 0.35, top, north + 1.6),
			stone
		)
	# Four posts in the open and one against the quay.
	for at: Vector2 in [
		Vector2(-19.0, 2.6),
		Vector2(-15.5, 2.6),
		Vector2(-12.0, 2.6),
		Vector2(-8.5, 2.6),
		Vector2(-16.5, north + 0.35)
	]:
		var post := CylinderMesh.new()
		post.top_radius = 0.17
		post.bottom_radius = 0.19
		post.height = 1.5 - FLOOR
		_place(post, Vector3(at.x, (1.5 + FLOOR) * 0.5, at.y), wood)
	# A stone block that the swell nearly covers.
	_box(Vector3(-6.2, FLOOR, -1.6), Vector3(-4.6, 0.28, 0.0), stone)
	# White slabs on the ramp at half a metre, one, one and a half and two metres of depth.
	var climb := (RAMP_TOP - FLOOR) / (east - RAMP_FOOT)
	for i in 4:
		var deep := 0.5 * (i + 1)
		var slab := BoxMesh.new()
		slab.size = Vector3(0.8, 0.06, 0.8)
		var spot := _place(
			slab, Vector3(RAMP_FOOT + (LEVEL - deep - FLOOR) / climb, -deep + 0.03, 1.4), white
		)
		spot.rotation.z = atan(climb)
	var skin := _grey(Color(0.5, 0.5, 0.5))
	_person(Vector3(-12.5, QUAY, north - 1.0), skin)
	_person(Vector3(RAMP_FOOT + (LEVEL - 0.45 - FLOOR) / climb, -0.45, 3.4), skin)
	float_box = Node3D.new()
	float_box.position = Vector3(-10.0, 0.0, -0.6)
	add_child(float_box)
	var drum := CylinderMesh.new()
	drum.top_radius = 0.3
	drum.bottom_radius = 0.3
	drum.height = 0.8
	var barrel := _place(drum, Vector3.ZERO, _grey(Color(0.62, 0.3, 0.16)))
	barrel.reparent(float_box, false)
	barrel.rotation = Vector3(PI * 0.5, 0.5, 0.0)


func _fill(spec: Dictionary) -> void:
	paint = ShaderMaterial.new()
	paint.shader = sea_shader()
	if _lace == null:
		_ripples_a = StorybookAtmosphere.noise_texture(512, 7.0, 4, 21, true)
		_ripples_b = StorybookAtmosphere.noise_texture(512, 11.0, 3, 37, true)
		_lace = lace_texture(512)
	paint.set_shader_parameter(&"ripples_a", _ripples_a)
	paint.set_shader_parameter(&"ripples_b", _ripples_b)
	paint.set_shader_parameter(&"lace", _lace)
	var toward := sun_direction(spec, float(spec["guarda"]) - 0.75)
	# As DayNightCycle tells it: never more than 0.99.
	var glint := clampf(float(spec["sole_forza"]), 0.0, 0.99)
	paint.set_shader_parameter(&"sun_glint", Vector4(toward.x, toward.y, toward.z, glint))
	paint.set_shader_parameter(&"edge_map", _edges)
	paint.set_shader_parameter(&"edge_corner", MAP_CORNER)
	paint.set_shader_parameter(&"edge_side", float(MAP_SIDE))
	paint.set_shader_parameter(&"rain", 0.7 if title == "Pioggia" else 0.0)
	for each: ShaderMaterial in _greys + [paint]:
		each.set_shader_parameter(&"sea_map", _chart)
		each.set_shader_parameter(&"map_corner", MAP_CORNER)
		each.set_shader_parameter(&"map_side", float(MAP_SIDE))
		each.set_shader_parameter(&"sea_level", LEVEL)
		each.set_shader_parameter(&"swell", SWELL)
		each.set_shader_parameter(&"shore_lace", _lace)
		each.set_shader_parameter(&"shore_grain", _ripples_a)
	var sheet := PlaneMesh.new()
	sheet.size = POOL.size
	sheet.subdivide_width = 151
	sheet.subdivide_depth = 47
	var water := _place(sheet, Vector3(POOL.get_center().x, LEVEL, POOL.get_center().y), paint)
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water.custom_aabb = AABB(Vector3(-20.0, -2.0, -7.0), Vector3(40.0, 4.0, 14.0))
	for at in LAMPS:
		_lamp(at, spec.get("lanterne", false))


## The shader of the harbour, whole. Only the sun is told to each tank apart: in the game it is one
## for all the waters, and here it would be the sun of the last tank.
static func sea_shader() -> Shader:
	var own := Shader.new()
	own.code = SEA.code.replace("global uniform vec4 sun_glint;", "uniform vec4 sun_glint;")
	assert(own.code != SEA.code, "sun_glint is told in another way: look at harbour_sea.gdshader")
	return own


## HarbourSea.lace_texture, copied: that class brings the whole player with it.
static func lace_texture(side: int) -> ImageTexture:
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_CELLULAR
	noise.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_DIV
	noise.seed = 5
	noise.frequency = 9.0 / side
	noise.fractal_type = FastNoiseLite.FRACTAL_NONE
	noise.domain_warp_enabled = true
	noise.domain_warp_amplitude = 22.0
	noise.domain_warp_frequency = 6.0 / side
	var image := noise.get_seamless_image(side, side, false, false, 0.25, true)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


func _lamp(at: Vector3, lit: bool) -> void:
	var iron := _grey(Color(0.12, 0.12, 0.13))
	_box(
		Vector3(at.x - 0.05, QUAY, at.z - 0.05),
		Vector3(at.x + 0.05, at.y - 0.15, at.z + 0.05),
		iron
	)
	var globe := SphereMesh.new()
	globe.radius = 0.15
	globe.height = 0.3
	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color(0.5, 0.45, 0.4)
	var ball := _place(globe, at, glass)
	if not lit:
		return
	glass.emission_enabled = true
	glass.emission = Color(1.0, 0.62, 0.28)
	glass.emission_energy_multiplier = 9.0
	ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var flame := OmniLight3D.new()
	flame.position = at
	flame.light_color = Color(1.0, 0.62, 0.28)
	flame.light_energy = 3.0
	flame.light_size = 0.15
	flame.omni_range = 16.0
	flame.shadow_enabled = true
	add_child(flame)


func _person(feet: Vector3, skin: Material) -> void:
	var body := CapsuleMesh.new()
	body.radius = 0.2
	body.height = PERSON - 0.26
	_place(body, feet + Vector3.UP * (PERSON - 0.26) * 0.5, skin)
	var head := SphereMesh.new()
	head.radius = 0.12
	head.height = 0.25
	_place(head, feet + Vector3.UP * (PERSON - 0.125), skin)


func _grey(tint: Color) -> ShaderMaterial:
	var surface := ShaderMaterial.new()
	surface.shader = GREY
	surface.set_shader_parameter(&"tint", tint)
	_greys.append(surface)
	return surface


func _box(from: Vector3, to: Vector3, surface: Material) -> MeshInstance3D:
	var box := BoxMesh.new()
	box.size = to - from
	return _place(box, (from + to) * 0.5, surface)


func _place(mesh: Mesh, at: Vector3, surface: Material) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.position = at
	piece.material_override = surface
	add_child(piece)
	return piece
