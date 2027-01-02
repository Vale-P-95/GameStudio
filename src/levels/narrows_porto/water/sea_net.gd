## A fishing net in the water or hung over it: a few knots worked out here, the rest drawn between
## them by the shader. Corks hold up one edge, leads pull down the other; waves, tide and Wren move
## it. Nothing is worked out while it hangs still in the dry or nobody is near.
class_name SeaNet
extends MeshInstance3D

const MESHES := preload("res://assets/art/shaders/harbour_net.gdshader")
const ROPES := preload("res://assets/art/shaders/harbour_net_rope.gdshader")
## Knots along it and down it: the sizes of the shaders' array.
const ALONG := 11
const DOWN := 5
const KNOTS := ALONG * DOWN
## Seconds of a step, and times the lengths are put right in it.
const STEP := 1.0 / 30.0
const TIGHTENS := 3
## Farther from who plays than this (m) it stays as it is, and is no longer drawn.
const NEAR := 32.0
const SEEN := 60.0
## Pull of the water on yarn (1/s) and of the air.
const WET_DRAG := 7.0
const DRY_DRAG := 0.9
## What weight comes to in the water, as acceleration (m/s²): yarn, leads, and corks for each metre
## they are under.
const YARN := -0.6
const LEAD := -6.0
const CORK := 90.0
const CORK_MOST := 12.0
## Hemp on sand keeps this share of its speed each step.
const ON_SAND := 0.4
## Room Wren takes (m from her middle), and her height.
const WREN := 0.34
const TALL := 1.65
## It is still when no knot goes faster than this (m/s) for this long (s).
const STILL := 0.02
const STILL_FOR := 1.5
const ROWS_DRAWN := 20
const COLUMNS_DRAWN := 44
## Between two corks and two leads (m).
const CORKS := 0.42
const LEADS := 0.3

var sea: HarbourSea
var stream: SeaStream
var wren: Node3D
## Length of its ropes and height of its yarn (m).
var long := 6.0
var tall := 1.4
## Whether corks hold up its upper edge; or else it hangs from stakes.
var floats := false
## Knots held fast, by number, and where (m, in the world).
var held: Dictionary[int, Vector3] = {}
var asleep := false
## Steps worked out so far: for the tests and the measures.
var steps := 0

var _now := PackedVector3Array()
var _was := PackedVector3Array()
var _before := PackedVector3Array()
var _bed := PackedFloat32Array()
var _left := 0.0
var _still := 0.0
var _paints: Array[ShaderMaterial] = []


## Lays it from `from` to `to`, its upper edge at their height.
func lay(from: Vector3, to: Vector3) -> void:
	position = from.lerp(to, 0.5)
	_now.resize(KNOTS)
	_bed.resize(ALONG)
	for i in ALONG:
		var top := from.lerp(to, float(i) / (ALONG - 1))
		_bed[i] = _ground(top)
		for j in DOWN:
			# A little aside, or it could not tell which way to fold.
			var aside := Vector3(0.03 * sin(i * 1.7), 0.0, 0.03 * cos(i * 2.3)) * j
			var at := top + Vector3.DOWN * tall * j / (DOWN - 1) + aside
			at.y = maxf(at.y, _bed[i] + 0.02)
			_now[j * ALONG + i] = at
	_was = _now.duplicate()
	_before = _now.duplicate()
	_wake()


func _ready() -> void:
	top_level = true
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	visibility_range_end = SEEN
	var reach := Vector3(long, tall, long) + Vector3.ONE * 2.0
	custom_aabb = AABB(-reach, reach * 2.0)
	mesh = _drawing()
	for surface in 2:
		var paint := ShaderMaterial.new()
		paint.shader = MESHES if surface == 0 else ROPES
		paint.set_shader_parameter(&"size", Vector2(long, tall))
		mesh.surface_set_material(surface, paint)
		_paints.append(paint)
	_show(1.0)


func _process(_delta: float) -> void:
	if asleep or _now.is_empty():
		return
	_show(clampf(_left / STEP, 0.0, 1.0))


func _physics_process(delta: float) -> void:
	if _now.is_empty():
		return
	var far := position.distance_to(_watcher())
	if far > NEAR + long:
		return
	if asleep:
		if not _is_called():
			return
		_wake()
	_left += delta
	if _left < STEP:
		return
	_left = minf(_left - STEP, STEP)
	_before = _now.duplicate()
	_work()
	steps += 1


## Where its knot is now (m, in the world).
func knot(along: int, down: int) -> Vector3:
	return _now[down * ALONG + along]


func _wake() -> void:
	asleep = false
	_still = 0.0


