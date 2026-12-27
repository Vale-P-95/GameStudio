## What the leshy leaves in his ring, one thing after the other (design/mechanics/
## incontro-leshy.md): crumbs and salt on the old stump, grass pressed by somebody who throws no
## shadow, a coat hung inside out, moss torn from the bark. Whoever looks at one closely writes it
## in the Bestiary.
class_name LeshyClues
extends Node3D

## Wren understood what clue `key` is.
signal read(key: StringName)

## In the order they appear: the note of the Bestiary, where [x, z], the model, and the dead
## trunk it hangs on. The stump is there from the start.
const CLUES: Array[Dictionary] = [
	{"key": &"old_offering_stump", "at": Vector2(-190.0, 250.0)},
	{"key": &"no_shadow_mark", "at": Vector2(-295.0, 250.0), "model": "leshy_pressed_grass"},
	{
		"key": &"coat_on_branch",
		"at": Vector2(-131.0, 330.0),
		"model": "leshy_coat_inside_out",
		"trunk": true
	},
	{
		"key": &"moss_on_bark",
		"at": Vector2(-243.0, 316.0),
		"model": "leshy_torn_moss",
		"trunk": true
	},
]
const MODELS := "res://assets/art/3d/environments/cedar_deep/"
const TRUNK := "cedar_deep_dead_snag"
const TRUNK_RADIUS := 1.15
const TRUNK_ENDS: Array[float] = [22.0, 55.0, 220.0]
const CATALOG := "res://src/resources/bestiary/cedar_deep_catalog.tres"
## How near Wren stands to read a clue (m; the trunks are thick), and for how long (s).
const NEAR := 4.2
const LOOK_TIME := 0.8
## Half the angle, in radians, of what is before the eyes.
const BEFORE_EYES := 0.6
## A clue never comes out of nothing under Wren's eyes: this far (m), or behind their back.
const UNSEEN := 26.0
const VISIBLE_TO := 70.0
## The light that falls on the pressed grass, through the only gap of the crowns: how it leans
## until follow_sun() gives it the sun of the land.
const SUNBEAM := Vector3(0.35, -1.0, 0.2)
const SUNBEAM_HEIGHT := 30.0
const SUNBEAM_COLOR := Color(1.0, 0.82, 0.48)
const LOD_NAMES: Array[String] = ["", "_LOD1", "_LOD2"]

## How many are out, in the order of CLUES.
var shown := 0

var _things: Array[Node3D] = []
var _looked := 0.0
var _catalog: BestiaryCatalog
var _sunbeam: LightShafts


## Discs of ground kept free of trees and tall grass: x, z, radius.
static func footprints() -> Array:
	var discs := []
	for clue in CLUES:
		discs.append([clue["at"].x, clue["at"].y, 4.0])
	return discs


## Builds everything on the ground given by `ground` (Callable(x, z) -> height), turned to `from`
## (x, z), where Wren comes from.
static func create(ground: Callable, from: Vector2) -> LeshyClues:
	var clues := LeshyClues.new()
	clues.name = "LeshyClues"
	for clue in CLUES:
		var place := Node3D.new()
		var at: Vector2 = clue["at"]
		var look := from - at
		place.name = String(clue["key"]).to_pascal_case()
		place.position = Vector3(at.x, float(ground.call(at.x, at.y)), at.y)
		place.rotation.y = atan2(look.x, look.y)
		if clue.has("trunk"):
			place.add_child(_trunk())
		var thing: Node3D = _model(clue["model"]) if clue.has("model") else Node3D.new()
		thing.visible = not clue.has("model")
		if clue["key"] == &"no_shadow_mark":
			_lay_on_slope(thing, place, ground)
			# Pressed in full sun: whoever lay here should have thrown a shadow.
			clues._sunbeam = StorybookAtmosphere.build_light_shafts(
				thing, PackedVector3Array([Vector3.ZERO]), SUNBEAM, SUNBEAM_HEIGHT, SUNBEAM_COLOR
			)
		place.add_child(thing)
		clues._things.append(thing)
		clues.add_child(place)
	clues._catalog = load(CATALOG)
	return clues


## The sunbeam leans with the sun of the land from now on.
func follow_sun(sun: DirectionalLight3D) -> void:
	_sunbeam.sun = sun


## True once Wren has read clue number `index`.
static func is_read(index: int, book: Bestiary) -> bool:
	return book.has_note(CLUES[index]["key"])


