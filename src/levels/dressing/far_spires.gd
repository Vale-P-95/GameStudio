## The middle distance of a high valley (board 35): needles of rock with pines rising out of the
## sea of clouds, and old stone bridges between some of them. Built from a few shapes drawn many
## times; where they stand is data.
class_name FarSpires
extends Node3D

const SHADER := preload("res://assets/art/shaders/far_spire.gdshader")
const NOISE := ChimneySmoke.FLOW_NOISE
const SHAPES := 5
const SIDES := 24
const RINGS := 20
## The spires are drawn by sector around the valley, so those behind the eye cost nothing.
const SECTORS := 6
const PINES_PER_NEEDLE := 34
const ROCK := Color(0.44, 0.50, 0.66)
const ROCK_WARM := Color(0.66, 0.62, 0.60)
const MOSS := Color(0.16, 0.30, 0.17)
const PINE := Color(0.10, 0.23, 0.20)
const MASONRY := Color(0.52, 0.52, 0.58)
# The fortress carries its own warmth in the vertex alpha (below one): the shader lights it from
# within and clears the air in front of it, so that the red reads from the valley (boards 150-153).
const LACQUER := Color(0.68, 0.27, 0.20, 0.65)
const SLATE := Color(0.30, 0.36, 0.48, 0.80)
const GILT := Color(0.92, 0.76, 0.42, 0.35)
const FORTRESS_STONE := Color(0.50, 0.55, 0.66, 0.90)
const FORTRESS_SCALE := 1.5

## Shared by rock, pines and bridges: HighHorizon hands it the colour of the air.
var material := ShaderMaterial.new()
var _random := RandomNumberGenerator.new()


## `rules` holds `seed`, `spires` ([x, z, top, radius, needles around]) and `bridges`
## ([x0, z0, x1, z1, deck height]).
func setup(rules: Dictionary, cloud_level: float) -> void:
	_random.seed = int(rules.get("seed", 1))
	material.shader = SHADER
	material.set_shader_parameter("grain", NOISE)
	material.set_shader_parameter("cloud_level", cloud_level)
	# Transforms by "sector/shape" and, for the pines, by sector.
	var places: Dictionary[String, Array] = {}
	var pines: Dictionary[int, Array] = {}
	var shapes: Array[Dictionary] = []
	for i in SHAPES:
		shapes.append(_shape(i))
	for spire: Array in rules.get("spires", []):
		var at := Vector2(spire[0], spire[1])
		var radius := float(spire[3])
		# One needle and, around it, smaller ones leaning on its flanks.
		for n in 1 + int(spire[4]):
			var share := 1.0 if n == 0 else _random.randf_range(0.34, 0.66)
			var way := (
				Vector2.from_angle(_random.randf() * TAU) * radius * (0.0 if n == 0 else 1.25)
			)
			var foot := cloud_level - 26.0
			var height := (float(spire[2]) - foot) * (1.0 if n == 0 else share + 0.18)
			var wide := radius * (1.0 if n == 0 else share)
			var kind := _random.randi_range(0, SHAPES - 1)
			var basis := Basis(Vector3.UP, _random.randf() * TAU).scaled_local(
				Vector3(wide, height, wide * _random.randf_range(0.75, 1.15))
			)
			var spot := Transform3D(basis, Vector3(at.x + way.x, foot, at.y + way.y))
			var sector := int(fposmod(at.angle(), TAU) / TAU * SECTORS)
			var key := "%d/%d" % [sector, kind]
			if not places.has(key):
				places[key] = []
			places[key].append(spot)
			if not pines.has(sector):
				pines[sector] = []
			_dress(pines[sector], shapes[kind], spot, wide)
	for key: String in places:
		var kind := int(key.get_slice("/", 1))
		_add_many("Needles%s" % key.replace("/", "_"), shapes[kind]["mesh"], places[key])
	var pine := _pine()
	for sector: int in pines:
		_add_many("Pines%d" % sector, pine, pines[sector])
	_add_bridges(rules.get("bridges", []), cloud_level)
	_add_fortress(rules.get("fortress", []))


