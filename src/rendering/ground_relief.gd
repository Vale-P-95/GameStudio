class_name GroundRelief
extends Node3D
## Real relief on a Terrain3D ground: rings of fine geometry around the hero, drawn with a copy of
## the terrain's own finished shader (same colours, same light) and a vertex() of ours. The smooth
## terrain opens a square hole under them. Use after TerrainQuality.paint_storybook():
##   var relief := GroundRelief.new()
##   relief.apply(terrain, sun, layers)
##   relief.follow(hero.global_position)   # every frame
##   relief.remove()
## Off by default in the game: see docs/TECNICHE.md, "Rilievo vero delle superfici".

const PIECES := preload("res://src/rendering/ground_relief.gdshaderinc")
## Metres between the vertices of the finest grid.
const FINEST := 0.015625
## Cells from the centre of a grid to its border.
const HALF := 48
## The last grid has steps of 0.5 m, so its border falls on the metres of the terrain.
const GRIDS := 6
## Metres the relief and the steps of the land may leave the height under the hero.
const TALL := 6.0
## The painted flecks stand for relief: this much of them stays over the real one.
const DETAIL := 0.2
## Twice the linear mean of terrain_hill_detail.png: the light that goes away with the flecks.
const DETAIL_MEAN := 0.543
## How far the ground lies lower in the shadow pass: the rings cast no shadow of their own.
const SHADOW_DROP := 0.4

## Parameters of the terrain that the shape of the relief depends on.
const READ_BY_PROBE: Array[String] = [
	"relief",
	"blend_sharpness",
	"auto_slope",
	"side_view",
	"auto_height_reduction",
	"auto_base_texture",
	"auto_overlay_texture"
]

## Which tile a corner belongs to: not 0.5, where the card and the CPU may round apart.
const TILE_HALF := 0.501
const PLUGIN_CHANCE := "return fract(sin(dot(xy, vec2(12.9898, 78.233))) * 43758.5453);"
const OUR_CHANCE := """uint n = (uint(int(xy.x)) * 1597334677u) ^ (uint(int(xy.y)) * 3812015801u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 0xFFFFu) / 65536.0;"""

## The viewport that draws the ground, when it is not the one of this node (SplitShading).
var view: Viewport
## Values of the shader by name, without "relief_": {"gain": 1.0, "steps": 6, ...}.
var settings := {}

var _terrain: Terrain3D
var _sun: DirectionalLight3D
var _layers: GroundReliefLayers
var _plain_code := ""
var _material := ShaderMaterial.new()
var _roads: Image
var _probe := GroundReliefProbe.new()
var _pieces: Array[MeshInstance3D] = []
var _kinds: Array[Array] = []
var _boxes: Array[AABB] = []


## Puts the relief on `terrain`. False, and nothing changes, when its shader is not as expected.
func apply(terrain: Terrain3D, sun: DirectionalLight3D, layers: GroundReliefLayers) -> bool:
	if _terrain != null:
		push_warning("GroundRelief: already on a terrain")
		return false
	var painted := terrain.material.shader_override
	var code := ring_code(painted.code) if painted != null else ""
	if code.is_empty() or open_code(painted.code).is_empty():
		push_warning("GroundRelief: the terrain shader changed, no relief")
		return false
	# Without a screen (servers, tests) the renderer gives no values back, and draws nothing.
	var scales: Variant = RenderingServer.material_get_param(
		terrain.material.get_material_rid(), "_texture_uv_scale_array"
	)
	if not scales is PackedFloat32Array:
		push_warning("GroundRelief: no values from the renderer, no relief")
		return false
	_terrain = terrain
	_sun = sun
	_layers = layers
	_plain_code = terrain.material.shader_override.code
	var shader := Shader.new()
	shader.code = code
	_material.shader = shader
	var roads := terrain.material.get_shader_param("road_map") as Texture2D
	_roads = roads.get_image() if roads != null else null
	sync()
	_material.set_shader_parameter("relief_low", layers.low)
	_material.set_shader_parameter("relief_high", layers.high)
	_material.set_shader_parameter("relief_layer", layers.table())
	_material.set_shader_parameter("relief_finest", FINEST)
	_material.set_shader_parameter("relief_half", float(HALF))
	for key: String in settings:
		_material.set_shader_parameter("relief_" + key, settings[key])
	if _pieces.is_empty():
		for grid in GRIDS:
			for quarter in 4:
				_add_piece(grid, quarter)
	top_level = true
	terrain.get_parent().add_child(self)
	global_transform = Transform3D.IDENTITY
	terrain.material.shader_override.code = open_code(_plain_code)
	DrawnGround.show_on(terrain, _probe.rest)
	terrain.data.maps_changed.connect(_sync_soon)
	terrain.assets.textures_changed.connect(_sync_soon)
	return true


