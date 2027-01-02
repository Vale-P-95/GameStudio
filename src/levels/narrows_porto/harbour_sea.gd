## The sea of the new harbour and the bed under it. Both come from data/porto_mare.bin, written by
## tools/blender/narrows_porto/mare.py: how the swell travels round the rocks and up to the beach,
## and how deep the bed lies. It keeps the water clock (`water_time`) that all the waters read.
class_name HarbourSea
extends Node3D

## The still sea stands now at `height` (m).
signal level_changed(height: float)

const SEA := preload("res://assets/art/shaders/harbour_sea.gdshader")
const WET_COAT := preload("res://assets/art/shaders/harbour_wet_coat.gdshader")
## Cells on a side of the map, one metre each, and its first corner (x, z).
const SIDE := 256
const CORNER := Vector2(-150.0, -150.0)
## The map of how far the nearest wall, rock or post is: cells on a side, first corner (x, z), side
## (m). As in mare.py.
const EDGE_CELLS := 512
const EDGE_CORNER := Vector2(-60.0, -70.0)
const EDGE_SIDE := 128.0
## Channel of the map that holds the height of the bed.
const BED := 3
## Shallower than this (m) the sand is only wet.
const FILM := 0.02
## Depths where the water begins to hold her back and where it does so the most (m), and what is
## left of her speed there.
const HOLDS_BACK := Vector2(0.1, 1.0)
const SLOWEST := 0.55
## Deeper than this nobody runs (m).
const TOO_DEEP_TO_RUN := 0.55
## Higher than this over the still sea no wave wets a wall (m): NEVER_WET in the shore shader.
const NEVER_WET := 1.4
## Things afloat the shader has room for: the size of its array.
const MAX_FLOATS := 4
## Half her body across the water (m), turned as she is, and how much of its depth her legs push
## aside.
const BODY := Vector2(0.22, 0.15)
const DISPLACES := 0.4
## The square of worked out waves goes this far before her (m).
const AHEAD := 4.0
## Room her legs take in the water (m from the middle).
const LEGS := 0.16

@export_file("*.bin") var map_path := "res://src/levels/narrows_porto/data/porto_mare.bin"
@export_file("*.bin") var edges_path := "res://src/levels/narrows_porto/data/porto_sponde.bin"
## Height of the still sea (m). Everything reads it from here, and the shaders from the global
## `sea_level`, that only this writes. Only the tide changes it (TideKeeper).
@export var level := -0.3:
	set(value):
		if value == level:
			return
		level = value
		if water != null:
			_tell_level()
			level_changed.emit(level)
## Half the height of the swell out at sea (m): 0.22 on a fair day.
@export var swell := 0.22
## Half side of the sheet of water that follows the camera (m), and its cells on a side.
@export var half_size := 900.0
@export var cells := 224
## Part of the bed that is already there, as sand of the harbour (x, z, width, depth).
@export var dry_sand := Rect2(-2.0, 0.0, 62.0, 40.0)
## Where a finished corner has its own ground right up to the wall, lower than this bed in places:
## without a hole the bed would show through its pools as dry sand (x, z, width, depth).
@export var own_ground: Array[Rect2] = [Rect2(11.5, -1.0, 13.0, 9.0)]

## Goes on with the steps of the physics, that move what floats.
var time := 0.0
var map: Image
var chart: ImageTexture
var lace: ImageTexture
var bumps: Texture2D
var water: MeshInstance3D
var rings: WaterRippleField
var splash: WaterSplash
var feet: WadingFeet
## Who the water holds back.
var wader: Player
## The water that moves everything in it: what it does to her, and what it carries. Off until
## Valerio approves it, the water only slows her down (design/levels/narrows/mare-vivo.md).
var alive := false:
	set(value):
		alive = value
		_stir()
		if not alive and wader != null:
			wader.water.clear()
var stream := SeaStream.new(self)
var forces := WaderForces.new()
## The waves of what moves in the water, or null where there is no graphics card.
var stirred: StirredWater
## What floats by itself and pushes the water: (x, z, radius, how hard), written by who moves it.
var pushers: Array[Vector4] = []

