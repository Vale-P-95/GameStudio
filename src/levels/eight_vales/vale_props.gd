## Everyday things of the village and the rice terraces of the Eight Vales (boards 35 and 37):
## drying racks, baskets, sheaves, firewood, lantern posts, flower boxes, folded cloth and drying
## trays. Every piece is built here with its own shape, colours and wear, from the places listed
## in `eight_vales_props.json`. The pieces of a cluster share one mesh, and each zone casts its
## shadows from one lighter mesh. Only the look: nothing here collides.
class_name ValeProps
extends Node3D

const DATA_PATH := "res://src/levels/eight_vales/data/eight_vales_props.json"

const WOOD: Array[Color] = [
	Color("#6E4A30"), Color("#80573A"), Color("#5A3D2C"), Color("#8C6A48"), Color("#6A5844")
]
const WOOD_END: Array[Color] = [Color("#C89A62"), Color("#B98850"), Color("#D6AD74")]
const WICKER: Array[Color] = [
	Color("#A9783E"), Color("#8E6234"), Color("#BC9050"), Color("#7C5A38"), Color("#9C8258")
]
const STRAW: Array[Color] = [Color("#D8B25A"), Color("#C99E48"), Color("#E2C478"), Color("#B8954E")]
const BLUES: Array[Color] = [
	Color("#3D5C86"), Color("#2F476E"), Color("#5A7CA0"), Color("#46527C"), Color("#6C89A6")
]
const WARM_CLOTH: Array[Color] = [Color("#B5533C"), Color("#C9A45C"), Color("#DCCFB0")]
const CHILLI: Array[Color] = [
	Color("#C32B1E"), Color("#A51F1A"), Color("#DD4A24"), Color("#8E2018")
]
const GARLIC: Array[Color] = [Color("#E8DEC4"), Color("#D9CCAE"), Color("#CDB9B4")]
const GREENS: Array[Color] = [
	Color("#6F8F3A"), Color("#52753A"), Color("#8FA848"), Color("#9DAA5A")
]
const ROOTS: Array[Color] = [Color("#C98A45"), Color("#A8703C"), Color("#8E5A6A"), Color("#D0A860")]
const BLOOMS: Array[Color] = [
	Color("#D8483A"), Color("#F0E6D2"), Color("#E6A23C"), Color("#8C74B8"), Color("#D9708C")
]
const PAPER: Array[Color] = [Color("#FF9A48"), Color("#FF6A3C"), Color("#FFC478")]
const ROPE := Color("#8A7450")
const IRON := Color("#3A3C46")
const SLATE := Color("#46557A")

## Height under which a piece is darkened towards its foot (m), and by how much.
const SHADE_HEIGHT := 0.55
const SHADE_FOOT := 0.70
## Random lightness of a single face, either way.
const FACE_JITTER := 0.07
## Soft: brighter, the bloom turns a far lantern into a white dot floating before the peaks.
const GLOW_ENERGY := 0.95
## Pieces too big to walk through, with the box that stops the hero (m).
const SOLID: Dictionary[String, Vector3] = {
	"rack": Vector3(1.7, 1.6, 0.6), "wood": Vector3(1.3, 0.9, 0.7)
}

## Triangles drawn by the visible meshes and by the shadow meshes, filled by `setup`.
var triangle_count := 0
var shadow_triangle_count := 0

var _rng := RandomNumberGenerator.new()
var _place := Transform3D.IDENTITY
var _foot := 0.0
## Origin of the cluster being built: its vertices are relative to it, those of shadows are not.
var _origin := Vector3.ZERO
var _casting := true
var _matte: SurfaceTool
var _glow: SurfaceTool
var _shade: SurfaceTool
var _glow_used := 0
## How many pieces of each type were built: variants are dealt in turn, so twins stay apart.
var _dealt: Dictionary[String, int] = {}


## Builds every cluster. `rules` is the content of the props file (read from `DATA_PATH` when
## empty), `height_at` a Callable(x, z) -> float.
func setup(rules: Dictionary, height_at: Callable) -> void:
	if rules.is_empty():
		rules = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
	_dealt.clear()
	triangle_count = 0
	shadow_triangle_count = 0
	var matte := _material(false)
	var glow := _material(true)
	var shades: Dictionary[String, SurfaceTool] = {}
	for cluster: Dictionary in rules["clusters"]:
		var zone := String(cluster["zone"])
		if not shades.has(zone):
			shades[zone] = _new_tool()
		_shade = shades[zone]
		_add_cluster(cluster, int(rules["seed"]), height_at, [matte, glow], rules)
	for zone: String in shades:
		var caster := _instance("Shadow_%s" % zone, shades[zone].commit(), Vector3.ZERO, rules)
		caster.mesh.surface_set_material(0, matte)
		caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		shadow_triangle_count += _triangles(caster.mesh)