## The first clue out that Wren has not read, or -1.
func pending() -> int:
	for i in shown:
		if not is_read(i, GameSession.bestiary):
			return i
	return -1


## Brings out the clues up to number `count`: at once, or as soon as nobody sees it happen.
func show_up_to(count: int, at_once := false) -> void:
	shown = clampi(count, 0, CLUES.size())
	for i in _things.size():
		if i >= shown or at_once:
			_things[i].visible = i < shown


## Call it every frame with where Wren is and where they look.
func watch(delta: float, wren: Vector3, looks: Vector3) -> void:
	for i in shown:
		if not _things[i].visible and _is_unseen(_things[i].global_position, wren, looks):
			_things[i].visible = true
	var next := _before(wren, looks)
	_looked = _looked + delta if next >= 0 else 0.0
	if _looked >= LOOK_TIME:
		_looked = 0.0
		_read(next)


func _read(index: int) -> void:
	var key: StringName = CLUES[index]["key"]
	BestiaryDiscovery.route_completed(
		GameSession.bestiary, _catalog, DiscoveryRoute.Kind.OBSERVE, key
	)
	read.emit(key)


## The clue out, not read yet, that is close and before Wren's eyes, or -1.
func _before(wren: Vector3, looks: Vector3) -> int:
	for i in shown:
		if not _things[i].visible or is_read(i, GameSession.bestiary):
			continue
		var to := _things[i].global_position - wren
		to.y = 0.0
		if to.length() < 0.8:
			return i
		if to.length() < NEAR and _angle(to, looks) < BEFORE_EYES:
			return i
	return -1


static func _is_unseen(at: Vector3, wren: Vector3, looks: Vector3) -> bool:
	var to := at - wren
	return to.length() > UNSEEN or _angle(to, looks) > PI * 0.5


static func _angle(to: Vector3, looks: Vector3) -> float:
	return absf(Vector2(to.x, to.z).angle_to(Vector2(looks.x, looks.z)))


static func _model(model: String) -> Node3D:
	var thing := (
		(load("%sleshy_clues/%s.glb" % [MODELS, model]) as PackedScene).instantiate() as Node3D
	)
	for node in thing.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		mesh.visibility_range_end = VISIBLE_TO
		mesh.visibility_range_end_margin = 8.0
		mesh.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		paint(mesh)
	return thing


## Moss, grass and bread carry their colours on the vertices: the import leaves them white.
static func paint(mesh: MeshInstance3D) -> void:
	var shape := mesh.mesh as ArrayMesh
	for surface in shape.get_surface_count():
		var material := shape.surface_get_material(surface) as BaseMaterial3D
		var has_colors := (shape.surface_get_format(surface) & Mesh.ARRAY_FORMAT_COLOR) != 0
		if material != null and material.albedo_texture == null and has_colors:
			material.vertex_color_use_as_albedo = true


## Tips the pressed grass with the ground, or half of it would sink in the slope.
static func _lay_on_slope(thing: Node3D, place: Node3D, ground: Callable) -> void:
	var step := 1.2
	var at := place.position
	var dx := float(ground.call(at.x + step, at.z)) - float(ground.call(at.x - step, at.z))
	var dz := float(ground.call(at.x, at.z + step)) - float(ground.call(at.x, at.z - step))
	var up := Vector3(-dx, step * 2.0, -dz).normalized()
	var local := place.basis.inverse() * up
	thing.basis = Basis(Quaternion(Vector3.UP, local))


static func _trunk() -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "DeadTrunk"
	body.collision_layer = StillmereWorld.LAYER_WORLD
	body.add_to_group(&"leshy_clue_trunk")
	var begin := 0.0
	var parts: Array = []
	for level in LOD_NAMES.size():
		var path := "%s%s/%s%s.glb" % [MODELS, TRUNK, TRUNK, LOD_NAMES[level]]
		var model := (load(path) as PackedScene).instantiate() as Node3D
		for node in model.find_children("*", "MeshInstance3D", true, false):
			var mesh := node as MeshInstance3D
			mesh.visibility_range_begin = begin
			mesh.visibility_range_end = TRUNK_ENDS[level]
			parts.append(mesh)
		begin = TRUNK_ENDS[level]
		body.add_child(model)
	LodBounds.share(body, parts)
	var shape := CylinderShape3D.new()
	shape.radius = TRUNK_RADIUS
	shape.height = 6.0
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = 3.0
	body.add_child(collider)
	return body