## The level it was built at: the one of the maps of waves and edges, and of the wet coat.
var _built_at := -0.3
var _paint: ShaderMaterial
var _tick := 0.0
var _afloat: Array[Node3D] = []
var _afloat_size: PackedVector2Array = []


func _process(_delta: float) -> void:
	# Drawn as late as the bodies are, that go smoothly from one step to the next: or what floats
	# would hang over a falling wave.
	var late := (1.0 - Engine.get_physics_interpolation_fraction()) * _tick
	RenderingServer.global_shader_parameter_set(&"water_time", time - late)
	if water == null:
		return
	_rock()
	var weather := get_node_or_null("../RainWeather") as RainWeather
	_paint.set_shader_parameter(&"rain", weather.amount if weather != null else 0.0)
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	# By whole steps, or the corners of the sheet would slide along the waves.
	var step := half_size / cells * 2.0
	water.position.x = snappedf(camera.global_position.x, step)
	water.position.z = snappedf(camera.global_position.z, step)


func _physics_process(delta: float) -> void:
	time += delta
	_tick = delta
	if alive:
		stream.watch(delta)
		if stirred != null:
			stirred.centre = _watched()
	if wader == null:
		return
	var at := wader.global_position
	wader.water_surface_y = surface_at(at)
	if alive:
		_press_wader(at, delta)
		return
	# By the still level: the swell must not hold her and let her go at every crest.
	var depth := level - at.y if not is_nan(wader.water_surface_y) else 0.0
	wader.environment_speed_scale = lerpf(
		1.0, SLOWEST, smoothstep(HOLDS_BACK.x, HOLDS_BACK.y, depth)
	)
	wader.sprint_allowed = depth < TOO_DEEP_TO_RUN


## The waves and the currents on her, where she is.
func _press_wader(at: Vector3, delta: float) -> void:
	var top := wader.water_surface_y
	var depth := maxf(top - at.y, 0.0) if not is_nan(top) else 0.0
	var spot := Vector2(at.x, at.z)
	var flow := stream.at(spot, sea_at(spot), 0.5) if depth > 0.0 else Vector3.ZERO
	var grounded := wader.is_on_floor()
	forces.step(depth, flow, wader.velocity, grounded, delta)
	wader.water.carried = forces.carried
	wader.water.buoyed = forces.buoyed
	if depth > 0.0 and not grounded:
		wader.velocity.y = forces.bob(wader.velocity.y, depth, flow.y, delta)
	wader.environment_speed_scale = minf(forces.fastest / wader.stats.walk_speed, 1.0)
	wader.sprint_allowed = depth < TOO_DEEP_TO_RUN and forces.fastest > wader.stats.walk_speed
	if stirred == null:
		return
	if depth > FILM:
		var half := Vector2(LEGS, LEGS) if depth < WaderForces.HIPS else BODY
		stirred.press(0, at, wader.visual.rotation.y, half, minf(depth, 0.9) * DISPLACES, flow)
	else:
		stirred.leave(0)


## Where the waves of things are worth working out: around her, more before the eye than behind.
func _watched() -> Vector3:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return wader.global_position if wader != null else Vector3.ZERO
	var looks := -camera.global_basis.z * Vector3(1.0, 0.0, 1.0)
	var from := wader.global_position if wader != null else camera.global_position
	return from + looks.normalized() * AHEAD


## Waves of their own for what moves in the water, in place of the painted rings.
func _stir() -> void:
	if _paint == null:
		return
	if alive and stirred == null:
		stirred = StirredWater.make(self, _paint)
		if stirred == null:
			return
		add_child(stirred)
		rings.material = null
		rings.added.connect(stirred.poke)
		_paint.set_shader_parameter(&"ripple_count", 0)
	elif not alive and stirred != null:
		stirred.queue_free()
		stirred = null
		rings.material = _paint


## Rings, splashes and slower steps for `who` when she walks in.
func welcome(who: Player) -> void:
	wader = who
	# The rings come from her feet here, not every so many steps.
	for wake: WaterWake in who.find_children("*", "WaterWake", true, false):
		wake.process_mode = Node.PROCESS_MODE_DISABLED
	feet = WadingFeet.new()
	feet.name = "WadingFeet"
	feet.surface = surface_at
	feet.splash = splash
	feet.rings = rings
	add_child(feet)
	feet.watch(who)


