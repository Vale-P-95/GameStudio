## Puts people, creatures and objects around a zone, for the light that no baked grid can know.
##
## A zone asks for them with "things": {"count": 24, "seed": 3, "models": [path, ...]}. A model is
## a scene of the project or a .glb outside of it. Those with clips stop in the middle of one.
extends Node3D

## Only the eyes that look for the things alone draw this layer.
const LAYER := 1 << 19
const PEOPLE := "res://assets/art/3d/characters/villagers/"
const AROUND := 26.0
## How much room (m) a thing needs, and how near to the walls the eyes may stand.
const ROOM := 0.45
const FROM_WALL := 0.35

var spots: Array[Vector3] = []
var names: PackedStringArray = []
var _chance := RandomNumberGenerator.new()
var _floor_at: Callable
var _people_clips: AnimationLibrary
var _models: Dictionary[String, Node] = {}


func scatter(wish: Dictionary, centre: Vector2, floor_at: Callable) -> void:
	_chance.seed = int(wish["seed"])
	_floor_at = floor_at
	var tries := 0
	while spots.size() < int(wish["count"]) and tries < 2000:
		tries += 1
		var turn := _chance.randf() * TAU
		# As many near the middle as far from it.
		var spot := centre + Vector2.from_angle(turn) * _chance.randf() * AROUND
		var at := Vector3(spot.x, _floor_at.call(spot.x, spot.y), spot.y)
		if not _is_free(at + Vector3.UP * 1.1):
			continue
		var path: String = wish["models"][spots.size() % wish["models"].size()]
		_put(path, at)
		spots.append(at)
		names.append(path.get_file())


func clear() -> void:
	for child in get_children():
		child.queue_free()
	spots.clear()
	names.clear()


## Where an eye stands to look at a thing, as the camera of the game does: nearer if a wall is
## between them. Empty when no side is free.
func eye_towards(index: int) -> Array:
	var chest := spots[index] + Vector3.UP * _chance.randf_range(0.5, 1.2)
	for side in 8:
		var turn := _chance.randf() * TAU
		var way := Vector3(cos(turn), _chance.randf_range(0.0, 0.5), sin(turn)).normalized()
		var far := _chance.randf_range(2.0, 7.0)
		var ask := PhysicsRayQueryParameters3D.create(chest, chest + way * (far + FROM_WALL))
		var hit := get_world_3d().direct_space_state.intersect_ray(ask)
		if not hit.is_empty():
			far = chest.distance_to(hit["position"]) - FROM_WALL
		var from := chest + way * far
		if far < 1.6 or from.y < float(_floor_at.call(from.x, from.z)) + 0.4:
			continue
		# The thing is not always in the middle.
		var turned := atan2(way.x, way.z) + _chance.randf_range(-0.35, 0.35)
		var pitch := -asin(way.y) + _chance.randf_range(-0.12, 0.12)
		return [from, turned, pitch, [60.0, 66.0, 75.0][_chance.randi() % 3]]
	return []


func _is_free(at: Vector3) -> bool:
	var ball := SphereShape3D.new()
	ball.radius = ROOM
	var ask := PhysicsShapeQueryParameters3D.new()
	ask.shape = ball
	ask.transform.origin = at
	return get_world_3d().direct_space_state.intersect_shape(ask, 1).is_empty()


func _put(path: String, at: Vector3) -> void:
	if not _models.has(path):
		_models[path] = _read(path)
	var thing := _models[path].duplicate() as Node3D
	add_child(thing)
	thing.position = at
	thing.rotation.y = _chance.randf() * TAU
	for node: GeometryInstance3D in thing.find_children("*", "GeometryInstance3D", true, false):
		node.layers |= LAYER
		node.visibility_range_end = 0.0
	var players := thing.find_children("*", "AnimationPlayer", true, false)
	if players.is_empty():
		return
	var player := players[0] as AnimationPlayer
	var clips := player.get_animation_list()
	if clips.is_empty():
		return
	var clip := clips[_chance.randi() % clips.size()]
	player.play(clip)
	player.seek(_chance.randf() * player.get_animation(clip).length, true)
	player.pause()


func _read(path: String) -> Node:
	if not path.begins_with("res://"):
		var file := GLTFDocument.new()
		var state := GLTFState.new()
		file.append_from_file(path, state)
		return file.generate_scene(state)
	var model := (load(path) as PackedScene).instantiate()
	if path.begins_with(PEOPLE):
		if _people_clips == null:
			var clips := (load(PEOPLE + "villager_anims.glb") as PackedScene).instantiate()
			var player := clips.find_children("*", "AnimationPlayer", true, false)[0]
			_people_clips = (player as AnimationPlayer).get_animation_library(&"").duplicate()
			clips.free()
		var player := AnimationPlayer.new()
		model.add_child(player)
		player.add_animation_library(&"", _people_clips)
	return model


func _exit_tree() -> void:
	for path in _models:
		_models[path].free()
