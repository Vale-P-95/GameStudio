class_name ContainerGlow
extends Node3D
## What makes a closed container stand out: gold light leaking round its lid, a small light on the
## ground, a glint on the metal seen from afar. Once opened it flares and goes out for good.
## Every number comes from container_look.json; the picture is drawn by container_glow.gdshader.

const SHADER := preload("res://assets/art/shaders/container_glow.gdshader")
## Points round the edge of the lid.
const STEPS := 36
## How far out of the lid the light stands (m), so that no strap covers it.
const CLEAR := 0.012
const LINE_HEIGHT := 0.05
## Share of the height of a lid taken as its edge, and of a bundle as its knot.
const LID_EDGE := Vector2(0.0, 0.3)
const KNOT := Vector2(0.62, 0.85)
## Room left round the picture for the card of the glint, which the shader opens (m).
const ROOM := 0.3
## Where the mesh keeps its box without that room.
const AROUND := &"around"
const RAYS := 0.0
const LINE := 1.0
const GLINT := 2.0

static var _material: ShaderMaterial
## One mesh for each model, whatever the number of its copies.
static var _shapes: Dictionary[String, ArrayMesh] = {}

var _picture: MeshInstance3D
var _light: OmniLight3D
var _light_energy := 0.0


## `lid` is the part of `model` (both not in the tree yet) that opens; `knot`: it is a bundle.
static func create(
	model_id: String, model: Node3D, lid: MeshInstance3D, knot: bool
) -> ContainerGlow:
	var node := ContainerGlow.new()
	node.name = "Glow"
	if not _shapes.has(model_id):
		_shapes[model_id] = _shape_of(model, lid, knot)
	node._picture = MeshInstance3D.new()
	node._picture.name = "Picture"
	node._picture.mesh = _shapes[model_id]
	node._picture.material_override = _paint()
	node._picture.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node._picture.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	node.add_child(node._picture)
	node._set_strength(float(ContainerLook.part("glow")["strength"]))
	node._add_light(node.around())
	return node


## A light with no container, to prepare its pipeline ahead of time.
static func sample() -> ContainerGlow:
	var lid := MeshInstance3D.new()
	lid.mesh = BoxMesh.new()
	var node := create("", lid, lid, false)
	lid.free()
	return node


func _ready() -> void:
	# The place decides the moment of the glint: always the same, and never that of a neighbour.
	var at := global_position
	_picture.set_instance_shader_parameter("phase", fposmod(at.x * 0.137 + at.z * 0.311, 1.0))


## The room its light takes, in the space of the container.
func around() -> AABB:
	return _picture.mesh.get_meta(AROUND)


## The lid lifts: the light swells and goes out. With `at_once` it is already out.
func release(at_once := false) -> void:
	if at_once or not is_inside_tree():
		_put_out()
		return
	var from := float(ContainerLook.part("glow")["strength"])
	var values := ContainerLook.part("opening")
	var peak := from
	if not GameSession.accessibility.reduce_flashing:
		peak *= float(values["flare"])
	var fade := create_tween().set_trans(Tween.TRANS_SINE)
	fade.tween_method(_set_strength, from, peak, float(values["flare_seconds"]))
	fade.tween_method(_set_strength, peak, 0.0, float(values["fade_seconds"]))
	fade.tween_callback(_put_out)


func _put_out() -> void:
	visible = false


func _set_strength(value: float) -> void:
	_picture.set_instance_shader_parameter("strength", value)
	if _light != null:
		_light.light_energy = _light_energy * value


func _add_light(around: AABB) -> void:
	var values := ContainerLook.part("light")
	_light_energy = float(values["energy"])
	if _light_energy <= 0.0:
		return
	_light = OmniLight3D.new()
	_light.light_color = Color(String(ContainerLook.part("glow")["colour"]))
	_light.light_energy = _light_energy
	_light.omni_range = float(values["range"])
	_light.light_specular = 0.3
	_light.shadow_enabled = false
	_light.distance_fade_enabled = true
	_light.distance_fade_length = float(values["seen_to"]) * 0.3
	_light.distance_fade_begin = float(values["seen_to"]) - _light.distance_fade_length
	_light.position = around.get_center() + Vector3(0.0, 0.12, around.size.z * 0.35)
	add_child(_light)


static func _paint() -> ShaderMaterial:
	if _material != null:
		return _material
	var glow := ContainerLook.part("glow")
	var glint := ContainerLook.part("glint")
	_material = ShaderMaterial.new()
	_material.shader = SHADER
	var values := {
		"colour": Color(String(glow["colour"])),
		"seam_energy": glow["seam_energy"],
		"ray_energy": glow["ray_energy"],
		"ray_in_front": glow["ray_in_front"],
		"cover": glow["cover"],
		"near": _pair(glow["near"]),
		"far_level": glow["far_level"],
		"seen_to": _pair(glow["seen_to"]),
		"glint_colour": Color(String(glint["colour"])),
		"glint_energy": glint["energy"],
		"glint_time": Vector2(glint["every_seconds"], glint["lasts_seconds"]),
		"glint_size": Vector2(glint["size"], glint["size_per_metre"]),
		"glint_from": _pair(glint["seen_from"]),
		"glint_to": _pair(glint["seen_to"]),
	}
	for key: String in values:
		_material.set_shader_parameter(key, values[key])
	return _material