## Lets the water carry `thing`: it rides the waves with its middle `out` over them (m), and pushes
## them away from `radius` (m) around it.
func carry(thing: Node3D, radius: float, out := 0.1) -> void:
	if _afloat.size() >= MAX_FLOATS:
		push_error("The sea carries no more than %d things" % MAX_FLOATS)
		return
	_afloat.append(thing)
	_afloat_size.append(Vector2(radius, out))


func _rock() -> void:
	if stirred != null:
		_paint.set_shader_parameter(&"float_count", 0)
		return
	var said := PackedVector4Array()
	for i in _afloat.size():
		var thing := _afloat[i]
		var at := Vector2(thing.global_position.x, thing.global_position.z)
		var side := maxf(_afloat_size[i].x, 0.1)
		var middle := waves_at(at, time)
		var lean := Vector2(
			waves_at(at + Vector2(side, 0.0), time) - waves_at(at - Vector2(side, 0.0), time),
			waves_at(at + Vector2(0.0, side), time) - waves_at(at - Vector2(0.0, side), time)
		)
		var up := Vector3(-lean.x, side * 2.0, -lean.y).normalized()
		thing.global_position.y = level + middle + _afloat_size[i].y
		thing.basis = Basis(Quaternion(Vector3.UP, up))
		var push := HarbourSwell.push_of((waves_at(at, time + 0.1) - middle) / 0.1)
		said.append(Vector4(at.x, at.y, _afloat_size[i].x, push))
	for pusher in pushers:
		if said.size() < MAX_FLOATS - 1:
			said.append(pusher)
	# Her legs push the water before them for as long as she goes, between one ring and the next.
	if wader != null and said.size() < MAX_FLOATS and not is_nan(wader.water_surface_y):
		var going := Vector2(wader.velocity.x, wader.velocity.z).length()
		var push := legs_push(wader.water_surface_y - wader.global_position.y, going)
		if push > 0.0:
			var at := wader.global_position
			said.append(Vector4(at.x, at.z, LEGS, push))
	var count := said.size()
	_paint.set_shader_parameter(&"float_count", count)
	if count == 0:
		return
	said.resize(MAX_FLOATS)
	_paint.set_shader_parameter(&"floats", said)


## How hard legs `depth` (m) in the water push it at `speed` (m/s): not at all by the ankles.
static func legs_push(depth: float, speed: float) -> float:
	return clampf(speed * 0.06, 0.0, 0.2) * smoothstep(0.08, 0.35, depth)


## Height of the waves over the still sea at a moment (m), long and short.
func waves_at(at: Vector2, moment: float) -> float:
	return waves_over(at, sea_at(at), moment, blows())


## Which way the wind drives the short waves.
func blows() -> Vector2:
	var wind := get_node_or_null("../WindField") as WindField
	return wind.direction() if wind != null else HarbourSwell.WAY


## The same as waves_at for who already has the map `here` and the `wind`: it costs a third.
func waves_over(at: Vector2, here: Color, moment: float, wind: Vector2) -> float:
	return (
		HarbourSwell.height(at, here, moment, level, swell)
		+ HarbourSwell.chop(at, here, moment, level, wind)
	)


## Height of the water over a spot, swell and all, or NAN where the sand is dry or she is above it.
func surface_at(at: Vector3) -> float:
	var flat := Vector2(at.x, at.z)
	var here := sea_at(flat)
	var top := level + HarbourSwell.height(flat, here, time, level, swell)
	# Under a quay the bed of the map is the quay itself: no water there.
	return top if top - here.a > FILM and at.y - top < 2.0 else NAN


## The map between its cells, as the shader reads it.
func sea_at(at: Vector2) -> Color:
	var spot := (at - CORNER - Vector2.ONE * 0.5).clamp(
		Vector2.ONE * 0.5, Vector2.ONE * (SIDE - 1.5)
	)
	var cell := Vector2i(spot.floor())
	var part := spot - Vector2(cell)
	var near := map.get_pixelv(cell).lerp(map.get_pixelv(cell + Vector2i.RIGHT), part.x)
	var far := map.get_pixelv(cell + Vector2i.DOWN).lerp(
		map.get_pixelv(cell + Vector2i.ONE), part.x
	)
	return near.lerp(far, part.y)


