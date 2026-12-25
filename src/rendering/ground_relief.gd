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

const PLUGIN_CHANCE := "return fract(sin(dot(xy, vec2(12.9898, 78.233))) * 43758.5453);"
const OUR_CHANCE := """uint n = (uint(int(xy.x)) * 1597334677u) ^ (uint(int(xy.y)) * 3812015801u);
	n = (n ^ (n >> 15u)) * 2246822519u;
	n ^= n >> 13u;
	return float(n & 0xFFFFu) / 65536.0;"""

## Values of the shader by name, without "relief_": {"gain": 1.0, "steps": 6, ...}.
var settings := {}

var _terrain: Terrain3D
var _sun: DirectionalLight3D
var _layers: GroundReliefLayers
var _plain_code := ""
var _material := ShaderMaterial.new()
var _roads: Image
var _scales := PackedFloat32Array()
var _turns := PackedVector2Array()
var _pieces: Array[MeshInstance3D] = []
var _boxes: Array[AABB] = []


## Puts the relief on `terrain`. False, and nothing changes, when its shader is not as expected.
func apply(terrain: Terrain3D, sun: DirectionalLight3D, layers: GroundReliefLayers) -> bool:
	var code := ring_code(terrain.material.shader_override.code)
	if code.is_empty():
		push_warning("GroundRelief: the terrain shader changed, no relief")
		return false
	_terrain = terrain
	_sun = sun
	_layers = layers
	_plain_code = terrain.material.shader_override.code
	var shader := Shader.new()
	shader.code = code
	_material.shader = shader
	sync()
	_material.set_shader_parameter("relief_low", layers.low)
	_material.set_shader_parameter("relief_high", layers.high)
	_material.set_shader_parameter("relief_layer", layers.table())
	_material.set_shader_parameter("relief_finest", FINEST)
	_material.set_shader_parameter("relief_half", float(HALF))
	var roads := terrain.material.get_shader_param("road_map") as Texture2D
	_roads = roads.get_image() if roads != null else null
	var full: Variant = terrain.material.get_shader_param("detail_strength")
	if full != null:
		var light := lerpf(1.0, DETAIL_MEAN, full) / lerpf(1.0, DETAIL_MEAN, DETAIL)
		_material.set_shader_parameter("detail_strength", DETAIL)
		_material.set_shader_parameter("relief_detail", light)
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
	return true


## Gives the terrain its shader back and frees the rings.
func remove() -> void:
	if _terrain != null:
		_terrain.material.shader_override.code = _plain_code
	queue_free()


## Copies the values of the terrain, maps included. Again after a change of regions or colours.
func sync() -> void:
	var from := _terrain.material.get_material_rid()
	var shader := _terrain.material.shader_override.get_rid()
	for spec: Dictionary in RenderingServer.get_shader_parameter_list(shader):
		var value: Variant = RenderingServer.material_get_param(from, spec["name"])
		if value != null:
			RenderingServer.material_set_param(_material.get_rid(), spec["name"], value)
	_scales = RenderingServer.material_get_param(from, "_texture_uv_scale_array")
	_turns = RenderingServer.material_get_param(from, "_texture_detile_array")


## Centres the rings on a point of the world, and takes the sun as it is now.
func follow(at: Vector3) -> void:
	var spot := Vector2(at.x, at.z)
	_material.set_shader_parameter("relief_target", spot)
	if _sun != null:
		_material.set_shader_parameter("relief_sun_dir", _sun.global_basis.z.normalized())
	var view := get_viewport()
	var bias := view.texture_mipmap_bias + minf(log(view.scaling_3d_scale) / log(2.0), 0.0)
	_material.set_shader_parameter("relief_mip_bias", bias)
	RenderingServer.material_set_param(
		_terrain.material.get_material_rid(), "relief_box", border(spot)
	)
	# The smooth ground under the point, not the hero's own height: Wren may jump or climb.
	var ground := _terrain.data.get_height(at)
	var middle := Vector3(at.x, ground if is_finite(ground) else at.y, at.z)
	for i in _pieces.size():
		_pieces[i].custom_aabb = AABB(_boxes[i].position + middle, _boxes[i].size)


