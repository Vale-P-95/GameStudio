## The little land every prototype of the air is judged on: a valley with a stream bed, a wood on
## one side, a house with windows, a stone wall across the slope and three ridges far away.
## Nothing here belongs to a technique: a prototype adds its own nodes to what `build` returns.
class_name AriaValle
extends RefCounted

## Eye, point looked at, field of view, sun (height, heading in degrees).
const VIEWS := {
	"valle": [Vector3(-52, 27, 66), Vector3(2, 2, -20), 58.0, Vector2(24, 60)],
	"bosco": [Vector3(38, 14.4, 30), Vector3(40, 17.0, -16), 72.0, Vector2(32, 176)],
	"casa": [Vector3(-3.3, 3.8, 3.2), Vector3(2.2, 3.0, -2.6), 75.0, Vector2(36, 105)],
	"creste": [Vector3(0, 14, 85), Vector3(-10, 16, -200), 50.0, Vector2(18, 150)],
	"muro": [Vector3(-34, 9, 34), Vector3(-20, 1.5, 6), 62.0, Vector2(20, 100)],
}
## Side of the land around the origin (m).
const SIDE := 256.0
## The house: middle of the floor, inner size.
const HOUSE := Vector3(0.0, 0.0, 0.0)
const HOUSE_SIZE := Vector3(9.0, 4.5, 8.0)
## Wall across the slope: from, to, height over the ground.
const WALL := [Vector2(-40.0, 10.0), Vector2(-12.0, 4.0), 2.4]


## Height of the ground (m). The same formula in GLSL is `valle_height` in valle.glslinc.
static func height(x: float, z: float) -> float:
	var axis := 12.0 * sin(z * 0.022) - 14.0
	var across := x - axis
	var floor_drop := z * 0.018
	var side := 26.0 * (1.0 - exp(-across * across / 2600.0))
	var bumps := 1.1 * sin(x * 0.11 + 1.3) * sin(z * 0.09) + 0.5 * sin(x * 0.23) * cos(z * 0.19)
	var land := side + floor_drop + bumps * (1.0 - exp(-across * across / 300.0)) - 4.0
	# A flat shelf under the house.
	var near := Vector2(x, z).length()
	return lerpf(1.2, land, smoothstep(9.0, 20.0, near))


## Builds everything under `root`. Returns camera, sun, environment, world (WorldEnvironment).
static func build(root: Node, view := "valle") -> Dictionary:
	var ground := MeshInstance3D.new()
	ground.mesh = _ground()
	ground.material_override = _skin(Color(0.36, 0.42, 0.2))
	root.add_child(ground)
	_wood(root)
	_house(root)
	_wall(root)
	_ridges(root)
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var paint := ProceduralSkyMaterial.new()
	paint.sky_top_color = Color(0.3, 0.46, 0.72)
	paint.sky_horizon_color = Color(0.86, 0.78, 0.66)
	paint.ground_horizon_color = Color(0.86, 0.78, 0.66)
	paint.ground_bottom_color = Color(0.4, 0.4, 0.42)
	sky.sky_material = paint
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.55, 0.62, 0.85)
	env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 4.0
	var world := WorldEnvironment.new()
	world.environment = env
	world.compositor = Compositor.new()
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.87, 0.66)
	sun.light_energy = 1.7
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 160.0
	root.add_child(sun)
	var camera := Camera3D.new()
	camera.far = 900.0
	root.add_child(camera)
	camera.make_current()
	var out := {"camera": camera, "sun": sun, "environment": env, "world": world}
	look(out, view)
	return out


## Puts camera and sun of `land` on one of the VIEWS.
static func look(land: Dictionary, view: String) -> void:
	var spec: Array = VIEWS[view]
	var camera: Camera3D = land.camera
	camera.fov = spec[2]
	var eye: Vector3 = spec[0]
	var turned := Basis.looking_at((spec[1] as Vector3) - eye, Vector3.UP)
	camera.transform = Transform3D(turned, eye)
	var angle: Vector2 = spec[3]
	var up := deg_to_rad(angle.x)
	var turn := deg_to_rad(angle.y)
	var to_sun := Vector3(cos(up) * sin(turn), sin(up), cos(up) * cos(turn))
	(land.sun as DirectionalLight3D).basis = Basis.looking_at(-to_sun, Vector3.UP)


