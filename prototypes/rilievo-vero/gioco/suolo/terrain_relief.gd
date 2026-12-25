## PROTOTYPE - NOT FOR PRODUCTION
## Real relief on a Terrain3D ground: a ring of fine geometry around the hero, drawn with a copy of
## the terrain's own finished shader (same colours, same light) and a vertex() of ours. The smooth
## terrain opens a square hole under it. Call after TerrainQuality.paint_storybook.
##   var relief := preload("terrain_relief.gd").new()
##   relief.apply(terrain, hero, layers)   # hero may be null: then call follow(point)
##   relief.remove()
extends Node3D

const PIECES := "res://prototypes/rilievo-vero/gioco/suolo/relief_ground.gdshaderinc"
const FINEST := 0.015625
const HALF := 64
const GRIDS := 6  # the last one has steps of 0.5 m, so its border falls on the terrain's metres
const TALL := 6.0
const DETAIL := 0.2
const DETAIL_MEAN := 0.543  # twice the linear mean of terrain_hill_detail.png

## Uniforms of the ring, by name without "relief_": {"gain": 1.0, "steps": 6...}.
var settings := {}
var triangles := 0
var _terrain: Terrain3D
var _hero: Node3D
var _sun: DirectionalLight3D
var _plain_code := ""
var _material := ShaderMaterial.new()
var _pieces: Array[Dictionary] = []


## `layers` = {"heights", "or0", "or1": Texture2DArray, "table": Array of Vector4}: one entry for
## every texture of the terrain (see ground_layers.gd).
func apply(terrain: Terrain3D, hero: Node3D, layers: Dictionary) -> bool:
	_terrain = terrain
	_hero = hero
	_plain_code = terrain.material.shader_override.code
	var code := _ring_code(_plain_code)
	if code.is_empty():
		push_warning("TerrainRelief: the terrain shader changed, no relief")
		return false
	var shader := Shader.new()
	shader.code = code
	_material.shader = shader
	sync()
	_material.set_shader_parameter("relief_heights", layers["heights"])
	_material.set_shader_parameter("relief_or0", layers["or0"])
	_material.set_shader_parameter("relief_or1", layers["or1"])
	_material.set_shader_parameter("relief_layer", layers["table"])
	_material.set_shader_parameter("relief_finest", FINEST)
	_material.set_shader_parameter("relief_half", float(HALF))
	# The flat drawing that stood in for relief would only hide the real one.
	# Its mean is under 1: the colour that goes away with it is given back.
	var full: float = terrain.material.get_shader_param("detail_strength")
	_material.set_shader_parameter("detail_strength", DETAIL)
	_material.set_shader_parameter(
		"relief_detail", lerpf(1.0, DETAIL_MEAN, full) / lerpf(1.0, DETAIL_MEAN, DETAIL)
	)
	for key: String in settings:
		_material.set_shader_parameter("relief_" + key, settings[key])
	if _pieces.is_empty():
		for grid in GRIDS:
			for quarter in 4:
				_add_piece(grid, quarter)
	top_level = true
	terrain.get_parent().add_child(self)
	global_transform = Transform3D.IDENTITY
	for light: DirectionalLight3D in terrain.get_parent().find_children("*", "DirectionalLight3D", true, false):
		if _sun == null or light.shadow_enabled and not _sun.shadow_enabled:
			_sun = light
	terrain.material.shader_override.code = _open_code(_plain_code)
	if hero != null:
		follow(hero.global_position)
	return true


## Gives the terrain its shader back and frees the ring.
func remove() -> void:
	if _terrain != null and not _plain_code.is_empty():
		_terrain.material.shader_override.code = _plain_code
	queue_free()


## Copies the uniforms of the terrain, maps included. Again after a change of regions or colours.
func sync() -> void:
	var from := _terrain.material.get_material_rid()
	for spec: Dictionary in RenderingServer.get_shader_parameter_list(_terrain.material.shader_override.get_rid()):
		var value: Variant = RenderingServer.material_get_param(from, spec["name"])
		if value != null:
			RenderingServer.material_set_param(_material.get_rid(), spec["name"], value)


func _process(_delta: float) -> void:
	if _hero != null:
		follow(_hero.global_position)