## Gives the terrain its shader back and frees the rings.
func remove() -> void:
	if is_instance_valid(_terrain):
		# Somebody else may have written the shader since: the hole closes all the same.
		RenderingServer.material_set_param(
			_terrain.material.get_material_rid(), "relief_box", Vector4.ZERO
		)
		var painted := _terrain.material.shader_override
		if painted != null and painted.code == open_code(_plain_code):
			painted.code = _plain_code
		DrawnGround.hide_from(_terrain)
		if _terrain.data != null and _terrain.data.maps_changed.is_connected(_sync_soon):
			_terrain.data.maps_changed.disconnect(_sync_soon)
		if _terrain.assets != null and _terrain.assets.textures_changed.is_connected(_sync_soon):
			_terrain.assets.textures_changed.disconnect(_sync_soon)
	queue_free()


## Copies the values of the terrain, maps included. Again after a change of regions or colours.
func sync() -> void:
	var from := _terrain.material.get_material_rid()
	var shader := _terrain.material.shader_override.get_rid()
	for spec: Dictionary in RenderingServer.get_shader_parameter_list(shader):
		var value: Variant = RenderingServer.material_get_param(from, spec["name"])
		if value != null:
			RenderingServer.material_set_param(_material.get_rid(), spec["name"], value)
	var full: Variant = _terrain.material.get_shader_param("detail_strength")
	if full != null:
		var light := lerpf(1.0, DETAIL_MEAN, full) / lerpf(1.0, DETAIL_MEAN, DETAIL)
		_material.set_shader_parameter("detail_strength", DETAIL)
		_material.set_shader_parameter("relief_detail", light)
	var values := settings.duplicate()
	for param: String in ["_texture_uv_scale_array", "_texture_detile_array"]:
		values[param] = RenderingServer.material_get_param(from, param)
	for param: String in READ_BY_PROBE:
		var value: Variant = _terrain.material.get_shader_param(param)
		if value != null:
			values[param] = value
	_probe.setup(_terrain.data, _terrain.vertex_spacing, _layers, values, _roads)


## Centres the rings on a point of the world, and takes the sun as it is now.
func follow(at: Vector3) -> void:
	var spot := Vector2(at.x, at.z)
	_material.set_shader_parameter("relief_target", spot)
	_probe.follow(spot)
	if _sun != null:
		_material.set_shader_parameter("relief_sun_dir", _sun.global_basis.z.normalized())
	_material.set_shader_parameter(
		"relief_mip_bias", mip_bias(view if is_instance_valid(view) else get_viewport())
	)
	RenderingServer.material_set_param(
		_terrain.material.get_material_rid(), "relief_box", border(spot)
	)
	# The smooth ground under the point, not the hero's own height: Wren may jump or climb.
	var ground := _terrain.data.get_height(at)
	var middle := Vector3(at.x, ground if is_finite(ground) else at.y, at.z)
	for i in _pieces.size():
		if _kinds[i].size() > 1:
			var step := FINEST * pow(2.0, i / 4)
			var place := Vector2i((spot / step).floor().posmod(2.0))
			_pieces[i].mesh = _kinds[i][place.x + place.y * 2]
		_pieces[i].custom_aabb = AABB(_boxes[i].position + middle, _boxes[i].size)


