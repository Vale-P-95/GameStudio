# PROTOTYPE - NOT FOR PRODUCTION
## The test place: a wood's edge with a beaten path, hollows, trunks, boulders and a dry wall.
## Heights and masks are what the game would bake from its own land (see README).
class_name LuogoProva
extends Node3D

const SIDE := 512
const TEXEL := 0.125
const CORNER := Vector2(-32, -32)
const FREE_METRES := 2.0
const TRUNKS: Array[Vector3] = [ # x, z, radius
	Vector3(-3.4, -4.2, 0.30), Vector3(4.6, -6.8, 0.36), Vector3(-6.8, -10.5, 0.33), Vector3(6.9, -14.0, 0.30),
	Vector3(-4.2, -17.5, 0.38), Vector3(-10.5, -4.0, 0.34), Vector3(10.5, -9.0, 0.32), Vector3(-12.0, -15.0, 0.30),
	Vector3(3.8, -21.5, 0.34), Vector3(12.5, -19.0, 0.36), Vector3(-9.0, -23.0, 0.33), Vector3(-7.0, 4.5, 0.34),
]
const BOULDERS: Array[Vector3] = [Vector3(2.7, -3.1, 0.42), Vector3(3.5, -3.7, 0.24), Vector3(-2.7, -9.5, 0.50), Vector3(5.6, 1.6, 0.55)]
const WALL_FROM := Vector2(3.4, -9.4)
const WALL_TO := Vector2(6.3, -1.6)
const WALL_HALF := 0.24

var height := Image.create_empty(SIDE, SIDE, false, Image.FORMAT_RF)
var mask := Image.create_empty(SIDE, SIDE, false, Image.FORMAT_RGBA8)
var ground: ShaderMaterial

var _noise := FastNoiseLite.new()


## Centre line of the path.
static func path_x(z: float) -> float:
	return 1.1 * sin(z * 0.17 + 0.4) - 0.5


func _init() -> void:
	_noise.seed = 11
	_noise.frequency = 1.0
	_noise.fractal_type = FastNoiseLite.FRACTAL_NONE
	_bake()


func _ready() -> void:
	_add_ground()
	_add_trunks()
	_add_stones()


## Height of the drawn ground (m).
func at(p: Vector2) -> float:
	var spot := (p - CORNER) / TEXEL
	var i := Vector2i(spot.floor())
	var f := spot - Vector2(i)
	var a := height.get_pixelv(i).r
	var d := height.get_pixelv(i + Vector2i.ONE).r
	if f.x > f.y:
		var b := height.get_pixel(i.x + 1, i.y).r
		return a + f.x * (b - a) + f.y * (d - b)
	var c := height.get_pixel(i.x, i.y + 1).r
	return a + f.y * (c - a) + f.x * (d - c)


static func _wall_distance(p: Vector2) -> float:
	var on := Geometry2D.get_closest_point_to_segment(p, WALL_FROM, WALL_TO)
	return p.distance_to(on) - WALL_HALF