func _add_cluster(
	cluster: Dictionary,
	base_seed: int,
	height_at: Callable,
	materials: Array[StandardMaterial3D],
	rules: Dictionary
) -> void:
	var items: Array = cluster["items"]
	var middle := Vector2.ZERO
	for item: Array in items:
		middle += Vector2(item[0], item[1]) / items.size()
	var origin := Vector3(middle.x, float(height_at.call(middle.x, middle.y)), middle.y)
	_origin = origin
	_matte = _new_tool()
	_glow = _new_tool()
	_glow_used = 0
	for i in items.size():
		var item: Array = items[i]
		var x := float(item[0])
		var z := float(item[1])
		_rng.seed = hash("%d/%s/%d" % [base_seed, cluster["id"], i])
		var at := Vector3(x, float(height_at.call(x, z)), z)
		var turn := Basis(Vector3.UP, deg_to_rad(float(item[2])))
		_place = Transform3D(turn, at)
		_foot = at.y
		_casting = true
		_build(String(item[3]))
		if SOLID.has(item[3]):
			_block(_place, SOLID[item[3]])
	var mesh := _matte.commit()
	mesh.surface_set_material(0, materials[0])
	if _glow_used > 0:
		_glow.commit(mesh)
		mesh.surface_set_material(1, materials[1])
	triangle_count += _triangles(mesh)
	var instance := _instance(String(cluster["id"]), mesh, origin, rules)
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## An invisible box standing on the ground at `place`.
func _block(place: Transform3D, size: Vector3) -> void:
	var body := StaticBody3D.new()
	body.transform = place.translated(Vector3.UP * size.y * 0.5)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	add_child(body)


func _instance(title: String, mesh: ArrayMesh, at: Vector3, rules: Dictionary) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = title
	instance.mesh = mesh
	instance.position = at
	instance.visibility_range_end = float(rules.get("visible_to", 120.0))
	add_child(instance)
	return instance


func _build(type: String) -> void:
	var turn := int(_dealt.get(type, 0))
	_dealt[type] = turn + 1
	match type:
		"rack":
			_rack(turn)
		"basket":
			_basket_group(turn)
		"sheaf":
			_sheaves(turn)
		"wood":
			_firewood(turn)
		"lantern":
			_lantern_post(turn)
		"flowers":
			_flower_box(turn)
		"cloth":
			_folded_cloth(turn)
		"tray":
			_drying_tray(turn)
		_:
			push_warning("ValeProps: unknown type %s" % type)


# --- the pieces -----------------------------------------------------------------------------


## A rail on two trestles or two posts, hung with whatever this house is drying.
func _rack(turn: int) -> void:
	var half := _rng.randf_range(0.65, 0.95)
	var tall := _rng.randf_range(1.35, 1.75)
	var wood := _pick(WOOD)
	var sag := _rng.randf_range(-0.05, 0.05)
	for side: int in [-1, 1]:
		var top := Vector3(side * half, tall + side * sag, 0.0)
		if turn % 3 == 2:
			_beam(Vector3(top.x * 1.04, -0.1, 0.0), top + Vector3.UP * 0.1, 0.055, 0.04, 5, wood)
			_beam(
				Vector3(top.x, 0.45, 0.0),
				Vector3(top.x - side * 0.28, -0.05, 0.0),
				0.03,
				0.03,
				4,
				wood
			)
		else:
			for leg: int in [-1, 1]:
				var foot := Vector3(side * (half + 0.04), -0.05, leg * 0.3)
				_beam(foot, top + Vector3(0.0, 0.16, -leg * 0.07), 0.04, 0.032, 5, wood)
	var left := Vector3(-half - 0.14, tall - sag, 0.0)
	var right := Vector3(half + 0.14, tall + sag, 0.0)
	_beam(left, right, 0.032, 0.028, 5, wood.lightened(0.08))
	var loads: Array = (
		[
			["chilli", "chilli", "garlic", "cloth"],
			["cloth", "cloth", "chilli"],
			["garlic", "herbs", "garlic", "chilli", "herbs"],
			["chilli", "herbs", "cloth", "garlic"],
			["chilli", "chilli", "chilli", "garlic", "chilli"],
		][turn % 5]
		. duplicate()
	)
	if _rng.randf() < 0.5:
		loads.reverse()
	var span := half * 2.0 - 0.1
	for i in loads.size():
		var x := -half + 0.05 + span * (i + 0.5) / loads.size() + _rng.randf_range(-0.04, 0.04)
		var y := tall + sag * x / half - 0.02
		var room := span / loads.size()
		match loads[i]:
			"chilli":
				_chilli_string(Vector3(x, y, 0.0), _rng.randf_range(0.45, 0.85))
			"garlic":
				_garlic_string(Vector3(x, y, 0.0), _rng.randf_range(0.4, 0.75))
			"herbs":
				_herb_bunch(Vector3(x, y, 0.0))
			"cloth":
				var dye := _pick(BLUES) if _rng.randf() < 0.82 else _pick(WARM_CLOTH)
				_hung_cloth(Vector3(x, y + 0.04, 0.0), minf(room * 1.2, 0.55), tall * 0.62, dye)


func _chilli_string(top: Vector3, length: float) -> void:
	_beam(top, top + Vector3.DOWN * length, 0.007, 0.007, 3, ROPE)
	_casting = false
	var colour := _pick(CHILLI)
	var count := int(length * 26.0)
	for i in count:
		var down := 0.07 + (length - 0.07) * i / count
		var angle := i * 2.4 + _rng.randf()
		var out := Vector3(cos(angle), 0.0, sin(angle))
		var head := top + Vector3.DOWN * down + out * 0.012
		var tip := (
			head + out * _rng.randf_range(0.03, 0.08) + Vector3.DOWN * _rng.randf_range(0.09, 0.15)
		)
		_spindle(head, tip, 0.022, _vary(colour, 0.12))
	_casting = true