## Metres that the relief stands over the smooth ground at a point of the world, full strength:
## for objects set down by the CPU, near or far from Wren. Feet ask DrawnGround instead.
func lift_at(at: Vector3) -> float:
	return _probe.lift(Vector2(at.x, at.z))


## The material of the rings, for who keeps writing values into the one of the terrain: they are
## copied only by sync(). A FootprintField has to dress() both.
func material() -> ShaderMaterial:
	return _material


## What the engine adds to every mipmap that a viewport reads, textureLod() included.
static func mip_bias(drawn_by: Viewport) -> float:
	var bias := drawn_by.texture_mipmap_bias
	bias += minf(log(drawn_by.scaling_3d_scale) / log(2.0), 0.0)
	if drawn_by.use_taa or drawn_by.scaling_3d_mode == Viewport.SCALING_3D_MODE_FSR2:
		bias -= 0.5
	elif drawn_by.screen_space_aa != Viewport.SCREEN_SPACE_AA_DISABLED:
		bias -= 0.25
	return bias


## The square of the world (min x, min z, max x, max z) that the rings cover around `spot`.
static func border(spot: Vector2) -> Vector4:
	var jump := FINEST * pow(2.0, GRIDS)
	var centre := (spot / jump).floor() * jump
	var reach := HALF * FINEST * pow(2.0, GRIDS - 1)
	return Vector4(centre.x - reach, centre.y - reach, centre.x + reach, centre.y + reach)


## The shader of the rings, from the finished code of the terrain. Empty if a line is missing.
static func ring_code(code: String) -> String:
	var parts := pieces()
	code = _cut(code, "void vertex() {", "////////////////////////\n// Fragment", "")
	code = _cut(
		code,
		"	// Lookup offsets, ID and blend weight",
		"	// normalize accumulated values back to 0.0 - 1.0 range.",
		parts["PIXEL"]
	)
	var swaps := {
		"void fragment() {": parts["HEAD"] + parts["VERTEX"] + "void fragment() {",
		"	ROUGHNESS = roughness;": parts["SHADE"] + "	ROUGHNESS = roughness;",
		"0.28, 0.0, 1.0) * ATTENUATION;":
		"0.28, 0.0, 1.0)\n\t\t\t* (LIGHT_IS_DIRECTIONAL ? min(ATTENUATION, v_sun) : ATTENUATION);",
		"tone * reach * (1.0 / PI);":
		"tone * reach * (1.0 / PI) / v_cavity * relief_shape(NORMAL, LIGHT);",
		"detail, detail_strength * detail_near);":
		"detail, detail_strength * detail_near) * mix(1.0, relief_detail, detail_near);",
	}
	for old: String in swaps:
		if not code.contains(old):
			return ""
		code = code.replace(old, swaps[old])
	return whole_chance(code)


## The chance that turns the tiles, on whole numbers: the sine of the plugin gives another value on
## every card, and the CPU has to find the same stones under the feet.
static func whole_chance(code: String) -> String:
	code = code.replace(PLUGIN_CHANCE, OUR_CHANCE)
	code = code.replace("vec2(id_scale), vec2(0.5)", "vec2(id_scale), vec2(%.3f)" % TILE_HALF)
	return code.replace("spot * far_scale) + 0.5)", "spot * far_scale) + %.3f)" % TILE_HALF)


## The value that OUR_CHANCE gives for a cell.
static func chance(cell: Vector2) -> float:
	var n := (int(cell.x) * 1597334677 ^ int(cell.y) * 3812015801) & 0xFFFFFFFF
	n = ((n ^ n >> 15) * 2246822519) & 0xFFFFFFFF
	n ^= n >> 13
	return float(n & 0xFFFF) / 65536.0


