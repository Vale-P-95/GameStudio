## Prepares every paint of a land while it loads. The graphics card makes a small program for each
## kind of paint the first time it is drawn: met on a walk, each one is a stop the player feels.
## A speck of every kind, far smaller than a pixel, is drawn before the camera for the first frames;
## then the specks are gone and nothing is left to pay for. Leaves and bark keep the reach of their
## sway in the wind, and do show: who opens a land covers the screen until `over`. LevelBlend does
## the same for its own paints.
class_name PaintWarmup
extends Node

## Long enough for lights, shadows and sky of the land to be on (LevelBlend.WARM_FRAMES).
const FRAMES := 30
## Who is in this group is not yet as it should be seen from where Wren is, as long as its
## is_missing() says so.
const COMING := &"still_coming"
## Longer than this (ms) nobody waits for them: a slow disk must not leave the screen dark.
const PATIENCE := 5000
## How far before the camera the specks stand, and their size (m): a tenth of a pixel in QHD.
const AHEAD := 2.0
const SIZE := 0.0002

## Under a plain node: a visit to a house hides what stands in the land, and these are gone by then.
var _specks: Node3D
var _signatures: Dictionary[Material, String] = {}


## Waits until no speck is left in `land` and all that is near Wren is there: until then a screen
## must cover it.
static func over(land: Node) -> void:
	while is_instance_valid(land) and land.is_inside_tree() and is_at_work(land):
		await land.get_tree().process_frame
	var tired := Time.get_ticks_msec() + PATIENCE
	while (
		is_instance_valid(land)
		and land.is_inside_tree()
		and is_missing_something(land.get_tree())
		and Time.get_ticks_msec() < tired
	):
		await land.get_tree().process_frame


static func is_missing_something(tree: SceneTree) -> bool:
	return tree.get_nodes_in_group(COMING).any(
		func(one: Node) -> bool: return one.call(&"is_missing")
	)


## Whether the specks of `land` are still before the camera.
static func is_at_work(land: Node) -> bool:
	return land.get_children().any(
		func(child: Node) -> bool:
			return child is PaintWarmup and not child.is_queued_for_deletion()
	)


func _ready() -> void:
	name = "PaintWarmup"
	if DisplayServer.get_name() == "headless":
		queue_free()
		return
	# The land goes on building after its own _ready: Wren, the villagers, the wares on the stalls.
	await get_tree().process_frame
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		queue_free()
		return
	_specks = Node3D.new()
	add_child(_specks)
	var seen: Dictionary[String, bool] = {}
	for node: GeometryInstance3D in get_parent().find_children(
		"*", "GeometryInstance3D", true, false
	):
		# What is drawn in a picture of its own is not of this one: the ground keeps there a sheet
		# that covers it all in red and green.
		if node.get_viewport() != get_viewport():
			continue
		var key := key_of(node)
		if key == "" or seen.has(key):
			continue
		seen[key] = true
		_add_speck(node)
	for i in FRAMES:
		if not is_instance_valid(camera):
			break
		# After a cut the land may look through another camera.
		_specks.global_transform = camera.global_transform.translated_local(Vector3.FORWARD * AHEAD)
		await get_tree().process_frame
	queue_free()


## What decides the programs a node needs: its class, how it casts, its vertices and its paints.
## Empty for what is not drawn from a mesh.
func key_of(node: GeometryInstance3D) -> String:
	var mesh := LevelBlend.mesh_of(node)
	if mesh == null or mesh.get_surface_count() == 0:
		return ""
	var key := "%s %d %s" % [node.get_class(), node.cast_shadow, LevelBlend.vertex_kind(mesh)]
	if node is MultiMeshInstance3D:
		var many := (node as MultiMeshInstance3D).multimesh
		key += " %d%d" % [int(many.use_colors), int(many.use_custom_data)]
	elif (node as MeshInstance3D).skin != null:
		key += " skin"
	for paint in LevelBlend.paints_of(node):
		key += " | " + _signature(paint)
	if node.material_overlay != null:
		key += " + " + _signature(node.material_overlay)
	return key


## The same text for two paints that share a program: colours, numbers and pictures do not count.
func _signature(paint: Material) -> String:
	if _signatures.has(paint):
		return _signatures[paint]
	var text := paint.get_class()
	if paint is ShaderMaterial:
		var shader := (paint as ShaderMaterial).shader
		text = "%d" % (shader.get_instance_id() if shader != null else 0)
	else:
		for property in paint.get_property_list():
			if not int(property["usage"]) & PROPERTY_USAGE_STORAGE:
				continue
			var value: Variant = paint.get(property["name"])
			match int(property["type"]):
				TYPE_BOOL, TYPE_INT:
					text += " %d" % int(value)
				TYPE_OBJECT:
					text += " x" if value != null else " -"
	if paint.next_pass != null:
		text += " > " + _signature(paint.next_pass)
	_signatures[paint] = text
	return text


func _add_speck(node: GeometryInstance3D) -> void:
	var mesh := LevelBlend.mesh_of(node)
	var speck: GeometryInstance3D
	if node is MultiMeshInstance3D:
		var many := (node as MultiMeshInstance3D).multimesh
		var one := MultiMesh.new()
		one.transform_format = MultiMesh.TRANSFORM_3D
		one.use_colors = many.use_colors
		one.use_custom_data = many.use_custom_data
		one.mesh = mesh
		one.instance_count = 1
		one.set_instance_transform(0, Transform3D.IDENTITY)
		speck = MultiMeshInstance3D.new()
		(speck as MultiMeshInstance3D).multimesh = one
	else:
		var original := node as MeshInstance3D
		var body := MeshInstance3D.new()
		body.mesh = mesh
		for i in mesh.get_surface_count():
			body.set_surface_override_material(i, original.get_surface_override_material(i))
		if original.skin != null and original.get_node_or_null(original.skeleton) is Skeleton3D:
			body.skin = original.skin
			body.set_meta(&"skeleton", original.get_node(original.skeleton))
		speck = body
	speck.set_meta(DrawDistance.DONE, true)
	speck.material_override = node.material_override
	speck.material_overlay = node.material_overlay
	speck.cast_shadow = node.cast_shadow
	speck.layers = node.layers
	# The ground or a wall before the camera must not keep it out of the picture.
	speck.ignore_occlusion_culling = true
	_specks.add_child(speck)
	speck.transform = LevelBlend.before_the_eye(mesh.get_aabb(), SIZE)
	if speck.has_meta(&"skeleton"):
		var skeleton: Skeleton3D = speck.get_meta(&"skeleton")
		(speck as MeshInstance3D).skeleton = speck.get_path_to(skeleton)