func _bake() -> void:
	for y in SIDE:
		for x in SIDE:
			var p := CORNER + Vector2(x, y) * TEXEL
			var off := absf(p.x - path_x(p.y) + 0.12 * _noise.get_noise_2d(p.y * 1.3, 7.0))
			var path := 1.0 - smoothstep(0.75, 1.35, off + 0.22 * _noise.get_noise_2d(p.x * 1.5, p.y * 1.5))
			var h := 0.55 * _noise.get_noise_2d(p.x * 0.09, p.y * 0.09)
			var rough := 1.0 - 0.75 * path
			h += 0.13 * _noise.get_noise_2d(p.x * 0.55, p.y * 0.55) * rough
			h += 0.045 * _noise.get_noise_2d(p.x * 1.7 + 31.0, p.y * 1.7) * rough
			h += 0.014 * _noise.get_noise_2d(p.x * 4.3, p.y * 4.3 + 17.0)
			# Two ruts and a raised border.
			h -= 0.05 * path + 0.035 * exp(-pow((off - 0.42) * 6.5, 2.0))
			h += 0.05 * exp(-pow((off - 1.35) * 2.6, 2.0))
			var edge := maxf(absf(p.x) - 17.0, maxf(-p.y - 23.0, p.y - 17.0))
			h += 0.035 * pow(maxf(edge, 0.0), 1.9)
			var cover := 0.0
			var free := _wall_distance(p)
			for trunk in TRUNKS:
				var far := p.distance_to(Vector2(trunk.x, trunk.y))
				free = minf(free, far - trunk.z * 1.25)
				cover = maxf(cover, 1.0 - smoothstep(1.2, 4.6, far + 0.8 * _noise.get_noise_2d(p.x * 0.8, p.y * 0.8 + 50.0)))
				h += 0.10 * exp(-pow(far / (trunk.z * 2.8), 2.0))
			for rock in BOULDERS:
				free = minf(free, p.distance_to(Vector2(rock.x, rock.y)) - rock.z * 0.82)
			var grass := smoothstep(-0.05, 0.25, _noise.get_noise_2d(p.x * 0.28 + 9.0, p.y * 0.28)) * (1.0 - path) * (1.0 - 0.75 * cover)
			height.set_pixel(x, y, Color(h, 0, 0))
			mask.set_pixel(x, y, Color(path, grass, cover, clampf(free / FREE_METRES, 0.0, 1.0)))


func _add_ground() -> void:
	var places := PackedVector3Array()
	var normals := PackedVector3Array()
	places.resize(SIDE * SIDE)
	normals.resize(SIDE * SIDE)
	var data := height.get_data().to_float32_array()
	for y in SIDE:
		for x in SIDE:
			var i := y * SIDE + x
			places[i] = Vector3(CORNER.x + x * TEXEL, data[i], CORNER.y + y * TEXEL)
			var dx := data[y * SIDE + mini(x + 1, SIDE - 1)] - data[y * SIDE + maxi(x - 1, 0)]
			var dz := data[mini(y + 1, SIDE - 1) * SIDE + x] - data[maxi(y - 1, 0) * SIDE + x]
			normals[i] = Vector3(-dx, 2.0 * TEXEL, -dz).normalized()
	var list := PackedInt32Array()
	list.resize((SIDE - 1) * (SIDE - 1) * 6)
	var k := 0
	for y in SIDE - 1:
		for x in SIDE - 1:
			var a := y * SIDE + x
			# The same diagonal as `ground()` in comune.glslinc.
			for v: int in [a, a + 1, a + SIDE + 1, a, a + SIDE + 1, a + SIDE]:
				list[k] = v
				k += 1
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = places
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = list
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	ground = ShaderMaterial.new()
	ground.shader = load("res://scena/terreno.gdshader")
	ground.set_shader_parameter(&"land", Vector3(CORNER.x - TEXEL * 0.5, CORNER.y - TEXEL * 0.5, 1.0 / (SIDE * TEXEL)))
	ground.set_shader_parameter(&"mask_map", ImageTexture.create_from_image(mask))
	mesh.surface_set_material(0, ground)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	add_child(node)