## A needle one metre across and one high, and the spots on it where pines can root.
func _shape(seed_offset: int) -> Dictionary:
	var noise := FastNoiseLite.new()
	noise.seed = int(_random.seed) + seed_offset * 31
	noise.frequency = 0.9
	var rows: Array[PackedVector3Array] = []
	for ring in RINGS + 1:
		var up := float(ring) / RINGS
		var row := PackedVector3Array()
		# Broad at the foot, shoulders half way, a blunt broken head.
		var waist := lerpf(1.35, 0.42, pow(up, 0.75))
		waist += 0.22 * noise.get_noise_1d(up * 4.0 + seed_offset)
		for side in SIDES:
			var turn := TAU * side / SIDES
			var out := Vector2.from_angle(turn)
			var rough := noise.get_noise_3d(out.x * 1.6, up * 2.2, out.y * 1.6)
			var groove := noise.get_noise_3d(out.x * 4.0, up * 0.7, out.y * 4.0)
			var reach := waist * (1.0 + 0.45 * rough + 0.42 * groove)
			var level := up + 0.035 * noise.get_noise_2d(out.x * 3.0, out.y * 3.0 + up * 9.0)
			row.append(Vector3(out.x * reach, level, out.y * reach))
		rows.append(row)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(0)
	var roots := PackedVector3Array()
	var crown := Vector3(0.0, 1.03, 0.0)
	# The colour belongs to the point, not to the face: it runs softly over the rock.
	var tints: Array[PackedColorArray] = []
	for ring in RINGS + 1:
		var tones := PackedColorArray()
		for side in SIDES:
			var mix := clampf(noise.get_noise_2d(side * 0.5, ring) + 0.4, 0, 1)
			var tint := ROCK.lerp(ROCK_WARM, mix)
			# Where the rock steps in, a shelf holds moss and trees.
			if ring > 4 and ring < RINGS:
				var here := rows[ring][side]
				var above := rows[ring + 1][side]
				var step := Vector2(here.x, here.z).length() - Vector2(above.x, above.z).length()
				tint = tint.lerp(MOSS, clampf(step * 6.0, 0.0, 0.75))
				if step > 0.05:
					roots.append(above)
			tones.append(tint if ring < RINGS else MOSS)
		tints.append(tones)
	for ring in RINGS:
		for side in SIDES:
			var next := (side + 1) % SIDES
			for corner: Vector2i in [
				Vector2i(side, ring),
				Vector2i(next, ring),
				Vector2i(side, ring + 1),
				Vector2i(side, ring + 1),
				Vector2i(next, ring),
				Vector2i(next, ring + 1)
			]:
				tool.set_color(tints[corner.y][corner.x])
				tool.add_vertex(rows[corner.y][corner.x])
	var top := rows[RINGS]
	for side in SIDES:
		for corner: Vector3 in [top[side], top[(side + 1) % SIDES], crown]:
			tool.set_color(MOSS)
			tool.add_vertex(corner)
		roots.append(top[side].lerp(crown, _random.randf_range(0.1, 0.8)))
		roots.append(top[side].lerp(crown, _random.randf_range(0.1, 0.8)))
	tool.index()
	tool.generate_normals()
	tool.set_material(material)
	return {"mesh": tool.commit(), "roots": roots}


## Pines on the head and the shelves of one needle.
func _dress(pines: Array, shape: Dictionary, spot: Transform3D, wide: float) -> void:
	var roots: PackedVector3Array = shape["roots"]
	for i in mini(PINES_PER_NEEDLE, roots.size()):
		# Spread over the whole list: head and shelves alike.
		var root := roots[(i * roots.size()) / mini(PINES_PER_NEEDLE, roots.size())]
		var tall := _random.randf_range(10.0, 20.0) * clampf(wide / 24.0, 0.5, 1.2)
		var basis := Basis(Vector3.UP, _random.randf() * TAU).scaled_local(
			Vector3(tall, tall * _random.randf_range(0.85, 1.3), tall)
		)
		pines.append(Transform3D(basis, spot * root - Vector3.UP * tall * 0.12))


## A pine one metre high: three ragged skirts of boughs.
func _pine() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var tips := 6
	for tier in 3:
		var low := 0.06 + 0.27 * tier
		var reach := 0.34 - 0.08 * tier
		var peak := Vector3(0.0, low + 0.46 - 0.02 * tier, 0.0)
		for i in tips * 2:
			var a := TAU * i / (tips * 2)
			var b := TAU * (i + 1) / (tips * 2)
			var ra := reach * (1.0 if i % 2 == 0 else 0.55)
			var rb := reach * (1.0 if i % 2 == 1 else 0.55)
			var from := Vector3(cos(a) * ra, low + (0.0 if i % 2 == 0 else 0.08), sin(a) * ra)
			var to := Vector3(cos(b) * rb, low + (0.0 if i % 2 == 1 else 0.08), sin(b) * rb)
			for corner: Vector3 in [from, to, peak]:
				tool.set_color(PINE.lightened(0.07 * tier + (0.08 if corner == peak else 0.0)))
				tool.add_vertex(corner)
	tool.generate_normals()
	tool.set_material(material)
	return tool.commit()