static func _pair(values: Array) -> Vector2:
	return Vector2(values[0], values[1])


static func _shape_of(model: Node3D, lid: MeshInstance3D, knot: bool) -> ArrayMesh:
	var to_model := Transform3D.IDENTITY
	var step: Node = lid
	while step != null and step != model:
		to_model = (step as Node3D).transform * to_model
		step = step.get_parent()
	var box := to_model * lid.get_aabb()
	var share := KNOT if knot else LID_EDGE
	var low := box.position.y + box.size.y * share.x
	var ring := edge_of(lid.mesh, to_model, low, box.position.y + box.size.y * share.y)
	if ring.is_empty():
		ring = _ring_of(
			PackedVector2Array(
				[
					Vector2(box.position.x, box.position.z),
					Vector2(box.end.x, box.position.z),
					Vector2(box.end.x, box.end.z),
					Vector2(box.position.x, box.end.z),
				]
			)
		)
	var shine := Vector3(box.position.x + box.size.x * 0.8, box.end.y, box.end.z - box.size.z * 0.2)
	return _build(ring, low, shine)


## The outline seen from above of what `mesh` has between two heights, as STEPS points at even
## distances. Empty when there is nothing there.
static func edge_of(
	mesh: Mesh, to_model: Transform3D, low: float, high: float
) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i in mesh.get_surface_count():
		var corners: Variant = mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
		if corners == null:
			continue
		for corner: Vector3 in corners:
			var at := to_model * corner
			if at.y >= low and at.y <= high:
				points.append(Vector2(at.x, at.z))
	var hull := Geometry2D.convex_hull(points)
	return _ring_of(hull) if hull.size() > 3 else PackedVector2Array()


static func _ring_of(corners: PackedVector2Array) -> PackedVector2Array:
	var line := Curve2D.new()
	for corner in corners:
		line.add_point(corner)
	line.add_point(corners[0])
	var out := PackedVector2Array()
	for i in STEPS:
		out.append(line.sample_baked(line.get_baked_length() * i / STEPS))
	return out


static func _build(ring: PackedVector2Array, height: float, shine: Vector3) -> ArrayMesh:
	var glow := ContainerLook.part("glow")
	var reach := float(glow["ray_out"])
	var rise := float(glow["ray_up"])
	var middle := Vector2.ZERO
	for at in ring:
		middle += at / ring.size()
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	for i in ring.size():
		var next := (i + 1) % ring.size()
		var length := ring[i].distance_to(ring[next])
		var span := Vector2(along, along + length)
		var from := _out_of(ring, i, middle)
		var to := _out_of(ring, next, middle)
		var here := ring[i] + from * CLEAR
		var there := ring[next] + to * CLEAR
		var rays: Array[Vector3] = [
			Vector3(here.x, height, here.y),
			Vector3(there.x, height, there.y),
			Vector3(there.x + to.x * reach, height + rise, there.y + to.y * reach),
			Vector3(here.x + from.x * reach, height + rise, here.y + from.y * reach),
		]
		_quad(tool, rays, span, RAYS, [from, to])
		var half := LINE_HEIGHT * 0.5
		var line: Array[Vector3] = [
			Vector3(here.x, height - half, here.y),
			Vector3(there.x, height - half, there.y),
			Vector3(there.x, height + half, there.y),
			Vector3(here.x, height + half, here.y),
		]
		_quad(tool, line, span, LINE, [from, to])
		along += length
	var card: Array[Vector2] = [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]
	for corner: int in [0, 1, 2, 0, 2, 3]:
		tool.set_normal(Vector3.UP)
		tool.set_uv2(Vector2(GLINT, 0.0))
		tool.set_uv(card[corner])
		tool.add_vertex(shine)
	var mesh := tool.commit()
	mesh.set_meta(AROUND, mesh.get_aabb())
	mesh.custom_aabb = mesh.get_aabb().grow(ROOM)
	return mesh


## Direction that leaves the ring at point `i`, seen from above.
static func _out_of(ring: PackedVector2Array, i: int, middle: Vector2) -> Vector2:
	var before := ring[(i + ring.size() - 1) % ring.size()]
	var after := ring[(i + 1) % ring.size()]
	var out := (after - before).orthogonal().normalized()
	return out if out.dot(ring[i] - middle) >= 0.0 else -out


## `out`: the directions that leave the lid at its first and at its second end.
static func _quad(
	tool: SurfaceTool, at: Array[Vector3], span: Vector2, part: float, out: Array[Vector2]
) -> void:
	var across: Array[Vector2] = [
		Vector2(span.x, 0.0), Vector2(span.y, 0.0), Vector2(span.y, 1.0), Vector2(span.x, 1.0)
	]
	for corner: int in [0, 1, 2, 0, 2, 3]:
		var way := out[1 if corner in [1, 2] else 0]
		tool.set_normal(Vector3(way.x, 0.0, way.y))
		tool.set_uv2(Vector2(part, 0.0))
		tool.set_uv(across[corner])
		tool.add_vertex(at[corner])