## Waits `frames` drawn frames, then writes the picture as a PNG.
static func shoot(root: Window, path: String, frames := 40) -> Image:
	for i in frames:
		await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	image.save_png(path)
	return image


## Top of what stops the heavy air on an (n x n) grid over `rect`: ground, wall and house.
## x = ground, y = top of the obstacle (equal to the ground where there is none).
static func obstacles(rect: Rect2, n: int) -> PackedVector2Array:
	var out := PackedVector2Array()
	out.resize(n * n)
	var a: Vector2 = WALL[0]
	var b: Vector2 = WALL[1]
	for j in n:
		for i in n:
			var p := rect.position + rect.size * (Vector2(i, j) + Vector2(0.5, 0.5)) / n
			var ground := height(p.x, p.y)
			var top := ground
			if p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)) < 0.5:
				top += WALL[2]
			if absf(p.x) < HOUSE_SIZE.x * 0.5 + 0.3 and absf(p.y) < HOUSE_SIZE.z * 0.5 + 0.3:
				top += HOUSE_SIZE.y + 2.5
			out[j * n + i] = Vector2(ground, top)
	return out


static func _skin(colour: Color) -> StandardMaterial3D:
	var skin := StandardMaterial3D.new()
	skin.albedo_color = colour
	skin.roughness = 0.95
	return skin


static func _ground() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 160
	var step := SIDE * 1.5 / n
	for j in n + 1:
		for i in n + 1:
			var x := (i - n * 0.5) * step
			var z := (j - n * 0.5) * step
			tool.add_vertex(Vector3(x, height(x, z), z))
	for j in n:
		for i in n:
			var k := j * (n + 1) + i
			for one: int in [k, k + 1, k + n + 1, k + 1, k + n + 2, k + n + 1]:
				tool.add_index(one)
	tool.generate_normals()
	return tool.commit()


static func _wood(root: Node) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var places: Array[Transform3D] = []
	while places.size() < 150:
		var x := rng.randf_range(14.0, 105.0)
		var z := rng.randf_range(-90.0, 45.0)
		if Vector2(x, z).distance_to(Vector2(38, 30)) < 4.0 or Vector2(x, z).length() < 38.0:
			continue
		var size := rng.randf_range(0.8, 1.35)
		var turn := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * size)
		places.append(Transform3D(turn, Vector3(x, height(x, z) - 0.3, z)))
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.16
	trunk.bottom_radius = 0.42
	trunk.height = 13.0
	trunk.radial_segments = 8
	_many(root, trunk, _skin(Color(0.27, 0.19, 0.13)), places, Vector3(0, 6.5, 0))
	# Crowns: many small tilted leaves with holes between them, so the sun breaks into shafts.
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 230:
		var up := rng.randf()
		var wide := lerpf(3.6, 0.5, up) * sqrt(rng.randf())
		var turn := rng.randf() * TAU
		var at := Vector3(cos(turn) * wide, 6.0 + up * 8.5, sin(turn) * wide)
		var face := Basis.from_euler(Vector3(rng.randf_range(-0.8, 0.8), rng.randf() * TAU, 0.0))
		var half := rng.randf_range(0.3, 0.6)
		var corner: Array[Vector3] = []
		for sign_pair: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			corner.append(at + face * Vector3(sign_pair.x * half, 0.0, sign_pair.y * half))
		for one: int in [0, 1, 2, 0, 2, 3]:
			tool.set_normal(face.y)
			tool.add_vertex(corner[one])
	var leaf := _skin(Color(0.2, 0.33, 0.14))
	leaf.cull_mode = BaseMaterial3D.CULL_DISABLED
	_many(root, tool.commit(), leaf, places, Vector3.ZERO)