func _garlic_string(top: Vector3, length: float) -> void:
	_beam(top, top + Vector3.DOWN * length, 0.014, 0.01, 4, STRAW[3])
	var colour := _pick(GARLIC)
	var count := int(length * 13.0)
	for i in count:
		var side := -1.0 if i % 2 == 0 else 1.0
		var at := (
			top
			+ Vector3(
				side * 0.035, -0.08 - (length - 0.1) * i / count, _rng.randf_range(-0.03, 0.03)
			)
		)
		var size := _rng.randf_range(0.038, 0.052)
		_blob(at, Vector3(size, size * 0.9, size), _vary(colour, 0.08), 5)
		_casting = false
		_spindle(
			at + Vector3.UP * size * 0.7,
			at + Vector3(side * 0.01, size * 1.9, 0.0),
			0.012,
			STRAW[2]
		)
		_casting = true


func _herb_bunch(top: Vector3) -> void:
	var colour := _pick(GREENS).lerp(STRAW[1], _rng.randf_range(0.1, 0.5))
	var neck := top + Vector3.DOWN * 0.12
	_beam(top, neck, 0.008, 0.008, 3, ROPE)
	for i in 11:
		var out := Vector3(
			_rng.randf_range(-0.11, 0.11),
			-_rng.randf_range(0.2, 0.42),
			_rng.randf_range(-0.09, 0.09)
		)
		_leaf(neck, neck + out, 0.05, _vary(colour, 0.14))


## A sheet over the rail, longer on one side, in soft vertical folds.
func _hung_cloth(top: Vector3, width: float, drop: float, dye: Color) -> void:
	var cols := 12
	var phase := _rng.randf() * TAU
	var frays := _rng.randf_range(0.01, 0.07)
	for face: int in [-1, 1]:
		var long := drop * _rng.randf_range(0.55, 1.0)
		var rows: Array[PackedVector3Array] = []
		for r in 7:
			var part := r / 6.0
			var row := PackedVector3Array()
			for c in cols + 1:
				var x := top.x + (float(c) / cols - 0.5) * width * (1.0 - 0.12 * sin(part * PI))
				var fold := sin(c * 1.55 + phase) * 0.095 * sqrt(part)
				fold += sin(part * 9.0 + c * 0.7 + phase) * 0.018
				var hem := _rng.randf_range(-frays, frays) if r == 6 else 0.0
				row.append(
					Vector3(
						x, top.y - long * part + hem, top.z + face * (0.04 + part * 0.03) + fold
					)
				)
			rows.append(row)
		for r in 6:
			for c in cols:
				# Troughs of the folds take the shadow, crests the light.
				var depth := face * sin((c + 0.5) * 1.55 + phase)
				var tone := dye.darkened(clampf(0.16 - 0.22 * depth, 0.0, 0.34))
				if r == 4 and c % 5 < 2:
					tone = tone.lightened(0.10)
				_quad(
					rows[r][c],
					rows[r][c + 1],
					rows[r + 1][c + 1],
					rows[r + 1][c],
					top + Vector3(0, -long * 0.5, 0),
					tone
				)


func _basket_group(turn: int) -> void:
	var count := 1 + (turn * 2 + 1) % 3
	var spots: Array[Vector3] = [
		Vector3(-0.22, 0.0, 0.0), Vector3(0.34, 0.0, 0.08), Vector3(0.05, 0.0, 0.4)
	]
	for i in count:
		var radius := _rng.randf_range(0.24, 0.32) if i == 0 else _rng.randf_range(0.15, 0.23)
		var at := spots[i] if count > 1 else Vector3.ZERO
		_basket(at, radius, (turn * 3 + i) % 4, (turn + i * 2) % 6)
	if turn % 4 == 1:
		_loose_stalks(Vector3(0.1, 0.02, 0.45), 14)


## `form`: round belly, flared, tall or shallow. `filling`: greens, grain, chillies, roots,
## cloth or nothing.
func _basket(at: Vector3, radius: float, form: int, filling: int) -> void:
	var shapes: Array = [
		[Vector2(0.72, 0.0), Vector2(1.04, 0.55), Vector2(1.08, 1.0), Vector2(0.94, 1.5)],
		[Vector2(0.62, 0.0), Vector2(0.80, 0.45), Vector2(1.00, 0.9), Vector2(1.18, 1.35)],
		[Vector2(0.60, 0.0), Vector2(0.86, 0.8), Vector2(0.84, 1.5), Vector2(0.68, 2.0)],
		[Vector2(0.78, 0.0), Vector2(0.98, 0.22), Vector2(1.10, 0.44), Vector2(1.18, 0.62)],
	]
	var profile: Array = shapes[form]
	var colour := _pick(WICKER)
	var sides := 11
	var spin := _rng.randf() * TAU
	for band in profile.size() - 1:
		for half: int in 2:
			var from: Vector2 = profile[band].lerp(profile[band + 1], half * 0.5)
			var to: Vector2 = profile[band].lerp(profile[band + 1], half * 0.5 + 0.5)
			var lower := _ring(at, from * radius, sides, spin)
			var upper := _ring(at, to * radius, sides, spin)
			for i in sides:
				var j := (i + 1) % sides
				var weave := (
					colour.darkened(0.18)
					if (i + band * 2 + half) % 2 == 0
					else colour.lightened(0.06)
				)
				var inside := at + Vector3(0.0, (from.y + to.y) * 0.5 * radius, 0.0)
				_quad(lower[i], lower[j], upper[j], upper[i], inside, weave)
	var lip: Vector2 = profile[profile.size() - 1] * radius
	var rim := _ring(at, lip, sides, spin)
	for i in sides:
		_beam(
			rim[i], rim[(i + 1) % sides], radius * 0.085, radius * 0.085, 4, colour.lightened(0.14)
		)
	if _rng.randf() < 0.55 and form != 3:
		for side: int in [-1, 1]:
			var base := at + Vector3(side * lip.x, lip.y, 0.0)
			var crown := base + Vector3(side * radius * 0.28, radius * 0.3, 0.0)
			_beam(base + Vector3(0, 0, -radius * 0.3), crown, 0.015, 0.015, 4, colour)
			_beam(crown, base + Vector3(0, 0, radius * 0.3), 0.015, 0.015, 4, colour)
	_fill(at + Vector3.UP * lip.y * 0.88, lip.x * 0.92, filling)


