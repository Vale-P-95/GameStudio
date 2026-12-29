extends GdUnitTestSuite
## Every view of the camera behind Wren, inside the rooms of the harbour and against its walls: the
## camera is never in a wall, nor beyond one.

const ROOMS: Dictionary[String, Vector3] = {
	"Locanda": Vector3(22.35, 23.0, -59.35),
	"Rimessa": Vector3(33.0, 3.5, -12.0),
	"Loggia": Vector3(14.8, 3.5, -11.0),
	"Casa": Vector3(17.3, 10.5, -28.0),
	"Veleria": Vector3(32.0, 17.0, -37.6),
	"Cantina": Vector3(11.0, 0.8, -54.0),
	"Cengia": Vector3(2.9, 0.5, -30.0),
	"Cabina": Vector3(-44.535, 5.713, -25.975),
	"Relitto": Vector3(-45.11, 0.5, -34.632),
	"Piede dei pioli": Vector3(-1.2, 5.6, -1.4),
}
## Heights of Wren the camera may see her by (m).
const SEEN_AT: Array[float] = [1.5, 1.1, 0.7]
const LEAF := "anta"
const TURNS := 8
const PITCHES: Array[float] = [-35.0, -12.0, 15.0]


func test_no_view_enters_a_wall() -> void:
	var level := PlayKit.open_land(get_tree(), MainMenu.HARBOUR) as NarrowsZone
	for tick in 30:
		await get_tree().physics_frame
	var wren := level.player
	var rig := wren.camera_rig
	var ball := SphereShape3D.new()
	ball.radius = 0.05
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = ball
	query.collision_mask = rig.wall_mask
	query.exclude = [wren.get_rid()]
	var wrong: Array[String] = []
	var seen := 0
	for room: String in ROOMS:
		wren.global_position = ROOMS[room] + Vector3.UP * 0.05
		wren.velocity = Vector3.ZERO
		for tick in 10:
			await get_tree().physics_frame
		for index in level.views.size():
			level.choose_view(index, true)
			for pitch in PITCHES:
				for turn in TURNS:
					rig.yaw = TAU * turn / TURNS
					rig.pitch = deg_to_rad(pitch)
					rig.snap()
					for tick in 3:
						await get_tree().physics_frame
					await get_tree().process_frame
					var eye := get_viewport().get_camera_3d().global_position
					var space := wren.get_world_3d().direct_space_state
					query.transform = Transform3D(Basis.IDENTITY, eye)
					var inside := not space.intersect_shape(query, 1).is_empty()
					var beyond := not _sees(space, eye, wren, rig.wall_mask)
					seen += 1
					if inside or beyond:
						wrong.append(
							(
								"%s vista %d giro %d inclinazione %d: %s"
								% [room, index, turn, pitch, "nel muro" if inside else "oltre"]
							)
						)
	get_tree().paused = false
	get_tree().current_scene = null
	level.queue_free()
	await get_tree().process_frame
	assert_int(seen).is_equal(ROOMS.size() * CameraSettings.VIEWS.size() * PITCHES.size() * TURNS)
	assert_array(wrong).is_empty()


func _sees(space: PhysicsDirectSpaceState3D, eye: Vector3, wren: Player, mask: int) -> bool:
	for height in SEEN_AT:
		var ray := PhysicsRayQueryParameters3D.create(
			wren.global_position + Vector3.UP * height, eye, mask, [wren.get_rid()]
		)
		var hit := space.intersect_ray(ray)
		if hit.is_empty() or _is_leaf(hit):
			return true
	return false


## The leaf of an open door, a hand thick, may stand between the two.
func _is_leaf(hit: Dictionary) -> bool:
	var body := hit["collider"] as CollisionObject3D
	var shape := body.shape_owner_get_owner(body.shape_find_owner(hit["shape"])) as Node
	return String(shape.name).contains(LEAF)