## The terrain without its triangles inside the rings. In the shadow pass it stays, a little lower.
static func open_code(code: String) -> String:
	var after := "	// Convert model space to view space w/ skip_vertex_transform"
	var hole := (
		"""	if (all(greaterThan(v_vertex.xz, relief_box.xy + 0.01))
			&& all(lessThan(v_vertex.xz, relief_box.zw - 0.01))) {
		if (IN_SHADOW_PASS) {
			v_vertex.y -= %.2f;
		} else {
			v_vertex.x = 0.0 / 0.0;
		}
	}
"""
		% SHADOW_DROP
	)
	if not code.contains(after):
		return ""
	code = code.replace("void vertex() {", "uniform vec4 relief_box;\n\nvoid vertex() {")
	return whole_chance(code.replace(after, hole + after))


## The parts of ground_relief.gdshaderinc, by name.
static func pieces() -> Dictionary:
	var parts := {}
	for part in PIECES.code.split("//@").slice(1):
		parts[part.get_slice("\n", 0)] = part.substr(part.find("\n") + 1)
	return parts


## Triangles of all the rings.
func triangles() -> int:
	var sum := 0
	for piece in _pieces:
		sum += piece.mesh.surface_get_array_index_len(0) / 3
	return sum


func _sync_soon() -> void:
	if is_instance_valid(_terrain):
		sync.call_deferred()


static func _cut(code: String, from: String, to: String, between: String) -> String:
	var begin := code.find(from)
	var finish := code.find(to)
	if begin < 0 or finish < begin:
		return ""
	return code.substr(0, begin) + between + code.substr(finish)


## One quarter of a grid, once for every place of its hole: the grid moves by two of its cells, the
## finer one inside it by one.
func _add_piece(grid: int, quarter: int) -> void:
	var step := FINEST * pow(2.0, grid)
	var from := Vector2i(-HALF if quarter & 1 else 0, -HALF if quarter & 2 else 0)
	var kinds: Array[ArrayMesh] = []
	for place in 4 if grid > 0 else 1:
		kinds.append(_piece_mesh(grid, from, Vector2i(place & 1, place >> 1)))
	var node := MeshInstance3D.new()
	node.mesh = kinds[0]
	node.material_override = _material
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	# Up and down as far as a slope of 45 degrees reaches at the edge of the piece.
	var tall := TALL + HALF * step
	var margin := 3.0 * step
	var low := Vector3(from.x * step - margin, -tall, from.y * step - margin)
	var wide := HALF * step + 2.0 * margin
	_pieces.append(node)
	_kinds.append(kinds)
	_boxes.append(AABB(low, Vector3(wide, 2.0 * tall, wide)))


static func _piece_mesh(grid: int, from: Vector2i, hole: Vector2i) -> ArrayMesh:
	var gap := HALF / 2 if grid > 0 else 0
	var inside := Rect2i(hole - Vector2i(gap, gap), Vector2i(gap, gap) * 2)
	var points := PackedVector3Array()
	var index := PackedInt32Array()
	var side := HALF + 1
	var number := PackedInt32Array()
	number.resize(side * side)
	number.fill(-1)
	for j in HALF:
		for i in HALF:
			if inside.has_point(from + Vector2i(i, j)):
				continue
			var corners := PackedInt32Array()
			for at: Vector2i in [
				Vector2i(i, j), Vector2i(i + 1, j), Vector2i(i, j + 1), Vector2i(i + 1, j + 1)
			]:
				var slot := at.y * side + at.x
				if number[slot] < 0:
					number[slot] = points.size()
					points.append(Vector3(from.x + at.x, grid, from.y + at.y))
				corners.append(number[slot])
			index.append_array(
				[corners[0], corners[1], corners[3], corners[0], corners[3], corners[2]]
			)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh
