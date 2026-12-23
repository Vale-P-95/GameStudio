## A capsule of the player's size that walks the paths of a land for real, with physics: over
## bridges, up stairs, against walls. Used by the verify scenes of the levels.
extends CharacterBody3D

const RUN := 5.0
const RADIUS := 0.35
const HEIGHT := 1.75
const GRAVITY_STEP := 0.3
## A point of the path counts as reached this near (m).
const NEAR := 0.6

var _world: StillmereWorld


func _init(world: StillmereWorld) -> void:
	_world = world
	name = "LevelWalker"
	collision_mask = ObjectPlacer.LAYER_WORLD
	var capsule := CapsuleShape3D.new()
	capsule.radius = RADIUS
	capsule.height = HEIGHT
	var collider := CollisionShape3D.new()
	collider.shape = capsule
	collider.position.y = HEIGHT * 0.5
	add_child(collider)


## Walks `path` of the layout both ways. Returns where it got stuck, and on what.
func walk(path: String) -> PackedStringArray:
	var points: Array[Vector2] = []
	for point: Array in _world.layout.paths()[path]["pts"]:
		points.append(Vector2(point[0], point[1]))
	var problems := await _follow(path, points)
	points.reverse()
	problems.append_array(await _follow(path + " (back)", points))
	return problems


func _follow(label: String, points: Array[Vector2]) -> PackedStringArray:
	var problems := PackedStringArray()
	await _drop(points[0])
	for i in range(1, points.size()):
		if not await _go_to(points[i]):
			problems.append(
				"%s stops before %s, at %s: %s" % [label, points[i], position, _touching()]
			)
			await _drop(points[i])
	return problems


## Names of what the walker leans on.
func _touching() -> String:
	var names := PackedStringArray()
	for i in get_slide_collision_count():
		names.append(String((get_slide_collision(i).get_collider() as Node).name))
	return ", ".join(names)


func _go_to(goal: Vector2) -> bool:
	var here := Vector2(position.x, position.z)
	for i in int(here.distance_to(goal) / RUN * 60.0 * 1.6) + 20:
		here = Vector2(position.x, position.z)
		if here.distance_to(goal) < NEAR:
			return true
		var way := here.direction_to(goal) * RUN
		velocity = Vector3(way.x, velocity.y - GRAVITY_STEP, way.y)
		move_and_slide()
		await get_tree().physics_frame
	return false


## Puts the walker on the highest surface over the ground at `at`: a deck counts.
func _drop(at: Vector2) -> void:
	velocity = Vector3.ZERO
	var ground := _world.height_at(at.x, at.y)
	position = Vector3(at.x, ground + 0.6, at.y)
	# Terrain3D builds its collision around the walker a few frames later.
	for i in 10:
		await get_tree().physics_frame
	# A pier over deep water stands far above the ground.
	var top := maxf(ground, _world.layout.water_level())
	var ray := PhysicsRayQueryParameters3D.create(
		Vector3(at.x, top + 4.0, at.y), Vector3(at.x, ground - 1.0, at.y), collision_mask
	)
	ray.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	if not hit.is_empty():
		position.y = (hit["position"] as Vector3).y + 0.1