func _add_many(title: String, mesh: Mesh, spots: Array) -> void:
	if spots.is_empty():
		return
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = mesh
	many.instance_count = spots.size()
	for i in spots.size():
		many.set_instance_transform(i, spots[i])
	var node := MultiMeshInstance3D.new()
	node.name = title
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## Old bridges: a deck on tall piers with round arches between them.
func _add_bridges(bridges: Array, cloud_level: float) -> void:
	if bridges.is_empty():
		return
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	for bridge: Array in bridges:
		var from := Vector3(bridge[0], bridge[4], bridge[1])
		var to := Vector3(bridge[2], bridge[4], bridge[3])
		var along := to - from
		var spans := maxi(int(along.length() / 34.0), 1)
		var step := along / spans
		var side := Vector3(-along.z, 0.0, along.x).normalized() * 4.0
		var thick := step.length() * 0.12
		for i in spans + 1:
			var at := from + step * i
			var foot := Vector3(at.x, cloud_level - 20.0, at.z)
			_add_block(tool, foot, at - Vector3.UP * 1.0, step.normalized() * thick * 0.5, side)
			_add_block(
				tool, at, at + Vector3.UP * 3.0, step.normalized() * thick * 0.3, side * 1.15
			)
		for i in spans:
			var at := from + step * i
			# The arch: short lintels that hang lower towards the piers.
			for k in 10:
				var near := float(k) / 10.0
				var far := float(k + 1) / 10.0
				var bend := 1.0 - sin(PI * (near + far) * 0.5)
				var drop := 1.6 + bend * step.length() * 0.36
				var middle := at + step * (near + far) * 0.5
				_add_block(
					tool,
					middle - Vector3.UP * drop,
					middle + Vector3.UP * 0.4,
					step * 0.05,
					side * 0.9
				)
	tool.generate_normals()
	tool.set_material(material)
	var node := MeshInstance3D.new()
	node.name = "Bridges"
	node.mesh = tool.commit()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## The fortress on the highest near needle (boards 150-153): a stone base, a keep of three red
## storeys under wide slate roofs and two lower towers. `spot` is [x, z, floor height, yaw].
func _add_fortress(spot: Array) -> void:
	if spot.size() < 4:
		return
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	# The base reaches down into the rock, so that no gap shows under it.
	# Stepped courses that grow out of the needle: narrow at the foot, as wide as the keep on top.
	for course in 6:
		var low := -30.0 + 5.5 * course
		var tone := FORTRESS_STONE.darkened(0.3 - 0.05 * course)
		_add_tower(tool, Vector3(0, low, 0), 6.0 + 1.6 * course, 5.7, tone)
	_add_tower(tool, Vector3(0, 3, 0), 15.0, 3.0, FORTRESS_STONE)
	var level := 6.0
	for storey in 3:
		var half := 13.0 - 3.0 * storey
		_add_tower(tool, Vector3(0, level, 0), half, 9.0, LACQUER)
		_add_windows(tool, level + 3.0, half + 0.15, 3 + (2 - storey))
		_add_roof(tool, Vector3(0, level + 9.0, 0), half * 1.55, half * 0.55, 5.0)
		level += 11.0
	_add_tower(tool, Vector3(0, level, 0), 0.7, 11.0, GILT)
	for side: float in [-1.0, 1.0]:
		var at := Vector3(side * 19.0, -4.0, side * 3.0)
		_add_tower(tool, at + Vector3.DOWN * 16.0, 4.6, 22.0, FORTRESS_STONE.darkened(0.25))
		_add_tower(tool, at + Vector3.UP * 6.0, 4.0, 8.0, LACQUER)
		_add_roof(tool, at + Vector3.UP * 14.0, 7.0, 0.5, 8.0)
	# The halls in front, one on each side of the gate.
	for side: float in [-1.0, 1.0]:
		var at := Vector3(side * 9.5, 0.0, 14.0)
		_add_tower(tool, at + Vector3.DOWN * 14.0, 5.6, 17.0, FORTRESS_STONE.darkened(0.2))
		_add_tower(tool, at + Vector3.UP * 3.0, 5.2, 6.5, LACQUER)
		_add_roof(tool, at + Vector3.UP * 9.5, 8.6, 2.6, 3.6)
	tool.generate_normals()
	tool.set_material(material)
	var node := MeshInstance3D.new()
	node.name = "Fortress"
	node.mesh = tool.commit()
	node.position = Vector3(spot[0], spot[2], spot[1])
	node.rotation.y = deg_to_rad(spot[3])
	node.scale = Vector3.ONE * FORTRESS_SCALE
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


