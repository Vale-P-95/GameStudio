## Films what the player sees while Wren stands somewhere and the view is tried: a turn, a foe that
## goes round her, a walk. The same line with two versions of the game gives a before and an after.
##
##   godot --path . --write-movie out/film.avi --fixed-fps 60 --resolution 960x540 \
##     res://tools/godot/film_camera.tscn -- <scene> <turn|fight|walk> <x,y,z> <degrees> <seconds> \
##     [x,z x,z ...]
## room:<name> instead of the scene films a furnished room: <x,y,z> then starts from its middle.
## <degrees> where she looks at the start; the points after are the way of the walk. The film has a
## head to cut off: "film from <frame>" is printed when it begins.
extends Node

const CameraFoe := preload("res://tools/godot/playtester/camera_foe.gd")
const CameraGaze := preload("res://tools/godot/playtester/camera_gaze.gd")
const PLAYER := "res://src/gameplay/player/player.tscn"
## Frames the place has to settle.
const HEAD := 40
## Seconds of a whole turn on the spot.
const TURN_SECONDS := 3.4

var _wren: Player
var _spot := Vector3.ZERO
var _start := 0.0
var _seconds := 5.0
var _way := PackedVector2Array()


func _ready() -> void:
	var words := OS.get_cmdline_user_args()
	var at := words[2].split_floats(",")
	_spot = Vector3(at[0], at[1], at[2])
	_start = deg_to_rad(float(words[3]))
	_seconds = float(words[4])
	for point in words.slice(5):
		var flat := point.split_floats(",")
		_way.append(Vector2(flat[0], flat[1]))
	RenderingServer.render_loop_enabled = false
	var room := StringName(words[0].trim_prefix("room:") if words[0].begins_with("room:") else "")
	var place: Node = (load(PLAYER if room else words[0]) as PackedScene).instantiate()
	add_child(place)
	await _ticks(8)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	for cycle: DayNightCycle in place.find_children("*", "DayNightCycle", true, false):
		cycle.day_minutes = 0.0
	for group: String in ["creature_placeholder", "creature_spawn", "scene_trigger"]:
		for node in get_tree().get_nodes_in_group(group):
			node.queue_free()
	_wren = place if room else place.find_children("*", "Player", true, false)[0]
	_wren.read_device_input = false
	if place is SentinaGraybox:
		(place as SentinaGraybox).set_water("low")
		while (place as SentinaGraybox).is_water_moving():
			await get_tree().physics_frame
	if room:
		_go_in(room)
	_wren.global_position = _spot + Vector3.UP * 0.1
	_wren.velocity = Vector3.ZERO
	_wren.reset_physics_interpolation()
	_wren.camera_rig.yaw = _start
	_wren.camera_rig.pitch = -0.21
	_wren.camera_rig.snap()
	await _ticks(HEAD)
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await get_tree().process_frame
	print("film from ", Engine.get_process_frames())
	match words[1]:
		"turn":
			await _turn()
		"fight":
			await _fight()
		"walk":
			await _walk()
	get_tree().quit()


## Into a room with no land around it.
func _go_in(id: StringName) -> void:
	var data := InteriorRoom.load_data()
	var room := InteriorRoom.new()
	add_child(room)
	room.build(id, data)
	var visits := InteriorVisits.new()
	visits.process_mode = Node.PROCESS_MODE_DISABLED
	add_child(visits)
	visits.call("_close_perimeter", room, data["rooms"][String(id)])
	_wren.camera_rig.spring_limit = visits.indoor_spring
	_wren.camera_rig.ceiling = float(data["rooms"][String(id)]["size"][2]) - 0.3


func _turn() -> void:
	var ticks := int(_seconds * 60.0)
	for i in ticks:
		_wren.camera_rig.yaw = _start + TAU * i / (TURN_SECONDS * 60.0)
		await get_tree().physics_frame


## The foe of the round of the playtester, here with a body to be seen.
func _fight() -> void:
	var foe := CameraFoe.new()
	var body := MeshInstance3D.new()
	var shape := CapsuleMesh.new()
	shape.radius = 0.35
	shape.height = 1.6
	var skin := StandardMaterial3D.new()
	skin.albedo_color = Color(0.75, 0.2, 0.15)
	shape.material = skin
	body.mesh = shape
	body.position.y = 0.8
	foe.add_child(body)
	_wren.get_parent().add_child(foe)
	foe.global_position = CameraFoe.spot_at(_spot, 0.0)
	foe.reset_physics_interpolation()
	_wren.lock_on.set_target(foe)
	for i in int(_seconds * 60.0):
		foe.global_position = _before_walls(CameraFoe.spot_at(_spot, i / 60.0))
		_wren.input.move = Vector2(0.8 if i % 120 < 60 else -0.8, 0.0)
		await get_tree().physics_frame


func _before_walls(to: Vector3) -> Vector3:
	var chest := Vector3.UP * 0.9
	var ray := PhysicsRayQueryParameters3D.create(_spot + chest, to + chest, 1)
	var hit := _wren.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty():
		return to
	var room: float = _spot.distance_to(hit["position"] - chest) - 0.6
	return _spot + (to - _spot).limit_length(maxf(room, 1.2))


func _walk() -> void:
	var gaze := CameraGaze.new()
	var next := 0
	for i in int(_seconds * 60.0):
		var flat := Vector2(_wren.global_position.x, _wren.global_position.z)
		if next < _way.size() and flat.distance_to(_way[next]) < 0.5:
			next += 1
		if next >= _way.size():
			_wren.input.move = Vector2.ZERO
			await get_tree().physics_frame
			continue
		var to := (_way[next] - flat).normalized()
		var way := Vector3(to.x, 0.0, to.y)
		var look := gaze.next(MovementMath.yaw_of(way))
		_wren.camera_rig.yaw = look["yaw"]
		_wren.camera_rig.pitch = look["pitch"]
		var stick := way.rotated(Vector3.UP, -float(look["yaw"]))
		_wren.input.move = Vector2(stick.x, stick.z)
		await get_tree().physics_frame


func _ticks(count: int) -> void:
	for i in count:
		await get_tree().physics_frame
