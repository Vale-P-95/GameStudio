## The middle distance of a high valley (board 35): needles of slate with cedars rising out of the
## sea of clouds, old stone bridges between some of them and a fortress on the highest. The rocks
## are carved by tools/blender/rocks/make_far_needles.py, the trees are portraits of those of the
## valley (tools/art/far/bake_far_trees.py), fortress and bridges are built with the pieces of the
## village (tools/blender/village_kit/late_vales_fortress.py). Where they stand is data.
class_name FarSpires
extends Node3D

const DIR := "res://assets/art/3d/environments/eight_vales/far/"
const ROCK_SHADER := preload("res://assets/art/shaders/far_rock.gdshader")
const TREE_SHADER := preload("res://assets/art/shaders/far_trees.gdshader")
const BUILT_SHADER := preload("res://assets/art/shaders/far_built.gdshader")
const ROCK := "res://assets/art/environments/library3d/vales_cliff_%s.webp"
const ATLAS := "res://assets/art/3d/environments/eight_vales/eight_vales_kit/%s"
const GLOW := (
	"res://assets/art/3d/environments/hollow_plains/hp_village_kit/" + "hp_village_kit_glow.png"
)
const SHAPES: Array[String] = ["a", "b", "c", "d", "e"]
## The spires are drawn by sector around the valley, so those behind the eye cost nothing.
const SECTORS := 6
## No tree roots so near the middle of the fortress (m): its walls stand there.
const FORTRESS_ROOM := 31.0
## A unit of the fortress and of the bridges is worth so many metres (late_vales_fortress.py).
const BUILT_SCALE := 4.0
const BRIDGE_SPAN := 34.0
## How far the foot of a needle goes under the clouds (m).
const SUNK := 26.0
const PORTRAITS := 8

## Rock, trees and masonry: HighHorizon hands all three the light of the hour.
var materials: Array[ShaderMaterial] = []
var _rock := ShaderMaterial.new()
var _trees := ShaderMaterial.new()
var _built := ShaderMaterial.new()
var _random := RandomNumberGenerator.new()
var _fortress_at := Vector2.INF


## `rules` holds `seed`, `spires` ([x, z, top, radius, needles around] and, if it matters, the
## shape), `bridges` ([x0, z0, x1, z1, deck height]), `fortress` ([x, z, floor height, yaw]),
## `trees` (on a whole needle) and `look` (uniforms of the rock, by name). `turf` is the ground of
## the valley.
func setup(rules: Dictionary, cloud_level: float, turf: Texture2D = null) -> void:
	_random.seed = int(rules.get("seed", 1))
	_paint(rules.get("look", {}), cloud_level, turf)
	var shapes: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(DIR + "far_needles.json")
	)
	var fortress: Array = rules.get("fortress", [])
	if fortress.size() >= 4:
		_fortress_at = Vector2(fortress[0], fortress[1])
	# Transforms by "sector/shape" and, for the trees, [transform, custom] by sector.
	var places: Dictionary[String, Array] = {}
	var woods: Dictionary[int, Array] = {}
	for spire: Array in rules.get("spires", []):
		var sector := int(fposmod(Vector2(spire[0], spire[1]).angle(), TAU) / TAU * SECTORS)
		for needle: Array in _needles_of(spire, cloud_level):
			var kind: String = needle[0]
			var spot: Transform3D = needle[1]
			spot = spot.scaled_local(
				Vector3(
					1.0 / shapes[kind]["radius"],
					1.0 / shapes[kind]["high"],
					1.0 / shapes[kind]["radius"]
				)
			)
			var key := "%d_%s" % [sector, kind]
			if not places.has(key):
				places[key] = []
			places[key].append(spot)
			if not woods.has(sector):
				woods[sector] = []
			var count := int(float(rules.get("trees", 90)) * clampf(needle[2] / 26.0, 0.3, 1.4))
			_plant(woods[sector], shapes[kind]["roots"], spot, count)
	for key: String in places:
		var mesh := LandDressing.mesh_from_scene(DIR + "far_needle_%s.glb" % key.get_slice("_", 1))
		_add_many("Needles" + key, mesh, places[key], _rock)
	for sector: int in woods:
		_add_woods("Woods%d" % sector, woods[sector])
	_add_bridges(rules.get("bridges", []))
	_add_fortress(fortress)


## Hands a value of the light to everything that stands out there.
func light(uniform_name: StringName, value: Variant) -> void:
	for paint in materials:
		paint.set_shader_parameter(uniform_name, value)


func _paint(look: Dictionary, cloud_level: float, turf: Texture2D) -> void:
	materials = [_rock, _trees, _built]
	_rock.shader = ROCK_SHADER
	_rock.set_shader_parameter("rock_albedo", load(ROCK % "albedo_height"))
	_rock.set_shader_parameter("rock_relief", load(ROCK % "normal_rough"))
	_rock.set_shader_parameter("turf_albedo", turf)
	for value: String in look:
		var given: Variant = look[value]
		if given is Array:
			given = Vector3(given[0], given[1], given[2])
		_rock.set_shader_parameter(value, given)
	_trees.shader = TREE_SHADER
	_trees.set_shader_parameter("portraits", load(DIR + "far_cedars_albedo.png"))
	_trees.set_shader_parameter("portraits_facing", load(DIR + "far_cedars_normal.png"))
	_built.shader = BUILT_SHADER
	_built.set_shader_parameter("albedo_atlas", load(ATLAS % "eight_vales_kit_albedo.png"))
	_built.set_shader_parameter("glow_atlas", load(GLOW))
	light(&"cloud_level", cloud_level)