func _add_tower(tool: SurfaceTool, foot: Vector3, half: float, tall: float, tint: Color) -> void:
	var ring: Array[Vector3] = [
		Vector3(-half, 0, -half),
		Vector3(half, 0, -half),
		Vector3(half, 0, half),
		Vector3(-half, 0, half)
	]
	for i in 4:
		var a := foot + ring[i]
		var b := foot + ring[(i + 1) % 4]
		var up := Vector3.UP * tall
		for corner: Vector3 in [a, b, b + up, a, b + up, a + up]:
			tool.set_color(tint.darkened(0.08 * (i % 2)))
			tool.add_vertex(corner)


## Lit openings in a row on the four walls of a storey.
func _add_windows(tool: SurfaceTool, low: float, out: float, count: int) -> void:
	for wall in 4:
		var turn := Basis(Vector3.UP, wall * PI / 2)
		for i in count:
			var x := ((i + 0.5) / count - 0.5) * out * 1.7
			var a := turn * Vector3(x - 0.8, low, out)
			var b := turn * Vector3(x + 0.8, low, out)
			var up := Vector3.UP * 3.6
			for corner: Vector3 in [a, a + up, b + up, a, b + up, b]:
				tool.set_color(GILT)
				tool.add_vertex(corner)


## A hipped roof: eaves that turn up at the corners, `top` half as wide as its ridge.
func _add_roof(tool: SurfaceTool, at: Vector3, eave: float, top: float, rise: float) -> void:
	var rim: Array[Vector3] = []
	var ridge: Array[Vector3] = []
	for i in 4:
		var corner := Vector2.from_angle(-TAU * (i + 2.5) / 4.0) * sqrt(2.0)
		var next := Vector2.from_angle(-TAU * (i + 3.5) / 4.0) * sqrt(2.0)
		var mid := (corner + next) * 0.5
		rim.append(at + Vector3(corner.x * eave, eave * 0.12, corner.y * eave))
		rim.append(at + Vector3(mid.x * eave * 0.92, 0, mid.y * eave * 0.92))
		ridge.append(at + Vector3(corner.x * top, rise, corner.y * top))
		ridge.append(at + Vector3(mid.x * top, rise, mid.y * top))
	for i in 8:
		var j := (i + 1) % 8
		for corner: Vector3 in [rim[i], rim[j], ridge[j], rim[i], ridge[j], ridge[i]]:
			tool.set_color(SLATE.lightened(0.05 * (i % 2)))
			tool.add_vertex(corner)
		# Flat cap over the ridge and the dark underside of the eaves.
		for corner: Vector3 in [ridge[i], ridge[j], at + Vector3.UP * rise]:
			tool.set_color(SLATE)
			tool.add_vertex(corner)
		for corner: Vector3 in [rim[j], rim[i], at + Vector3.UP * 0.5]:
			tool.set_color(SLATE.darkened(0.4))
			tool.add_vertex(corner)


## An upright block from `low` to `high`, half as long as `half` and half as deep as `side`.
func _add_block(
	tool: SurfaceTool, low: Vector3, high: Vector3, half: Vector3, side: Vector3
) -> void:
	var deep := side * 0.5
	var ring: Array[Vector3] = [-half - deep, half - deep, half + deep, -half + deep]
	var faces: Array = []
	for i in 4:
		var a := ring[i]
		var b := ring[(i + 1) % 4]
		faces.append([low + a, low + b, high + b, high + a])
	faces.append([high + ring[0], high + ring[1], high + ring[2], high + ring[3]])
	for face: Array in faces:
		var tint := MASONRY.darkened(_random.randf() * 0.14)
		for i: int in [0, 1, 2, 0, 2, 3]:
			tool.set_color(tint)
			tool.add_vertex(face[i])