func _fill(centre: Vector3, radius: float, filling: int) -> void:
	_casting = false
	var bed: Color = [GREENS[1], STRAW[0], CHILLI[1], ROOTS[1], BLUES[1], WOOD[2]][filling]
	if filling == 5:
		_disc(centre + Vector3.DOWN * radius * 0.55, radius * 0.85, 11, bed.darkened(0.35))
		_casting = true
		return
	_mound(centre, radius, radius * (0.45 if filling == 1 else 0.2), 11, bed)
	match filling:
		0:
			for i in 26:
				var from := centre + _scatter(radius * 0.6) + Vector3.UP * radius * 0.15
				var to := from + _scatter(radius * 0.55) + Vector3.UP * _rng.randf_range(0.02, 0.12)
				_leaf(from, to, radius * 0.34, _vary(_pick(GREENS), 0.1))
		2:
			for i in 24:
				var from := centre + _scatter(radius * 0.75) + Vector3.UP * radius * 0.2
				_spindle(
					from, from + _scatter(0.1) + Vector3.UP * 0.02, 0.024, _vary(_pick(CHILLI), 0.1)
				)
		3:
			var colour := _pick(ROOTS)
			for i in 11:
				var from := centre + _scatter(radius * 0.7) + Vector3.UP * radius * 0.2
				var size := radius * _rng.randf_range(0.2, 0.3)
				_blob(from, Vector3(size, size * 0.8, size * 1.15), _vary(colour, 0.14), 5)
		4:
			for i in 3:
				var tone := _pick(BLUES)
				_box(
					centre + _scatter(radius * 0.3) + Vector3.UP * (0.05 + i * 0.045),
					Vector3(radius * 1.1, 0.045, radius * 0.6),
					_rng.randf() * PI,
					tone
				)
	_casting = true


## Wheat tied at the waist: one, a stook of three or four, or some laid down.
func _sheaves(turn: int) -> void:
	var kind := turn % 3
	if kind == 0:
		var count := _rng.randi_range(3, 4)
		var first := _rng.randf() * TAU
		for i in count:
			var angle := first + i * TAU / count
			var out := Vector3(cos(angle), 0.0, sin(angle))
			_sheaf(
				out * 0.28, Vector3(-out.x * 0.3, 1.0, -out.z * 0.3), _rng.randf_range(0.85, 1.1)
			)
	elif kind == 1:
		_sheaf(
			Vector3.ZERO,
			Vector3(_rng.randf_range(-0.1, 0.1), 1.0, -0.12),
			_rng.randf_range(0.9, 1.15)
		)
		_sheaf(Vector3(0.36, 0.0, 0.1), Vector3(-0.3, 1.0, -0.1), _rng.randf_range(0.7, 0.9))
	else:
		for i in 3:
			var from := Vector3(
				-0.45 + _rng.randf() * 0.2,
				0.11 + (0.17 if i == 2 else 0.0),
				-0.16 + i % 2 * 0.3 + (0.14 if i == 2 else 0.0)
			)
			_sheaf(from, Vector3(1.0, 0.0, _rng.randf_range(-0.2, 0.2)), 0.85)
		_loose_stalks(Vector3(0.0, 0.02, 0.35), 10)


func _sheaf(base: Vector3, lean: Vector3, size: float) -> void:
	var up := lean.normalized()
	var across := up.cross(Vector3.FORWARD).normalized()
	var other := up.cross(across)
	var colour := _pick(STRAW)
	var waist := base + up * 0.5 * size
	_beam(base, waist, 0.14 * size, 0.07 * size, 7, colour.darkened(0.08))
	_beam(waist - up * 0.02, waist + up * 0.04, 0.085 * size, 0.085 * size, 7, ROPE.darkened(0.15))
	_casting = false
	for i in 30:
		var angle := i * 2.4
		var out := across * cos(angle) + other * sin(angle)
		var far := _rng.randf_range(0.03, 0.24)
		var end := waist + up * _rng.randf_range(0.32, 0.52) * size + out * far * size
		var tone := _vary(colour, 0.12)
		_leaf(waist + out * 0.04, end, 0.018, tone)
		_spindle(
			end - (end - waist).normalized() * 0.04,
			end + (end - waist).normalized() * 0.11 * size,
			0.022 * size,
			tone.lightened(0.12)
		)
	_casting = true


func _loose_stalks(centre: Vector3, count: int) -> void:
	_casting = false
	var colour := _pick(STRAW)
	for i in count:
		var from := centre + _scatter(0.22)
		var to := (
			from
			+ Vector3(
				_rng.randf_range(0.2, 0.42),
				_rng.randf_range(0.0, 0.04),
				_rng.randf_range(-0.12, 0.12)
			)
		)
		_leaf(from, to, 0.02, _vary(colour, 0.14))
	_casting = true


## Split logs in rows between stakes, sometimes under a few slates, or heaped by the block.
func _firewood(turn: int) -> void:
	var kind := turn % 4
	var bark := _pick(WOOD)
	if kind == 3:
		_chopping_block(bark)
		return
	var width := _rng.randf_range(1.0, 1.7) if kind != 2 else _rng.randf_range(0.8, 1.0)
	var rows: int = [4, 6, 8][kind]
	var radius := _rng.randf_range(0.068, 0.088)
	var height := 0.0
	for row in rows:
		var per := int(width / (radius * 2.05)) - (row % 2)
		# The top of an open stack has been used from one end.
		if kind == 0 and row >= rows - 2:
			per = int(per * _rng.randf_range(0.4, 0.8))
		var from_x := -width * 0.5 + radius + (row % 2) * radius
		for i in per:
			var size := radius * _rng.randf_range(0.8, 1.15)
			var x := from_x + i * radius * 2.05 + _rng.randf_range(-0.015, 0.015)
			var y := radius + row * radius * 1.78
			var long := _rng.randf_range(0.19, 0.27)
			var push := _rng.randf_range(-0.04, 0.04)
			_log(Vector3(x, y, -long + push), Vector3(x, y, long + push), size, _vary(bark, 0.14))
			height = maxf(height, y + radius)
	for side: int in [-1, 1]:
		var x := side * (width * 0.5 + 0.06)
		_beam(
			Vector3(x, -0.08, 0.0),
			Vector3(x + side * 0.03, height + 0.14, 0.0),
			0.05,
			0.04,
			5,
			WOOD[2]
		)
	if kind == 2:
		var slate := _vary(SLATE, 0.1)
		for i in 5:
			var x := -width * 0.55 + i * width * 0.27
			_box(
				Vector3(x, height + 0.09 + (i % 2) * 0.02, 0.0),
				Vector3(width * 0.3, 0.035, 0.68),
				_rng.randf_range(-0.06, 0.06),
				_vary(slate, 0.14)
			)


func _log(from: Vector3, to: Vector3, radius: float, bark: Color) -> void:
	var end := _pick(WOOD_END)
	_beam(from, to, radius, radius * 0.94, _rng.randi_range(5, 7), bark, end)


func _chopping_block(bark: Color) -> void:
	_beam(Vector3(-0.2, -0.05, 0.0), Vector3(-0.2, 0.42, 0.0), 0.2, 0.18, 9, bark, WOOD_END[1])
	var handle_end := Vector3(0.12, 0.74, 0.08)
	_beam(Vector3(-0.22, 0.46, 0.0), handle_end, 0.022, 0.026, 5, WOOD_END[0])
	_box(Vector3(-0.23, 0.47, 0.0), Vector3(0.09, 0.12, 0.045), 0.3, IRON)
	for i in 13:
		var from := Vector3(
			_rng.randf_range(0.02, 0.6),
			0.06 + (0.09 if i > 8 else 0.0),
			_rng.randf_range(-0.3, 0.3)
		)
		var way := Vector3.RIGHT.rotated(Vector3.UP, _rng.randf() * PI) * 0.19
		_log(from - way, from + way, _rng.randf_range(0.05, 0.075), _vary(bark, 0.16))


func _lantern_post(turn: int) -> void:
	var tall := _rng.randf_range(2.0, 2.5)
	var wood := _pick(WOOD)
	var lean := Vector3(_rng.randf_range(-0.05, 0.05), 0.0, _rng.randf_range(-0.05, 0.05))
	var top := Vector3.UP * tall + lean
	for i in 4:
		var angle := i * TAU / 4 + _rng.randf()
		var size := _rng.randf_range(0.09, 0.14)
		_blob(
			Vector3(cos(angle), 0.0, sin(angle)) * 0.12 + Vector3.UP * 0.03,
			Vector3(size, size * 0.7, size),
			_vary(Color("#7C808C"), 0.12),
			5
		)
	_beam(Vector3.DOWN * 0.1, top, 0.075, 0.05, 6, wood, WOOD_END[2])
	var reach := _rng.randf_range(0.36, 0.5)
	var arm := top + Vector3(0.0, -0.14, reach)
	_beam(
		top + Vector3(0.0, -0.16, -0.08),
		arm + Vector3(0.0, 0.02, 0.06),
		0.035,
		0.03,
		5,
		Color("#9E3A28") if turn % 2 == 0 else wood
	)
	_beam(top + Vector3(0.0, -0.5, 0.0), arm + Vector3(0.0, -0.04, -0.12), 0.022, 0.022, 4, wood)
	var hook := arm + Vector3.DOWN * 0.12
	_beam(arm, hook, 0.006, 0.006, 3, IRON)
	_lantern(hook, turn % 3)


## `form`: square frame, round paper or six sided.
func _lantern(hook: Vector3, form: int) -> void:
	var size := _rng.randf_range(0.11, 0.15)
	var high := size * (2.4 if form == 2 else 2.0)
	var centre := hook + Vector3.DOWN * (high * 0.5 + 0.08)
	var paper := _pick(PAPER)
	var sides: int = [4, 18, 6][form]
	var bulge: float = [1.0, 1.28, 1.08][form]
	var spin := PI / 4 if form == 0 else _rng.randf()
	# A rounded profile, lit from inside: bright at the waist, dim towards the frames.
	var levels: Array[Vector2] = [
		Vector2(0.66, -0.5),
		Vector2(0.94, -0.3),
		Vector2(1.0, 0.0),
		Vector2(0.94, 0.3),
		Vector2(0.66, 0.5)
	]
	if form == 0:
		var square: Array[Vector2] = [
			Vector2(0.8, -0.5), Vector2(1.0, -0.25), Vector2(1.04, 0.0), Vector2(1.0, 0.25)
		]
		square.append(Vector2(0.8, 0.5))
		levels = square
	var dim: Array[float] = [0.28, 0.02, 0.06, 0.34]
	for band in levels.size() - 1:
		var lower := _ring(
			centre, Vector2(levels[band].x * size * bulge, levels[band].y * high), sides, spin
		)
		var upper := _ring(
			centre,
			Vector2(levels[band + 1].x * size * bulge, levels[band + 1].y * high),
			sides,
			spin
		)
		for i in sides:
			var j := (i + 1) % sides
			var tone := paper.darkened(dim[band] + (0.07 if i % 2 == 0 else 0.0))
			_glow_quad(lower[i], lower[j], upper[j], upper[i], centre, tone)
			# Thin ribs of bamboo, every other face on the round one.
			if form != 1 or i % 3 == 0:
				_beam(lower[i], upper[i], 0.004, 0.004, 3, paper.darkened(0.5))
	var cap := centre + Vector3.UP * high * 0.5
	var roof := SLATE if form != 1 else Color("#9E3A28")
	_beam(cap, cap + Vector3.UP * 0.07, size * 1.25, size * 0.2, maxi(sides, 4), roof, roof)
	var base := centre + Vector3.DOWN * high * 0.5
	_beam(base + Vector3.DOWN * 0.035, base, size * 0.5, size * 0.78, maxi(sides, 4), IRON, IRON)
	_beam(base + Vector3.DOWN * 0.19, base, 0.012, 0.022, 4, Color("#B5332A"))


## A planter of blooms on the ground, on short legs or on a little bench, against a wall.
func _flower_box(turn: int) -> void:
	var width := _rng.randf_range(0.6, 1.15)
	var lift: float = [0.0, 0.38, 0.16][turn % 3]
	var wood: Color = [BLUES[1], WOOD[1], Color("#9E3A28"), WOOD[4]][turn % 4]
	var depth := 0.27
	if lift > 0.0:
		for side: int in [-1, 1]:
			for face: int in [-1, 1]:
				var at := Vector3(side * width * 0.4, -0.04, face * 0.09)
				_beam(at, at + Vector3.UP * (lift + 0.06), 0.028, 0.028, 4, WOOD[2])
	for row in 2:
		for face: int in [-1, 1]:
			var at := Vector3(0.0, lift + 0.055 + row * 0.1, face * depth * 0.5)
			_box(
				at,
				Vector3(width + row * 0.02, 0.092, 0.035),
				_rng.randf_range(-0.025, 0.025),
				_vary(wood, 0.12)
			)
		for side: int in [-1, 1]:
			_box(
				Vector3(side * width * 0.5, lift + 0.055 + row * 0.1, 0.0),
				Vector3(0.04, 0.092, depth),
				0.0,
				wood.darkened(0.15)
			)
	_box(
		Vector3(0.0, lift + 0.17, 0.0),
		Vector3(width - 0.05, 0.03, depth - 0.05),
		0.0,
		Color("#4A3426")
	)
	_casting = false
	var main := BLOOMS[(turn * 2) % BLOOMS.size()]
	var second := BLOOMS[(turn * 2 + 1 + turn / 3) % BLOOMS.size()]
	for i in int(width * 30.0):
		var root := Vector3(
			_rng.randf_range(-0.46, 0.46) * width, lift + 0.18, _rng.randf_range(-0.09, 0.09)
		)
		var tip := (
			root
			+ Vector3(
				_rng.randf_range(-0.09, 0.09),
				_rng.randf_range(0.05, 0.19),
				_rng.randf_range(-0.05, 0.11)
			)
		)
		_leaf(root, tip, 0.075, _vary(_pick(GREENS), 0.1))
		if i % 2 == 0:
			var head := tip + Vector3(0.0, _rng.randf_range(0.0, 0.05), 0.0)
			var size := _rng.randf_range(0.024, 0.04)
			_blob(
				head,
				Vector3(size, size * 0.65, size),
				_vary(main if _rng.randf() < 0.7 else second, 0.08),
				4
			)
	_casting = true


## Folded cloth on a low stool, on a mat or over a crate.
func _folded_cloth(turn: int) -> void:
	var kind := turn % 3
	var top := 0.04
	if kind == 0:
		top = _rng.randf_range(0.32, 0.42)
		_box(Vector3(0.0, top, 0.0), Vector3(0.72, 0.05, 0.42), 0.0, _pick(WOOD))
		for side: int in [-1, 1]:
			for face: int in [-1, 1]:
				_beam(
					Vector3(side * 0.34, -0.04, face * 0.19),
					Vector3(side * 0.28, top, face * 0.14),
					0.028,
					0.028,
					4,
					WOOD[2]
				)
		top += 0.03
	elif kind == 1:
		top = 0.36
		for row in 3:
			for face: int in [-1, 1]:
				_box(
					Vector3(0.0, 0.06 + row * 0.12, face * 0.2),
					Vector3(0.66, 0.09, 0.035),
					0.0,
					_vary(WOOD[3], 0.12)
				)
				_box(
					Vector3(face * 0.32, 0.06 + row * 0.12, 0.0),
					Vector3(0.035, 0.09, 0.38),
					0.0,
					_vary(WOOD[1], 0.12)
				)
		_box(Vector3(0.0, top, 0.0), Vector3(0.68, 0.035, 0.44), 0.02, WOOD[3])
		top += 0.02
	else:
		_box(
			Vector3(0.0, 0.015, 0.0),
			Vector3(0.9, 0.03, 0.55),
			_rng.randf_range(-0.1, 0.1),
			STRAW[1]
		)
	var piles := 2 if turn % 2 == 0 else 1
	for pile in piles:
		var x := (pile - (piles - 1) * 0.5) * 0.33
		var high := top
		for i in _rng.randi_range(2, 4):
			var dye := _pick(BLUES) if _rng.randf() < 0.78 else _pick(WARM_CLOTH)
			var yaw := _rng.randf_range(-0.18, 0.18)
			var wide := _rng.randf_range(0.27, 0.34)
			_box(Vector3(x, high + 0.028, 0.0), Vector3(wide, 0.055, 0.3), yaw, dye)
			_box(
				Vector3(x, high + 0.028, 0.152),
				Vector3(wide * 0.96, 0.02, 0.012),
				yaw,
				dye.darkened(0.3)
			)
			high += 0.056


## Round bamboo sieves of grain, chillies or greens, on a trestle or leaning.
func _drying_tray(turn: int) -> void:
	var radius := _rng.randf_range(0.34, 0.46)
	var high := _rng.randf_range(0.5, 0.75)
	for side: int in [-1, 1]:
		for face: int in [-1, 1]:
			_beam(
				Vector3(side * radius * 0.85, -0.05, face * radius * 0.7),
				Vector3(side * radius * 0.45, high, face * radius * 0.35),
				0.03,
				0.025,
				4,
				WOOD[turn % WOOD.size()]
			)
	var centre := Vector3(0.0, high + 0.04, 0.0)
	var rim := _ring(centre, Vector2(radius, 0.03), 14, 0.0)
	_disc(centre, radius, 14, STRAW[2].darkened(0.12))
	for i in 14:
		_beam(rim[i], rim[(i + 1) % 14], 0.028, 0.028, 4, _pick(WICKER))
	_casting = false
	var load_kind := turn % 3
	for i in 60:
		var angle := _rng.randf() * TAU
		var from := (
			centre
			+ Vector3(cos(angle), 0.0, sin(angle)) * sqrt(_rng.randf()) * radius * 0.86
			+ Vector3.UP * 0.02
		)
		if load_kind == 0:
			_spindle(from, from + _scatter(0.09), 0.02, _vary(_pick(CHILLI), 0.1))
		elif load_kind == 1:
			_blob(from, Vector3(0.028, 0.018, 0.028), _vary(STRAW[0], 0.14), 4)
		else:
			_leaf(
				from, from + _scatter(0.14) + Vector3.UP * 0.03, 0.055, _vary(_pick(GREENS), 0.14)
			)
	_casting = true


# --- shapes ---------------------------------------------------------------------------------


func _pick(colours: Array[Color]) -> Color:
	return colours[_rng.randi() % colours.size()]


func _vary(colour: Color, amount: float) -> Color:
	var by := _rng.randf_range(-amount, amount)
	return colour.lightened(by) if by > 0.0 else colour.darkened(-by)


func _scatter(reach: float) -> Vector3:
	var angle := _rng.randf() * TAU
	return Vector3(cos(angle), 0.0, sin(angle)) * sqrt(_rng.randf()) * reach


## Points around `centre`: `size` is the radius and the height over the centre.
func _ring(centre: Vector3, size: Vector2, sides: int, spin: float) -> PackedVector3Array:
	var points := PackedVector3Array()
	for i in sides:
		var angle := spin + TAU * i / sides
		points.append(centre + Vector3(cos(angle) * size.x, size.y, sin(angle) * size.x))
	return points


## A tapered prism from `from` to `to`; with `end` its two ends are closed in that colour.
func _beam(
	from: Vector3,
	to: Vector3,
	r_from: float,
	r_to: float,
	sides: int,
	colour: Color,
	end := Color.TRANSPARENT
) -> void:
	var way := (to - from).normalized()
	var across := way.cross(Vector3.UP if absf(way.y) < 0.95 else Vector3.RIGHT).normalized()
	var middle := (from + to) * 0.5
	for i in sides:
		var a := across.rotated(way, TAU * i / sides)
		var b := across.rotated(way, TAU * (i + 1) / sides)
		_quad(from + a * r_from, from + b * r_from, to + b * r_to, to + a * r_to, middle, colour)
		if end.a > 0.0:
			_tri(from, from + a * r_from, from + b * r_from, middle, end)
			_tri(to, to + a * r_to, to + b * r_to, middle, end)


