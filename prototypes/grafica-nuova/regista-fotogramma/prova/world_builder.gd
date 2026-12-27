# PROTOTYPE - NOT FOR PRODUCTION
## Mondo di prova a celle, solo forme e dati procedurali. Ogni cella si dichiara come lavori a
## passi (terreno e collisione con priorita' alta; erba, oggetti, creature dopo).
extends Node3D

const Job := preload("res://regista/frame_job.gd")

## Il terreno si calcola a strisce: un passo solo costava 11-13 ms e sforava ogni bilancio.
const TERRAIN_STRIPS := 4

## Lato di una cella (m).
@export var cell_size := 16.0
## Lati della griglia del terreno di una cella.
@export var grid := 20
## Fili d'erba (ciuffi) per blocco; una cella ne ha `grass_chunks`.
@export var tufts_per_chunk := 400
@export var grass_chunks := 4
## Oggetti (rocce e alberelli) per cella.
@export var props_per_cell := 10
## Una cella ogni N ha una creatura.
@export var creature_every := 4

var _noise := FastNoiseLite.new()
var _tuft: ArrayMesh
var _prop: PackedScene
var _creature: PackedScene


## Dati e nodi di una cella.
class Cell:
	var coords: Vector2i
	var root: Node3D
	var buffers: Array[PackedFloat32Array] = []
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var has_creature := false
	var ground_done := false
	var collision_done := false
	var grass_done := 0
	var props_done := 0
	var creature_done := false
	var jobs: Array = []


func _init() -> void:
	_noise.seed = 7
	_noise.frequency = 0.018


func _ready() -> void:
	_tuft = _make_tuft()
	_prop = _pack(_make_prop())
	_creature = _pack(_make_creature())


## Altezza del terreno di prova.
func height(x: float, z: float) -> float:
	return _noise.get_noise_2d(x, z) * 5.0


## Nuova cella vuota, gia' nell'albero.
func make_cell(coords: Vector2i) -> Cell:
	var cell := Cell.new()
	cell.coords = coords
	cell.root = Node3D.new()
	cell.root.position = Vector3(coords.x * cell_size, 0.0, coords.y * cell_size)
	cell.buffers.resize(grass_chunks)
	cell.has_creature = posmod(hash(coords), creature_every) == 0
	add_child(cell.root)
	return cell


## Centro della cella nel mondo.
func center(coords: Vector2i) -> Vector3:
	return Vector3((coords.x + 0.5) * cell_size, 0.0, (coords.y + 0.5) * cell_size)


## Oggetti che mancano ancora alla cella (0 = completa).
func missing(cell: Cell) -> int:
	var total := int(not cell.ground_done) + int(not cell.collision_done)
	total += grass_chunks - cell.grass_done + props_per_cell - cell.props_done
	return total + int(cell.has_creature and not cell.creature_done)


## I lavori che costruiscono la cella: [suolo (urgente), arredo].
func load_jobs(cell: Cell) -> Array:
	var ground := Job.new(&"suolo", 1)
	for strip in TERRAIN_STRIPS:
		ground.add_pure(&"terreno_dati", _terrain_data.bind(cell, strip), 3.0)
	ground.add_main(&"terreno_nodo", _terrain_node.bind(cell), 1.0)
	ground.add_main(&"collisione", _collision.bind(cell), 1.0)
	var decor := Job.new(&"arredo", 0)
	for i in grass_chunks:
		decor.add_pure(&"erba_dati", _grass_data.bind(cell, i), 2.0)
	for i in grass_chunks:
		decor.add_main(&"erba_nodo", _grass_node.bind(cell, i), 0.5)
	for i in props_per_cell:
		decor.add_main(&"oggetto", _add_prop.bind(cell, i), 0.3)
	if cell.has_creature:
		decor.add_main(&"creatura", _add_creature.bind(cell), 2.0)
	cell.jobs = [ground, decor]
	return cell.jobs


## Libera i nodi della cella a piccoli passi.
func unload_job(cell: Cell) -> Job:
	var job := Job.new(&"scarico", -1)
	cell.root.hide()
	var children := cell.root.get_children()
	for i in range(0, children.size(), 4):
		job.add_main(&"libera", _free_nodes.bind(children.slice(i, i + 4)), 0.2)
	job.add_main(&"libera", cell.root.free, 0.2)
	return job


func _free_nodes(nodes: Array) -> void:
	for node: Node in nodes:
		node.free()


func _terrain_data(cell: Cell, strip: int) -> void:
	var step := cell_size / grid
	var origin := Vector2(cell.coords) * cell_size
	for z in range(strip * grid / TERRAIN_STRIPS, (strip + 1) * grid / TERRAIN_STRIPS):
		for x in grid:
			for corner: Vector2i in [
				Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1),
				Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1),
			]:
				var p := Vector2(x + corner.x, z + corner.y) * step
				var w := origin + p
				var h := height(w.x, w.y)
				cell.verts.append(Vector3(p.x, h, p.y))
				var n := Vector3(height(w.x - 0.5, w.y) - height(w.x + 0.5, w.y), 1.0,
					height(w.x, w.y - 0.5) - height(w.x, w.y + 0.5))
				cell.normals.append(n.normalized())
				var t := _noise.get_noise_2d(w.x * 4.0, w.y * 4.0) * 0.5 + 0.5
				cell.colors.append(Color(0.30, 0.38, 0.16).lerp(Color(0.62, 0.52, 0.24), t))


func _terrain_node(cell: Cell) -> void:
	var mesh := ArrayMesh.new()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = cell.verts
	arrays[Mesh.ARRAY_NORMAL] = cell.normals
	arrays[Mesh.ARRAY_COLOR] = cell.colors
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.roughness = 1.0
	mesh.surface_set_material(0, paint)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	cell.root.add_child(node)
	cell.ground_done = true


func _collision(cell: Cell) -> void:
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(cell.verts)
	var collider := CollisionShape3D.new()
	collider.shape = shape
	var body := StaticBody3D.new()
	body.add_child(collider)
	cell.root.add_child(body)
	cell.collision_done = true


## Passo puro: 12 float per ciuffo (trasformazione 3x4), pronti per MultiMesh.buffer.
func _grass_data(cell: Cell, chunk: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cell.coords) + chunk
	var buffer := PackedFloat32Array()
	buffer.resize(tufts_per_chunk * 12)
	var origin := Vector2(cell.coords) * cell_size
	for i in tufts_per_chunk:
		var x := rng.randf() * cell_size
		var z := rng.randf() * cell_size
		var size := rng.randf_range(0.6, 1.3)
		var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * size)
		var y := height(origin.x + x, origin.y + z)
		var at := i * 12
		for row in 3:
			buffer[at + row * 4] = basis.x[row]
			buffer[at + row * 4 + 1] = basis.y[row]
			buffer[at + row * 4 + 2] = basis.z[row]
		buffer[at + 3] = x
		buffer[at + 7] = y
		buffer[at + 11] = z
	cell.buffers[chunk] = buffer


func _grass_node(cell: Cell, chunk: int) -> void:
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.mesh = _tuft
	multi.instance_count = tufts_per_chunk
	multi.buffer = cell.buffers[chunk]
	var node := MultiMeshInstance3D.new()
	node.multimesh = multi
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cell.root.add_child(node)
	cell.grass_done += 1


func _spot(cell: Cell, i: int) -> Vector3:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cell.coords) * 31 + i
	var p := Vector2(rng.randf(), rng.randf()) * cell_size
	var w := Vector2(cell.coords) * cell_size + p
	return Vector3(p.x, height(w.x, w.y), p.y)


func _add_prop(cell: Cell, i: int) -> void:
	var node := _prop.instantiate() as Node3D
	node.position = _spot(cell, i)
	node.scale = Vector3.ONE * (0.6 + 0.08 * (i % 7))
	cell.root.add_child(node)
	cell.props_done += 1


func _add_creature(cell: Cell) -> void:
	var node := _creature.instantiate() as Node3D
	node.position = _spot(cell, 99)
	cell.root.add_child(node)
	cell.creature_done = true


func _paint(color: Color) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = color
	paint.roughness = 0.9
	return paint


func _part(parent: Node3D, mesh: PrimitiveMesh, at: Vector3, color: Color) -> MeshInstance3D:
	mesh.material = _paint(color)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	parent.add_child(node)
	return node


func _make_prop() -> Node3D:
	var prop := Node3D.new()
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.15
	trunk.bottom_radius = 0.3
	trunk.height = 2.0
	_part(prop, trunk, Vector3(0, 1, 0), Color(0.35, 0.2, 0.14))
	var crown := SphereMesh.new()
	crown.radius = 1.1
	crown.height = 2.0
	crown.radial_segments = 10
	crown.rings = 5
	_part(prop, crown, Vector3(0, 2.6, 0), Color(0.22, 0.36, 0.22))
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var cylinder := CylinderShape3D.new()
	cylinder.radius = 0.3
	cylinder.height = 2.0
	shape.shape = cylinder
	shape.position.y = 1.0
	body.add_child(shape)
	prop.add_child(body)
	return prop


## Creatura finta: una catena di 30 parti con collisioni, come un rig con molti nodi.
func _make_creature() -> Node3D:
	var beast := Node3D.new()
	for i in 30:
		var ball := SphereMesh.new()
		ball.radius = 0.6 - i * 0.012
		ball.height = ball.radius * 2.0
		ball.radial_segments = 10
		ball.rings = 5
		var at := Vector3(sin(i * 0.5) * 0.8, 1.2 + sin(i * 0.3) * 0.5, i * 0.35)
		var part := _part(beast, ball, at, Color(0.75, 0.22, 0.14))
		var area := Area3D.new()
		var shape := CollisionShape3D.new()
		var sphere := SphereShape3D.new()
		sphere.radius = ball.radius
		shape.shape = sphere
		area.add_child(shape)
		part.add_child(area)
	return beast


func _make_tuft() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 5:
		var side := Vector3(0.05, 0, 0).rotated(Vector3.UP, i * 1.3)
		var lean := Vector3(0.18, 0.5, 0).rotated(Vector3.UP, i * 2.1)
		for v: Vector3 in [-side, side, lean]:
			st.set_normal(Vector3.UP)
			st.add_vertex(v)
	var mesh := st.commit()
	var paint := _paint(Color(0.55, 0.60, 0.22))
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0, paint)
	return mesh


func _pack(node: Node3D) -> PackedScene:
	_own(node, node)
	var scene := PackedScene.new()
	scene.pack(node)
	node.free()
	return scene


func _own(node: Node, owner_node: Node) -> void:
	for child in node.get_children():
		child.owner = owner_node
		_own(child, owner_node)