## Water has come to it, or she has, or what holds it has moved.
func _is_called() -> bool:
	for id in held:
		if held[id].distance_squared_to(_now[id]) > 0.0004:
			return true
	if wren != null:
		var at := wren.global_position
		for i in range(KNOTS - ALONG, KNOTS, 2):
			if Vector2(_now[i].x - at.x, _now[i].z - at.z).length() < WREN + 0.5:
				return true
	var middle := _now[KNOTS - 1 - ALONG / 2]
	var spot := Vector2(middle.x, middle.z)
	var here := sea.sea_at(spot)
	return sea.level + here.g * sea.swell > maxf(middle.y, here.a + HarbourSea.FILM)


func _work() -> void:
	var tops := PackedFloat32Array()
	var flows := PackedVector3Array()
	var ups := PackedVector3Array()
	# The water is asked at every other knot of the edge, and is alike between them.
	for i in range(0, ALONG, 2):
		var at := _now[i + ALONG * (DOWN / 2)]
		var spot := Vector2(at.x, at.z)
		var here := sea.sea_at(spot)
		tops.append(sea.level + sea.waves_at(spot, sea.time))
		flows.append(stream.at(spot, here, 1.0))
		ups.append(stream.at(spot, here, 0.0))
	var her := wren.global_position if wren != null else Vector3.INF
	var fastest := 0.0
	var wet_keeps := exp(-WET_DRAG * STEP)
	var dry_keeps := exp(-DRY_DRAG * STEP)
	var fall := 9.81 * STEP * STEP
	for i in ALONG:
		var a := i / 2
		var b := mini(a + 1, tops.size() - 1)
		var part := 0.5 * (i % 2)
		var top := lerpf(tops[a], tops[b], part)
		var flow := flows[a].lerp(flows[b], part) * STEP
		var under := ups[a].lerp(ups[b], part) * STEP
		for j in DOWN:
			var id := j * ALONG + i
			var at := _now[id]
			var goes := at - _was[id]
			fastest = maxf(fastest, goes.length_squared())
			_was[id] = at
			if at.y < top and top > _bed[i] + HarbourSea.FILM:
				var water := flow.lerp(under, clampf((top - at.y) * 0.8, 0.0, 1.0))
				goes = water + (goes - water) * wet_keeps
				var weighs := YARN
				if j == DOWN - 1:
					weighs = LEAD
				elif j == 0 and floats:
					weighs = minf((top - at.y) * CORK, CORK_MOST)
				goes.y += weighs * STEP * STEP
			else:
				goes *= dry_keeps
				goes.y -= fall
			if at.y <= _bed[i] + 0.025:
				goes.x *= ON_SAND
				goes.z *= ON_SAND
			_now[id] = at + goes
	_tighten(her)
	_still = 0.0 if fastest > pow(STILL * STEP, 2.0) else _still + STEP
	if _still > STILL_FOR and not _is_called():
		asleep = true
		_was = _now.duplicate()
		_before = _now.duplicate()
		_show(1.0)


## Puts the lengths of the yarn right, and keeps it off the bed and off her.
func _tighten(her: Vector3) -> void:
	var wide := long / (ALONG - 1)
	var high := tall / (DOWN - 1)
	for turn in TIGHTENS:
		for j in DOWN:
			var row := j * ALONG
			# Only the two ropes do not give: the meshes between them open and close.
			var most := wide if j == 0 or j == DOWN - 1 else wide * 1.08
			for i in range(row, row + ALONG - 1):
				var way := _now[i + 1] - _now[i]
				var far := way.length()
				if far > most:
					way *= 0.5 * (far - most) / far
					_now[i] += way
					_now[i + 1] -= way
		for i in KNOTS - ALONG:
			var way := _now[i + ALONG] - _now[i]
			var far := way.length()
			if far > high:
				way *= 0.5 * (far - high) / far
				_now[i] += way
				_now[i + ALONG] -= way
		for id in held:
			_now[id] = held[id]
	for id in KNOTS:
		var at := _now[id]
		at.y = maxf(at.y, _bed[id % ALONG] + 0.02)
		if at.y > her.y - 0.1 and at.y < her.y + TALL and not held.has(id):
			var off := Vector2(at.x - her.x, at.z - her.z)
			var far := off.length()
			if far < WREN:
				off = off / far * WREN if far > 0.001 else Vector2(WREN, 0.0)
				at = Vector3(her.x + off.x, at.y, her.z + off.y)
		_now[id] = at
	if steps % 15 == 0:
		for i in ALONG:
			_bed[i] = _ground(_now[i + ALONG * (DOWN - 1)])


