## Trees put beside the pines of the harbour to be judged, with trunks that stop who walks.
## They live in a scene of their own (narrows_porto_alberi.tscn): the harbour is not touched until
## one of them is chosen.
class_name TrialTrees
extends ShorePlants

const LEAF_MATERIAL := "chioma_porto"
## Above this height (m) the wood no longer follows the ground.
const STIFF_FROM := 1.5
## Corner (px) and side of the drawing of one fallen leaf of each kind in chiome_alberi_colore.webp.
const FALLEN: Dictionary[String, Vector2] = {
	"corbezzolo": Vector2(2816, 1792), "leccio": Vector2(2944, 1792), "gomena": Vector2(2816, 1920)
}
const FALLEN_SIDE := 128.0
const SHEET := Vector2(4096, 2048)

## How thick the trunk of each kind is at the knee (m), for each metre of its scale.
@export var trunk_radius: Dictionary[String, float] = {}
@export var trunk_height := 2.6
## The ground around each tree, in the order of the planting.
@export var feet: TreeFeet
@export var earth_material: Material
## Fallen leaves around each trunk, and how far they are drawn (m).
@export var fallen := 260
@export var fallen_until := 24.0
@export var earth_until := 90.0
## Plants of the harbour that make room for the trunks, and how much (m).
@export var makes_room: ShorePlants
@export var room := 0.95


func _enter_tree() -> void:
	# Before anything is planted: _ready of the harbour comes after every _enter_tree.
	if makes_room == null:
		return
	for place in planting.places:
		var plot := PackedVector2Array()
		for i in 10:
			var corner := Vector2.from_angle(TAU * i / 10.0) * room
			plot.append(Vector2(place.origin.x, place.origin.z) + corner)
		makes_room.clearings.append(plot)


func _ready() -> void:
	super()
	if feet != null:
		_root_in_ground()
	_stop_walkers()


## The mesh with its roots laid on the ground of tree `i`: the foot follows it, the crown does not.
func rooted(mesh: Mesh, i: int) -> ArrayMesh:
	var place := planting.places[i]
	var size := place.basis.get_scale().y
	var laid := ArrayMesh.new()
	for s in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(s)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for v in points.size():
			var up := points[v].y * size
			if up < STIFF_FROM:
				var spot := place.basis * points[v]
				var rise := feet.height(feet.ground[i], Vector2(spot.x, spot.z))
				points[v].y += rise * (1.0 - smoothstep(0.35, STIFF_FROM, up)) / size
		arrays[Mesh.ARRAY_VERTEX] = points
		laid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		laid.surface_set_material(s, mesh.surface_get_material(s))
	return laid


func _root_in_ground() -> void:
	var done: Dictionary[Array, ArrayMesh] = {}
	for drawn: MeshInstance3D in find_children("*", "MeshInstance3D", false, false):
		var i := planting.places.find(drawn.transform)
		var key := [i, drawn.mesh]
		if not done.has(key):
			done[key] = rooted(drawn.mesh, i)
		drawn.mesh = done[key]
	for i in planting.places.size():
		_lay(feet.earth_mesh(i), i, earth_until).material_override = earth_material
		var leaves := _lay(_fallen_mesh(i), i, fallen_until)
		leaves.material_override = load(TideCorner.MATERIALS % LEAF_MATERIAL) as Material


func _lay(mesh: Mesh, i: int, reach: float) -> MeshInstance3D:
	var laid := MeshInstance3D.new()
	laid.mesh = mesh
	laid.position = planting.places[i].origin
	laid.visibility_range_end = reach
	laid.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(laid)
	return laid


## Dry leaves lying on the earth, thicker near the trunk and in the hollows between the roots.
func _fallen_mesh(i: int) -> ArrayMesh:
	var dice := RandomNumberGenerator.new()
	dice.seed = 400 + i
	var corner := FALLEN[planting.kinds[i]] / SHEET
	var side := Vector2.ONE * FALLEN_SIDE / SHEET
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for n in fallen:
		var reach := 0.45 + 2.0 * pow(dice.randf(), 1.3)
		var spot := Vector2.from_angle(dice.randf() * TAU) * reach
		var foot := Vector3(spot.x, feet.height(feet.earth[i], spot) + 0.012, spot.y)
		var tilt := Vector3(dice.randfn(0.0, 0.22), 1.0, dice.randfn(0.0, 0.22)).normalized()
		var along := tilt.cross(Vector3.RIGHT.rotated(Vector3.UP, dice.randf() * TAU)).normalized()
		var across := along.cross(tilt) * dice.randf_range(0.035, 0.055)
		along *= dice.randf_range(0.04, 0.06)
		var tone := Color(dice.randf_range(0.2, 0.42), 0.0, dice.randf_range(0.35, 1.0), 1.0)
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			tool.set_color(tone)
			tool.set_normal(tilt)
			tool.set_uv(corner + side * c)
			tool.add_vertex(foot + across * (c.x * 2.0 - 1.0) + along * (c.y * 2.0 - 1.0))
		for c: int in [0, 1, 2, 0, 2, 3]:
			tool.add_index(n * 4 + c)
	tool.generate_tangents()
	return tool.commit()


func _stop_walkers() -> void:
	var body := StaticBody3D.new()
	body.name = "Trunks"
	body.collision_mask = 0
	add_child(body)
	for i in planting.kinds.size():
		var trunk := CylinderShape3D.new()
		var place := planting.places[i]
		trunk.radius = trunk_radius.get(planting.kinds[i], 0.3) * place.basis.get_scale().x
		trunk.height = trunk_height
		var solid := CollisionShape3D.new()
		solid.shape = trunk
		solid.position = place.origin + Vector3.UP * trunk_height * 0.5
		body.add_child(solid)