func _add_trunks() -> void:
	var wood := ShaderMaterial.new()
	wood.shader = load("res://scena/legno.gdshader")
	var crowns: Array[Transform3D] = []
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	for number in TRUNKS.size():
		var trunk := TRUNKS[number]
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var around := 72
		var up := 40
		for i in up + 1:
			var t := pow(float(i) / up, 2.2)
			var y := t * 15.0 - 0.25
			for j in around + 1:
				var turn := TAU * j / around
				var roots := pow(maxf(0.0, cos(turn * 2.5 + number * 1.3 + 0.4 * sin(turn))), 2.0)
				var flare := exp(-maxf(y + 0.1, 0.0) * 3.4) * (0.22 + 0.75 * roots)
				var ribs := sin(turn * 17.0 + sin(y * 2.3 + turn * 2.0) * 1.3 + number) * 0.5 + 0.5
				ribs *= 0.75 + 0.25 * sin(y * 9.0 + turn * 8.0)
				var radius := trunk.z * (0.78 - 0.022 * y + flare + 0.10 * ribs)
				tool.set_color(Color(ribs, 0, 0))
				tool.add_vertex(Vector3(cos(turn) * radius, y, sin(turn) * radius))
		for i in up:
			for j in around:
				var a := i * (around + 1) + j
				for v: int in [a, a + 1, a + around + 2, a, a + around + 2, a + around + 1]:
					tool.add_index(v)
		tool.generate_normals()
		tool.set_material(wood)
		var node := MeshInstance3D.new()
		node.mesh = tool.commit()
		node.position = Vector3(trunk.x, at(Vector2(trunk.x, trunk.y)), trunk.y)
		add_child(node)
		# A crown that only casts shadow: dappled light on the ground.
		for i in 1000:
			var way := Vector3(dice.randfn(), dice.randfn() * 0.5, dice.randfn()).limit_length(2.2) * 1.8
			crowns.append(Transform3D(Basis.from_euler(Vector3(dice.randf() * 3.0, dice.randf() * 6.0, 0)).scaled(Vector3.ONE * dice.randf_range(0.08, 0.26)), node.position + Vector3(0, 9.0, 0) + way))
	var card := QuadMesh.new()
	var both := StandardMaterial3D.new()
	both.cull_mode = BaseMaterial3D.CULL_DISABLED
	card.material = both
	_scatter(card, crowns, null, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)


# Boulders and wall borrow the shapes of the small stones, larger.
func _add_stones() -> void:
	var made := FormeMinute.crea(FormeMinute.Famiglia.SASSI)
	var paint := ShaderMaterial.new()
	paint.shader = load("res://forme/sassi.gdshader")
	paint.set_shader_parameter(&"shapes", made.shapes)
	paint.set_shader_parameter(&"newest", 100000)
	var dice := RandomNumberGenerator.new()
	dice.seed = 21
	var places: Array[Transform3D] = []
	for rock in BOULDERS:
		var foot := Vector2(rock.x, rock.y)
		places.append(Transform3D(Basis(Vector3.UP, dice.randf() * TAU).scaled(Vector3.ONE * rock.z * 2.0), Vector3(rock.x, at(foot) - 0.05, rock.y)))
	var way := (WALL_TO - WALL_FROM).normalized()
	var long := WALL_FROM.distance_to(WALL_TO)
	for row in 4:
		for face in 3:
			var along := dice.randf() * 0.2
			while along < long:
				var wide := dice.randf_range(0.26, 0.46)
				var p := WALL_FROM + way * (along + wide * 0.5) + way.orthogonal() * (face - 1) * 0.16
				var turn := Basis(Vector3.UP, -way.angle() + dice.randf_range(-0.25, 0.25))
				var size := Vector3(wide * 1.25, 0.40, 0.42)
				places.append(Transform3D(turn.scaled_local(size), Vector3(p.x, at(p) - 0.03 + row * 0.155, p.y)))
				along += wide * 0.86
	var custom := PackedColorArray()
	for i in places.size():
		custom.append(Color(dice.randi_range(0, 9), 0, dice.randf(), 1))
	_scatter(made.meshes[0], places, paint, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, custom)


func _scatter(mesh: Mesh, places: Array[Transform3D], paint: Material, shadow: GeometryInstance3D.ShadowCastingSetting, custom := PackedColorArray()) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = not custom.is_empty()
	many.mesh = mesh
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform(i, places[i])
		if many.use_custom_data:
			many.set_instance_custom_data(i, custom[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = paint
	node.cast_shadow = shadow
	node.custom_aabb = AABB(Vector3(-32, -5, -32), Vector3(64, 25, 64))
	add_child(node)