## The solid ground under a spot (m).
func _ground(at: Vector3) -> float:
	var bed := sea.bed_at(Vector2(at.x, at.z))
	if not is_inside_tree():
		return bed
	var from := Vector3(at.x, at.y + 0.6, at.z)
	var asks := PhysicsRayQueryParameters3D.create(
		from, from + Vector3.DOWN * 12.0, NarrowsPorto.WORLD_LAYER
	)
	var hit := get_world_3d().direct_space_state.intersect_ray(asks)
	return hit["position"].y if not hit.is_empty() else bed


func _watcher() -> Vector3:
	var camera := get_viewport().get_camera_3d()
	return camera.global_position if camera != null else position


func _show(part: float) -> void:
	if _now.is_empty():
		return
	var shown := PackedVector3Array()
	shown.resize(KNOTS)
	for i in KNOTS:
		shown[i] = _before[i].lerp(_now[i], part) - position
	for paint in _paints:
		paint.set_shader_parameter(&"knots", shown)


## The sheet of yarn, and the ropes around it with their corks and leads: flat and straight, with
## the place of each point on the net in UV. The shaders give them their shape.
func _drawing() -> ArrayMesh:
	var out := ArrayMesh.new()
	var sheet := SurfaceTool.new()
	sheet.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in ROWS_DRAWN + 1:
		for i in COLUMNS_DRAWN + 1:
			sheet.set_uv(Vector2(float(i) / COLUMNS_DRAWN, float(j) / ROWS_DRAWN))
			sheet.set_normal(Vector3.BACK)
			sheet.add_vertex(Vector3.ZERO)
	var row := COLUMNS_DRAWN + 1
	for j in ROWS_DRAWN:
		for i in COLUMNS_DRAWN:
			var a := j * row + i
			for corner: int in [a, a + 1, a + row, a + 1, a + row + 1, a + row]:
				sheet.add_index(corner)
	sheet.commit(out)
	var ropes := SurfaceTool.new()
	ropes.begin(Mesh.PRIMITIVE_TRIANGLES)
	for down: float in [0.0, 1.0]:
		var thick := 0.011 if down == 0.0 else 0.009
		for i in COLUMNS_DRAWN:
			_band(
				ropes,
				Vector2(float(i) / COLUMNS_DRAWN, down),
				Vector2(float(i + 1) / COLUMNS_DRAWN, down),
				PackedVector2Array([Vector2(0.0, thick), Vector2(0.0, thick)]),
				Color(0.2, 0.15, 0.09)
			)
	var chance := RandomNumberGenerator.new()
	chance.seed = 23
	var cork := PackedVector2Array(
		[
			Vector2(-0.05, 0.0),
			Vector2(-0.046, 0.034),
			Vector2(0.0, 0.041),
			Vector2(0.046, 0.034),
			Vector2(0.05, 0.0)
		]
	)
	var lead := PackedVector2Array(
		[Vector2(-0.035, 0.0), Vector2(-0.032, 0.016), Vector2(0.032, 0.016), Vector2(0.035, 0.0)]
	)
	if floats:
		_string(ropes, 0.0, CORKS, cork, Color(0.17, 0.095, 0.05), chance)
	_string(ropes, 1.0, LEADS, lead, Color(0.06, 0.06, 0.065), chance)
	ropes.index()
	ropes.commit(out)
	return out


## Beads of one outline along an edge, never quite as far apart.
func _string(
	tool: SurfaceTool,
	down: float,
	gap: float,
	outline: PackedVector2Array,
	tint: Color,
	chance: RandomNumberGenerator
) -> void:
	var count := int(long / gap)
	for i in count:
		var at := Vector2((i + 0.5 + chance.randf_range(-0.12, 0.12)) / count, down)
		_band(tool, at, at, outline, tint * chance.randf_range(0.75, 1.2))


## Turns an outline (along, out, in m) around the net's edge, from one place on it to another.
func _band(
	tool: SurfaceTool, from: Vector2, to: Vector2, outline: PackedVector2Array, tint: Color
) -> void:
	const SIDES := 7
	tool.set_color(tint)
	for i in outline.size() - 1:
		var slope := (outline[i + 1] - outline[i]).orthogonal()
		for k in SIDES:
			for corner: Vector2i in [
				Vector2i(0, 0),
				Vector2i(1, 0),
				Vector2i(0, 1),
				Vector2i(1, 0),
				Vector2i(1, 1),
				Vector2i(0, 1)
			]:
				var ring := outline[i + corner.x]
				var turn := TAU * (k + corner.y) / SIDES
				var out := Vector3(0.0, cos(turn), sin(turn))
				var faces := (
					out
					if slope == Vector2.ZERO
					else (
						(out * absf(slope.y) + Vector3.RIGHT * slope.x * signf(slope.y))
						. normalized()
					)
				)
				tool.set_normal(faces)
				tool.set_uv(from if i + corner.x == 0 else to)
				tool.add_vertex(Vector3(ring.x, 0.0, 0.0) + out * ring.y)