## Metres that the relief stands over the smooth ground at a point of the world, full strength:
## for feet and for objects set down by the CPU. Same rules as relief_soil() in the shader.
func lift_at(at: Vector3) -> float:
	var corner := (Vector2(at.x, at.z) / _terrain.vertex_spacing).floor()
	var part := Vector2(at.x, at.z) / _terrain.vertex_spacing - corner
	var normal := _terrain.data.get_normal(at)
	var strength := smoothstep(0.85, 0.93, normal.y) * float(settings.get("gain", 1.0))
	if not is_finite(strength) or strength <= 0.0:
		return 0.0
	var shares := {}
	var corners: Array[Dictionary] = []
	for i in 4:
		var step := Vector2(i & 1, i >> 1)
		var weight := (part.x if i & 1 else 1.0 - part.x) * (part.y if i >> 1 else 1.0 - part.y)
		var spot := (corner + step) * _terrain.vertex_spacing
		var control := _control(Vector3(spot.x, 0.0, spot.y), normal.y, at.y)
		var over := float(control >> 14 & 0xFF) / 255.0
		var ids: Array[int] = [control >> 27 & 0x1F, control >> 22 & 0x1F]
		shares[ids[0]] = shares.get(ids[0], 0.0) + weight * (1.0 - over)
		shares[ids[1]] = shares.get(ids[1], 0.0) + weight * over
		corners.append(
			{"spot": spot, "weight": weight, "control": control, "ids": ids, "over": over}
		)
	var sharpness := 60.0 * float(_terrain.material.get_shader_param("blend_sharpness")) + 4.0
	var total := 0.0
	var lift := 0.0
	var swell := 0.0
	for place in corners:
		for k in 2:
			var id: int = place["ids"][k]
			var over: float = place["over"]
			var hidden: bool = over >= 1.0 if k == 0 else (over <= 0.0 or id == place["ids"][0])
			if hidden or place["weight"] < 0.002 or shares[id] < 0.06 or id >= _layers.depth.size():
				continue
			var height: float = _layers.height(id, _uv(Vector2(at.x, at.z), place, id))
			var score: float = (
				place["weight"] * pow(place["weight"] + shares[id] + height, sharpness)
			)
			total += score
			lift += score * (height - _layers.level[id]) * _layers.depth[id]
			swell += score * _layers.swell[id]
	if total <= 0.0:
		return 0.0
	return (lift / total + _painted(Vector2(at.x, at.z), swell / total)) * strength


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
	return code.replace(PLUGIN_CHANCE, OUR_CHANCE)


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


## Control bits of a vertex of the land, with the slope blend where nobody painted.
func _control(at: Vector3, up: float, height: float) -> int:
	var control := _terrain.data.get_control(at)
	if control & 1:
		var material := _terrain.material
		var slope: float = material.get_shader_param("auto_slope")
		var fall: float = material.get_shader_param("auto_height_reduction")
		var blend := clampf(slope * 2.0 * (up - 1.0) + 1.0 - fall * 0.01 * height, 0.0, 1.0)
		control = (
			(int(material.get_shader_param("auto_base_texture")) & 0x1F) << 27
			| (int(material.get_shader_param("auto_overlay_texture")) & 0x1F) << 22
			| int(blend * 255.0 + 0.5) << 14
		)
	return control


## Where a point falls on texture `id`, as the corner `place` turns it.
func _uv(at: Vector2, place: Dictionary, id: int) -> Vector2:
	var control: int = place["control"]
	var size := 0.9 - float(((control >> 7 & 7) + 3) % 8 + 1) * 0.1
	var angle := float(control >> 10 & 0xF) * TAU / 16.0
	# The shader turns by -angle with (cos, sin) and the sign of its rotate_vec2: the same as this.
	var scale_now := size * _scales[id]
	var here := at.rotated(angle) * scale_now
	var corner := (place["spot"] as Vector2).rotated(angle) * scale_now
	var centre := (corner + Vector2(0.5, 0.5)).floor()
	var luck := chance(centre) * 2.0 - 1.0
	var turn := luck * _turns[id].x * TAU
	var shift := luck * _turns[id].y * TAU
	return (here - centre).rotated(-turn) + centre + Vector2(shift - 0.5, shift - 0.5)