## Lays the bed, painted with `sand`, and the water over it.
func build(sand: ShaderMaterial, layer: int) -> void:
	_built_at = level
	map = read_map(map_path)
	chart = ImageTexture.create_from_image(map)
	lace = lace_texture(512)
	bumps = StorybookAtmosphere.noise_texture(512, 7.0, 4, 21, true)
	_lay_bed(sand, layer)
	water = MeshInstance3D.new()
	water.name = "Water"
	water.mesh = WaterMotion.graded_grid(half_size, cells)
	water.custom_aabb = AABB(
		Vector3(-half_size, -3.0, -half_size), Vector3(half_size * 2.0, 6.0, half_size * 2.0)
	)
	_tell_level()
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var paint := ShaderMaterial.new()
	paint.shader = SEA
	paint.set_shader_parameter(&"ripples_a", bumps)
	paint.set_shader_parameter(
		&"ripples_b", StorybookAtmosphere.noise_texture(512, 11.0, 3, 37, true)
	)
	paint.set_shader_parameter(&"lace", lace)
	paint.set_shader_parameter(&"edge_map", ImageTexture.create_from_image(read_edges(edges_path)))
	paint.set_shader_parameter(&"edge_corner", EDGE_CORNER)
	paint.set_shader_parameter(&"edge_side", EDGE_SIDE)
	tell(paint)
	_paint = paint
	water.material_override = paint
	add_child(water)
	rings = WaterRippleField.new()
	rings.name = "Rings"
	rings.material = paint
	rings.surface = surface_at
	add_child(rings)
	splash = WaterSplash.new()
	splash.name = "Splash"
	add_child(splash)
	splash.build(lace)
	# Once the finished corners have put their pieces in place.
	wet.call_deferred(get_parent())


func _tell_level() -> void:
	water.position.y = level
	RenderingServer.global_shader_parameter_set(&"sea_level", level)


## Whether the tide has moved the sea from where it was built.
func has_moved() -> bool:
	return not is_equal_approx(level, _built_at)


## The spot nearest to `near`, within `reach` (m), with still water between `depths` (m) deep: where
## the shore is now. Vector2.INF when there is none.
func shore_near(near: Vector2, reach: float, depths: Vector2) -> Vector2:
	var best := Vector2.INF
	var steps := ceili(reach)
	for i in range(-steps, steps + 1):
		for j in range(-steps, steps + 1):
			var at := near + Vector2(i, j)
			var far := at.distance_to(near)
			if far > reach or (best.is_finite() and far >= best.distance_to(near)):
				continue
			var depth := level - sea_at(at).a
			if depth >= depths.x and depth <= depths.y:
				best = at
	return best


## Gives a material that includes harbour_waves.gdshaderinc what it has to know of this sea.
func tell(paint: ShaderMaterial) -> void:
	paint.set_shader_parameter(&"sea_map", chart)
	paint.set_shader_parameter(&"map_corner", CORNER)
	paint.set_shader_parameter(&"map_side", float(SIDE))
	paint.set_shader_parameter(&"swell", swell)


## Lays a coat of water, wet by the waves and drying after them, over the finished stone and wood
## under `root` that they reach. Returns how many pieces have it.
func wet(root: Node) -> int:
	var coat := ShaderMaterial.new()
	coat.shader = WET_COAT
	coat.render_priority = -1
	tell(coat)
	var count := 0
	for piece: GeometryInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var drawn := piece as MeshInstance3D
		# What is painted by a shader knows the sea by itself, and who walks dries another way.
		if is_ancestor_of(drawn) or drawn.mesh == null or drawn.skin != null:
			continue
		if drawn.material_overlay != null or drawn.material_override is ShaderMaterial:
			continue
		var room := drawn.global_transform * drawn.get_aabb()
		if room.position.y > _built_at + NEVER_WET or room.end.y < _built_at - 0.3:
			continue
		if not _by_the_water(room):
			continue
		drawn.material_overlay = coat
		count += 1
	return count