## One tall needle and, around it, smaller ones that lean on its flanks: [shape, transform of a
## needle one metre wide and high, radius].
func _needles_of(spire: Array, cloud_level: float) -> Array:
	var made := []
	var radius := float(spire[3])
	var foot := cloud_level - SUNK
	var first := _random.randi_range(0, SHAPES.size() - 1)
	if spire.size() > 5:
		first = SHAPES.find(spire[5])
	var turn := _random.randf() * TAU
	for n in 1 + int(spire[4]):
		var share := 1.0 if n == 0 else _random.randf_range(0.34, 0.66)
		# Spread around it, never two on the same side.
		var side := turn + TAU * (n + _random.randf_range(-0.3, 0.3)) / maxf(float(spire[4]), 1.0)
		var out := Vector2.from_angle(side) * radius * (0.0 if n == 0 else 1.25)
		var height := (float(spire[2]) - foot) * (1.0 if n == 0 else share + 0.18)
		var wide := radius * share
		var basis := Basis(Vector3.UP, _random.randf() * TAU).scaled_local(
			Vector3(wide, height, wide * _random.randf_range(0.8, 1.15))
		)
		var at := Vector3(float(spire[0]) + out.x, foot, float(spire[1]) + out.y)
		made.append([SHAPES[(first + n) % SHAPES.size()], Transform3D(basis, at), wide])
	return made


## Trees on the head and the shelves of a needle: the best places first.
func _plant(woods: Array, roots: Array, spot: Transform3D, count: int) -> void:
	for i in mini(count, roots.size()):
		var root: Array = roots[i]
		var fed := float(root[3])
		var tall := _random.randf_range(11.0, 19.0) * lerpf(0.55, 1.0, fed)
		var at := spot * Vector3(root[0], root[1], root[2]) - Vector3.UP * tall * 0.05
		if _fortress_at.distance_to(Vector2(at.x, at.z)) < FORTRESS_ROOM:
			continue
		# On bare ledges the young ones, on turf all the others.
		var kind := _random.randi_range(0, PORTRAITS - 1) if fed > 0.7 else [5, 1, 4][i % 3] as int
		var wide := tall * _random.randf_range(0.46, 0.58)
		var basis := Basis.from_scale(Vector3(wide, tall, wide))
		var about := Color(kind, _random.randi_range(0, 1), _random.randf(), fed)
		woods.append([Transform3D(basis, at), about])


func _add_woods(title: String, trees: Array) -> void:
	var card := QuadMesh.new()
	card.size = Vector2.ONE
	card.center_offset = Vector3(0.0, 0.5, 0.0)
	var many := _many(card, trees.size(), true)
	for i in trees.size():
		many.set_instance_transform(i, trees[i][0])
		many.set_instance_custom_data(i, trees[i][1])
	_show(title, many, _trees)


func _add_many(title: String, mesh: Mesh, spots: Array, paint: ShaderMaterial) -> void:
	if spots.is_empty() or mesh == null:
		return
	var many := _many(mesh, spots.size(), false)
	for i in spots.size():
		many.set_instance_transform(i, spots[i])
	_show(title, many, paint)


func _many(mesh: Mesh, count: int, custom: bool) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = custom
	many.mesh = mesh
	many.instance_count = count
	return many


func _show(title: String, many: MultiMesh, paint: ShaderMaterial) -> void:
	var node := MultiMeshInstance3D.new()
	node.name = title
	node.multimesh = many
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## Old bridges: whole spans, a little longer or shorter so that they end on the rock.
func _add_bridges(bridges: Array) -> void:
	var spots := []
	for bridge: Array in bridges:
		var from := Vector3(bridge[0], bridge[4], bridge[1])
		var along := Vector3(bridge[2], bridge[4], bridge[3]) - from
		var spans := maxi(roundi(along.length() / BRIDGE_SPAN), 1)
		var stretch := along.length() / spans / BRIDGE_SPAN
		var basis := Basis(Vector3.UP, atan2(-along.z, along.x)).scaled_local(
			Vector3(stretch, 1.0, 1.0) * BUILT_SCALE
		)
		for i in spans:
			spots.append(Transform3D(basis, from + along * i / spans))
	_add_many("Bridges", LandDressing.mesh_from_scene(DIR + "far_bridge.glb"), spots, _built)


func _add_fortress(spot: Array) -> void:
	if spot.size() < 4:
		return
	var basis := Basis(Vector3.UP, deg_to_rad(spot[3])).scaled_local(Vector3.ONE * BUILT_SCALE)
	var at := Transform3D(basis, Vector3(spot[0], spot[2], spot[1]))
	_add_many("Fortress", LandDressing.mesh_from_scene(DIR + "far_fortress.glb"), [at], _built)