## painted_relief() of the shader: cart ruts, hollows and clods.
func _painted(at: Vector2, swell: float) -> float:
	var rut := 0.0
	if _roads != null:
		var road := _road(at) * 8.0
		if road.g > 1.5:
			var unsteady := _noise(at * 0.21) * 0.7 - 0.5 + _noise(at * 0.9) * 0.3
			var aside := (road.r - 0.80 + unsteady * 0.62) / 0.22
			rut = exp(-aside * aside) * smoothstep(1.5, 2.0, road.g)
			rut *= 0.45 + 0.9 * _noise(at * 0.8 + Vector2(3.0, 3.0))
	var hollows := _noise(at * 0.55) * 0.14 + _noise(at * 2.3) * 0.045 - 0.0925
	var drawn: Variant = _terrain.material.get_shader_param("relief")
	var real := float(settings.get("swell", 0.35)) * (float(drawn) if drawn != null else 0.0)
	return hollows * real * swell - rut * float(settings.get("rut", 0.10))


## The road map between its texels, as the filter of the card reads it.
func _road(at: Vector2) -> Color:
	var last := Vector2i(_roads.get_width() - 1, _roads.get_height() - 1)
	var spot := at + Vector2(_roads.get_width(), _roads.get_height()) * 0.5 - Vector2(0.5, 0.5)
	var from := Vector2i(spot.floor())
	var part := spot - spot.floor()
	var near := _roads.get_pixelv(from.clamp(Vector2i.ZERO, last)).lerp(
		_roads.get_pixelv((from + Vector2i.RIGHT).clamp(Vector2i.ZERO, last)), part.x
	)
	var far := _roads.get_pixelv((from + Vector2i.DOWN).clamp(Vector2i.ZERO, last)).lerp(
		_roads.get_pixelv((from + Vector2i.ONE).clamp(Vector2i.ZERO, last)), part.x
	)
	return near.lerp(far, part.y)


## patch_noise() of ground_patches.gdshaderinc.
static func _noise(at: Vector2) -> float:
	var i := at.floor()
	var f := at - i
	f = f * f * (Vector2(3.0, 3.0) - 2.0 * f)
	return lerpf(
		lerpf(_hash(i), _hash(i + Vector2.RIGHT), f.x),
		lerpf(_hash(i + Vector2.DOWN), _hash(i + Vector2.ONE), f.x),
		f.y
	)


static func _hash(at: Vector2) -> float:
	var p := Vector3(at.x, at.y, at.x) * 0.1031
	p -= p.floor()
	var mixed := p.dot(Vector3(p.y, p.z, p.x) + Vector3.ONE * 33.33)
	p += Vector3.ONE * mixed
	return fposmod((p.x + p.y) * p.z, 1.0)


static func _cut(code: String, from: String, to: String, between: String) -> String:
	var begin := code.find(from)
	var finish := code.find(to)
	if begin < 0 or finish < begin:
		return ""
	return code.substr(0, begin) + between + code.substr(finish)


func _add_piece(grid: int, quarter: int) -> void:
	var from := Vector2i(-HALF if quarter & 1 else 0, -HALF if quarter & 2 else 0)
	var gap := HALF / 2 if grid > 0 else 0
	var points := PackedVector3Array()
	var cells := PackedVector2Array()
	var marks := PackedVector2Array()
	var index := PackedInt32Array()
	var side := HALF + 1
	var number := PackedInt32Array()
	number.resize(side * side)
	number.fill(-1)
	var step := FINEST * pow(2.0, grid)
	for j in side:
		for i in side:
			var x := from.x + i
			var y := from.y + j
			var ring := maxi(absi(x), absi(y))
			if ring < gap:
				continue
			number[j * side + i] = points.size()
			points.append(Vector3(x * step, 0.0, y * step))
			cells.append(Vector2(x, y))
			marks.append(Vector2(grid, 1.0 if grid > 0 and ring == gap else 0.0))
	for j in HALF:
		for i in HALF:
			var a := number[j * side + i]
			var b := number[j * side + i + 1]
			var c := number[(j + 1) * side + i]
			var d := number[(j + 1) * side + i + 1]
			var out_x := absi(from.x * 2 + i * 2 + 1)
			var out_y := absi(from.y * 2 + j * 2 + 1)
			if mini(mini(a, b), mini(c, d)) < 0 or maxi(out_x, out_y) < gap * 2:
				continue
			index.append_array([a, b, d, a, d, c])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = cells
	arrays[Mesh.ARRAY_TEX_UV2] = marks
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = _material
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	# Up and down as far as a slope of 45 degrees reaches at the edge of the piece.
	var tall := TALL + HALF * step
	var margin := 2.0 * step
	var low := Vector3(from.x * step - margin, -tall, from.y * step - margin)
	var wide := (HALF + 4.0) * step
	_pieces.append(node)
	_boxes.append(AABB(low, Vector3(wide, 2.0 * tall, wide)))