func _box(centre: Vector3, size: Vector3, yaw: float, colour: Color) -> void:
	var turn := Basis(Vector3.UP, yaw)
	var half := size * 0.5
	var c: Array[Vector3] = []
	for i in 8:
		var corner := Vector3(1 if i & 1 else -1, 1 if i & 2 else -1, 1 if i & 4 else -1)
		c.append(centre + turn * (corner * half))
	for face: Array in [
		[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]
	]:
		_quad(c[face[0]], c[face[1]], c[face[2]], c[face[3]], centre, colour)


## A pointed piece from `from` to `to`, widest near its head: a chilli, an ear, a tuft.
func _spindle(from: Vector3, to: Vector3, radius: float, colour: Color) -> void:
	var way := to - from
	var across := (
		way.cross(Vector3.UP if absf(way.normalized().y) < 0.95 else Vector3.RIGHT).normalized()
	)
	var other := way.cross(across).normalized()
	var waist := from + way * 0.38
	var ring: Array[Vector3] = [
		waist + across * radius,
		waist + other * radius,
		waist - across * radius,
		waist - other * radius
	]
	for i in 4:
		_tri(from, ring[i], ring[(i + 1) % 4], waist, colour)
		_tri(to, ring[i], ring[(i + 1) % 4], waist, colour.darkened(0.08))


func _blob(centre: Vector3, radii: Vector3, colour: Color, sides: int) -> void:
	var spin := _rng.randf() * TAU
	var low := _ring(centre, Vector2(1.0, 0.0), sides, spin)
	for i in sides:
		var a := centre + (low[i] - centre) * radii
		var b := centre + (low[(i + 1) % sides] - centre) * radii
		_tri(centre + Vector3.UP * radii.y, a, b, centre, colour.lightened(0.08))
		_tri(centre + Vector3.DOWN * radii.y, a, b, centre, colour.darkened(0.15))


## A leaf or a flat stalk: two triangles folded along its length.
func _leaf(from: Vector3, to: Vector3, width: float, colour: Color) -> void:
	var way := to - from
	var across := (
		way.cross(Vector3.UP if absf(way.normalized().y) < 0.95 else Vector3.RIGHT).normalized()
	)
	var middle := from + way * 0.55
	var below := middle + Vector3.DOWN
	_tri(from, middle + across * width * 0.5, to, below, colour)
	_tri(from, to, middle - across * width * 0.5, below, colour.darkened(0.1))


func _disc(centre: Vector3, radius: float, sides: int, colour: Color) -> void:
	_mound(centre, radius, 0.0, sides, colour)


func _mound(centre: Vector3, radius: float, high: float, sides: int, colour: Color) -> void:
	var rim := _ring(centre, Vector2(radius, 0.0), sides, 0.0)
	var top := centre + Vector3.UP * high
	for i in sides:
		_tri(top, rim[i], rim[(i + 1) % sides], centre + Vector3.DOWN, _vary(colour, 0.08))


func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, inside: Vector3, colour: Color) -> void:
	_tri(a, b, c, inside, colour)
	_tri(a, c, d, inside, colour)


## Adds a triangle of the piece being built, its front turned away from `inside`.
func _tri(a: Vector3, b: Vector3, c: Vector3, inside: Vector3, colour: Color) -> void:
	var shade := _rng.randf_range(1.0 - FACE_JITTER, 1.0 + FACE_JITTER)
	var points: Array[Vector3] = [_place * a, _place * b, _place * c]
	var out := (points[0] + points[1] + points[2]) / 3.0 - _place * inside
	var normal := (points[2] - points[0]).cross(points[1] - points[0]).normalized()
	if normal.dot(out) < 0.0:
		var swap := points[1]
		points[1] = points[2]
		points[2] = swap
		normal = -normal
	for point in points:
		var high := clampf((point.y - _foot) / SHADE_HEIGHT, 0.0, 1.0)
		var light := shade * lerpf(SHADE_FOOT, 1.0, high)
		_matte.set_color(Color(colour.r * light, colour.g * light, colour.b * light))
		_matte.set_normal(normal)
		_matte.add_vertex(point - _origin)
		if _casting:
			_shade.set_color(colour)
			_shade.set_normal(normal)
			_shade.add_vertex(point)


func _glow_quad(
	a: Vector3, b: Vector3, c: Vector3, d: Vector3, inside: Vector3, colour: Color
) -> void:
	for corners: Array in [[a, b, c], [a, c, d]]:
		var points: Array[Vector3] = [_place * corners[0], _place * corners[1], _place * corners[2]]
		var out := (points[0] + points[1] + points[2]) / 3.0 - _place * inside
		var normal := (points[2] - points[0]).cross(points[1] - points[0]).normalized()
		if normal.dot(out) < 0.0:
			var swap := points[1]
			points[1] = points[2]
			points[2] = swap
			normal = -normal
		for point in points:
			_glow.set_color(colour)
			_glow.set_normal(normal)
			_glow.add_vertex(point - _origin)
	_glow_used += 2


static func _new_tool() -> SurfaceTool:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	return tool


static func _triangles(mesh: ArrayMesh) -> int:
	var total := 0
	for surface in mesh.get_surface_count():
		total += mesh.surface_get_array_len(surface) / 3
	return total


static func _material(glows: bool) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.roughness = 0.95
	material.metallic_specular = 0.2
	if glows:
		# Unshaded paper, just under white: it reads as lit by day without blooming.
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.albedo_color = Color(GLOW_ENERGY, GLOW_ENERGY, GLOW_ENERGY)
	return material