## Centres the ring on a point of the world.
func follow(at: Vector3) -> void:
	var spot := Vector2(at.x, at.z)
	_material.set_shader_parameter("relief_target", spot)
	if _sun != null:
		_material.set_shader_parameter("relief_sun_dir", _sun.global_basis.z.normalized())
	var jump := FINEST * pow(2.0, GRIDS)
	var centre := (spot / jump).floor() * jump
	var reach := HALF * FINEST * pow(2.0, GRIDS - 1)
	var box := Vector4(centre.x - reach, centre.y - reach, centre.x + reach, centre.y + reach)
	RenderingServer.material_set_param(_terrain.material.get_material_rid(), "relief_box", box)
	# The smooth ground under the point, not the hero's own height: Wren may jump or climb.
	var ground := _terrain.data.get_height(at)
	var middle := Vector3(at.x, ground if is_finite(ground) else at.y, at.z)
	for piece in _pieces:
		var bounds: AABB = piece["box"]
		bounds.position += middle
		(piece["node"] as MeshInstance3D).custom_aabb = bounds


## The shader pieces of relief_ground.gdshaderinc, by name.
static func pieces() -> Dictionary:
	var parts := {}
	var text := FileAccess.get_file_as_string(PIECES)
	for part in text.split("//@").slice(1):
		parts[part.get_slice("\n", 0)] = part.substr(part.find("\n") + 1)
	return parts


static func _ring_code(code: String) -> String:
	var parts := pieces()
	var begin := code.find("void vertex() {")
	var finish := code.find("////////////////////////\n// Fragment")
	if begin < 0 or finish < begin:
		return ""
	code = code.substr(0, begin) + code.substr(finish)
	var swaps := {
		"void fragment() {": parts["HEAD"] + parts["VERTEX"] + "void fragment() {",
		"	// Struct to accumulate all texture data.":
		parts["PIXEL"] + "	// Struct to accumulate all texture data.",
		"void accumulate_material(vec3 base_ddx": "void accumulate_material(const vec3 shift, vec3 base_ddx",
		"accumulate_material(base_ddx": "accumulate_material(shift, base_ddx",
		"vec3 i_vertex = v_vertex;": "vec3 i_vertex = v_vertex + shift;",
		"	ROUGHNESS = roughness;": parts["SHADE"] + "	ROUGHNESS = roughness;",
		"0.28, 0.0, 1.0) * ATTENUATION;":
		"0.28, 0.0, 1.0)\n\t\t\t* (LIGHT_IS_DIRECTIONAL ? min(ATTENUATION, v_sun) : ATTENUATION);",
		"tone * reach * (1.0 / PI);": "tone * reach * (1.0 / PI) / v_cavity * relief_shape(NORMAL, LIGHT);",
		"detail, detail_strength * detail_near);":
		"detail, detail_strength * detail_near) * mix(1.0, relief_detail, detail_near);",
	}
	for old: String in swaps:
		if not code.contains(old):
			return ""
		code = code.replace(old, swaps[old])
	# The terrain says whether this machine takes anisotropic filters on arrays.
	if not _anisotropic(code):
		code = code.replace("_mipmap_anisotropic", "_mipmap")
	return code


static func _anisotropic(code: String) -> bool:
	return not code.contains("#define FILTER_METHOD filter_linear_mipmap\n")


## The terrain without its triangles inside the ring. In the shadow pass it stays, a little lower:
## the ring casts no shadow of its own.
static func _open_code(code: String) -> String:
	var after := "	// Convert model space to view space w/ skip_vertex_transform"
	code = code.replace("void vertex() {", "uniform vec4 relief_box;\n\nvoid vertex() {")
	return code.replace(
		after,
		"""	if (all(greaterThan(v_vertex.xz, relief_box.xy + 0.01))
			&& all(lessThan(v_vertex.xz, relief_box.zw - 0.01))) {
		if (IN_SHADOW_PASS) {
			v_vertex.y -= 0.4;
		} else {
			v_vertex.x = 0.0 / 0.0;
		}
	}
"""
		+ after
	)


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
			var mx := absi(from.x * 2 + i * 2 + 1)
			var my := absi(from.y * 2 + j * 2 + 1)
			if mini(mini(a, b), mini(c, d)) < 0 or maxi(mx, my) < gap * 2:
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
	triangles += index.size() / 3
	var low := Vector3(from.x * step, 0.0, from.y * step) - Vector3(2.0 * step, TALL + HALF * step, 2.0 * step)
	var size := Vector3((HALF + 4.0) * step, 2.0 * (TALL + HALF * step), (HALF + 4.0) * step)
	_pieces.append({"node": node, "box": AABB(low, size)})