static func _many(
	root: Node, mesh: Mesh, skin: Material, places: Array[Transform3D], lift: Vector3
) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = mesh
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform(i, places[i].translated_local(lift))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = skin
	root.add_child(node)


## A room with two windows toward +X and one toward +Z, a roof and a door hole toward -Z.
static func _house(root: Node) -> void:
	var base := height(0.0, 0.0)
	var s := HOUSE_SIZE
	var wall := _skin(Color(0.62, 0.52, 0.4))
	var t := 0.3
	_box(root, Vector3(0, base - 0.1, 0), Vector3(s.x, 0.3, s.z), _skin(Color(0.35, 0.24, 0.16)))
	_box(root, Vector3(0, base + s.y, 0), Vector3(s.x + 1.4, 0.3, s.z + 1.4), wall)
	_box(root, Vector3(-s.x / 2, base + s.y / 2, 0), Vector3(t, s.y, s.z), wall)
	for side: float in [-1.0, 1.0]:
		var hole := 1.3 if side > 0.0 else 1.1
		var width := (s.x - hole) / 2.0
		var z := side * s.z / 2.0
		var x := (hole + width) / 2.0
		_box(root, Vector3(-x, base + s.y / 2, z), Vector3(width, s.y, t), wall)
		_box(root, Vector3(x, base + s.y / 2, z), Vector3(width, s.y, t), wall)
		_box(root, Vector3(0, base + s.y - 0.7, z), Vector3(hole, 1.4, t), wall)
		if side > 0.0:
			_box(root, Vector3(0, base + 0.6, z), Vector3(hole, 1.2, t), wall)
	# Toward +X: three pillars, a sill and a lintel leave two windows of 1.4 x 1.9 m.
	for z: float in [-3.1, 0.0, 3.1]:
		_box(root, Vector3(s.x / 2, base + s.y / 2, z), Vector3(t, s.y, 1.7), wall)
	_box(root, Vector3(s.x / 2, base + 0.6, 0), Vector3(t, 1.2, s.z), wall)
	_box(root, Vector3(s.x / 2, base + s.y - 0.7, 0), Vector3(t, 1.4, s.z), wall)
	_box(root, Vector3(0.6, base + 0.5, -1.0), Vector3(1.8, 0.9, 1.0), _skin(Color(0.4, 0.27, 0.17)))


static func _wall(root: Node) -> void:
	var a: Vector2 = WALL[0]
	var b: Vector2 = WALL[1]
	var skin := _skin(Color(0.5, 0.48, 0.45))
	var steps := 24
	for i in steps:
		var p := a.lerp(b, (i + 0.5) / steps)
		var one := _box(root, Vector3.ZERO, Vector3(a.distance_to(b) / steps + 0.1, WALL[2] + 2.0, 0.6), skin)
		one.position = Vector3(p.x, height(p.x, p.y) + WALL[2] / 2.0 - 1.0, p.y)
		one.rotation.y = -(b - a).angle()


static func _ridges(root: Node) -> void:
	for layer in 3:
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		var z := -230.0 - layer * 130.0
		for i in 121:
			var x := (i - 60) * 9.0
			var top := 34.0 + layer * 24.0 + 15.0 * sin(x * 0.013 + layer * 2.1) + 7.0 * sin(x * 0.041 + layer)
			tool.set_normal(Vector3(0, 0.6, 0.8))
			tool.add_vertex(Vector3(x, -30.0, z + 40.0))
			tool.set_normal(Vector3(0, 0.6, 0.8))
			tool.add_vertex(Vector3(x, top, z))
		var skin := _skin(Color(0.3, 0.36, 0.22))
		skin.cull_mode = BaseMaterial3D.CULL_DISABLED
		var one := MeshInstance3D.new()
		one.mesh = tool.commit()
		one.material_override = skin
		root.add_child(one)


static func _box(root: Node, at: Vector3, size: Vector3, skin: Material) -> MeshInstance3D:
	var one := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	one.mesh = mesh
	one.material_override = skin
	one.position = at
	root.add_child(one)
	return one