## Whether the sea comes up to a box: some bed under the still water within a metre of it.
func _by_the_water(room: AABB) -> bool:
	var from := Vector2i((Vector2(room.position.x, room.position.z) - CORNER).floor())
	var to := Vector2i((Vector2(room.end.x, room.end.z) - CORNER).floor())
	from = (from - Vector2i.ONE).clamp(Vector2i.ZERO, Vector2i.ONE * (SIDE - 1))
	to = (to + Vector2i.ONE).clamp(Vector2i.ZERO, Vector2i.ONE * (SIDE - 1))
	for j in range(from.y, to.y + 1):
		for i in range(from.x, to.x + 1):
			if map.get_pixel(i, j)[BED] < _built_at:
				return true
	return false


## Whether a cell of the bed lies all in a place that has its own ground.
func is_own_ground(cell: Rect2) -> bool:
	return own_ground.any(func(place: Rect2) -> bool: return place.encloses(cell))


## Height of the bed at a point (m): the nearest cell of the map.
func bed_at(at: Vector2) -> float:
	var cell := Vector2i((at - CORNER).floor()).clamp(Vector2i.ZERO, Vector2i.ONE * (SIDE - 1))
	return map.get_pixelv(cell)[BED]


## The map as a picture of half floats, or null when the file is not the one expected.
static func read_map(path: String) -> Image:
	var bytes := FileAccess.get_file_as_bytes(path)
	if bytes.size() != SIDE * SIDE * 8:
		push_error("Sea map of the wrong size: %s" % path)
		return null
	return Image.create_from_data(SIDE, SIDE, false, Image.FORMAT_RGBAH, bytes)


## The distances from what stands in the water, or null when the file is not the one expected.
static func read_edges(path: String) -> Image:
	var bytes := FileAccess.get_file_as_bytes(path)
	if bytes.size() != EDGE_CELLS * EDGE_CELLS * 2:
		push_error("Map of the edges of the wrong size: %s" % path)
		return null
	return Image.create_from_data(EDGE_CELLS, EDGE_CELLS, false, Image.FORMAT_RH, bytes)


## Cells with bright walls, seamless: the lace of the foam and the light on the bed.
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


func _lay_bed(sand: ShaderMaterial, layer: int) -> void:
	var heights := PackedFloat32Array()
	var points := PackedVector3Array()
	for j in SIDE:
		for i in SIDE:
			var high: float = map.get_pixel(i, j)[BED]
			heights.append(high)
			points.append(Vector3(CORNER.x + i + 0.5, high, CORNER.y + j + 0.5))
	var corners := PackedInt32Array()
	var inside := dry_sand.grow(-1.0)
	for i in points.size():
		# The harbour has its own ground there, with pools deeper than this bed: a hole for them.
		if inside.grow(-1.0).has_point(Vector2(points[i].x, points[i].z)):
			heights[i] = NAN
	for j in SIDE - 1:
		for i in SIDE - 1:
			var a := j * SIDE + i
			var corner := Vector2(points[a].x, points[a].z)
			if inside.has_point(corner) or is_own_ground(Rect2(corner, Vector2.ONE)):
				continue
			corners.append_array([a, a + 1, a + SIDE, a + 1, a + SIDE + 1, a + SIDE])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = corners
	var tool := SurfaceTool.new()
	tool.create_from_arrays(arrays)
	tool.generate_normals()
	var bed := MeshInstance3D.new()
	bed.name = "Bed"
	bed.mesh = tool.commit()
	bed.material_override = sand
	# The very same height as the sand of the harbour where the two meet.
	bed.position.y = -0.004
	# Nothing lies below it: its shadow is never seen, and every lamp would draw all of it.
	bed.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(bed)
	var shape := HeightMapShape3D.new()
	shape.map_width = SIDE
	shape.map_depth = SIDE
	shape.map_data = heights
	var body := StaticBody3D.new()
	body.name = "BedBody"
	body.collision_layer = layer
	body.collision_mask = 0
	var hold := CollisionShape3D.new()
	hold.shape = shape
	hold.position = Vector3(CORNER.x + SIDE * 0.5, -0.004, CORNER.y + SIDE * 0.5)
	body.add_child(hold)
	add_child(body)
