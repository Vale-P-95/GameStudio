## Takes the player through the doors of a level: from the door leaf outside to the furnished
## room, from room to room and back out in front of the same door. The rooms are built one at
## a time, far below the ground, and freed on the way out.
class_name InteriorVisits
extends Node3D

## The player is now in `room` (&"outside" when back in the open).
signal room_changed(room: StringName)

const DOOR_AREA := Vector3(1.6, 2.0, 1.6)
## Where the rooms are built, under the door they belong to (m).
const ROOM_DEPTH := -400.0
## Distance from the door where the player comes back out (m).
const STEP_OUT := 1.1
## Height the player needs to stand and be seen (m).
const HEADROOM := 1.9
## An arrival higher than this over the floor is on a stair, against a wall or a ceiling (m).
const ON_STAIRS := 0.5
## Thickness of the unseen walls around a room (m).
const WALL := 0.5
## Free space kept between a closed street door and the camera.
const DOOR_GAP := 0.35
## Rooms where Wren arrives closer than this to the door are too small for that space (m).
const CURTAIN_FROM := 1.0
## Farthest a street door stands from the edge of its room (m).
const DOOR_IN_WALL := 0.9
const DOOR_SOUND := "res://audio/sfx/sfx_door_%s_%02d.wav"
const ROOM_TONE := "res://audio/ambience/amb_interior_wood_%02d.ogg"
const ROOM_TONES := 3
## Rooms with a sound of their own: part of the id -> loop name. First match wins.
const ROOM_BEDS := {
	"cellar": "cellar",
	"undercroft": "cellar",
	"smithy": "smithy",
	"inn_common": "inn",
	"tower_top": "tower",
	"bell_": "tower",
	"barn": "barn",
	"mill": "mill",
	"paper_shop": "mill",
	"granary": "barn",
	"bakery": "bakery",
	"teahouse": "tea",
	"tea_shop": "tea",
	"weaver": "weaver",
	"hull_cabin": "hull",
	"shell_shop": "shells",
}
const ROOM_BED := "res://audio/ambience/amb_room_%s_%02d.ogg"
## Hours the inn is full, and the hours it only has a few guests; asleep otherwise.
const INN_EVENING := Vector2(18.0, 23.0)
const INN_DAY := Vector2(8.0, 18.0)
## Seconds the inn takes to pass from one mood to the next.
const BED_FADE := 4.0
## Camera pivot over the feet, and the free length behind it that makes a good view (m).
const CAMERA_PIVOT := 1.5
const CLEAR_VIEW := 1.5
## Free length behind that still does in a corner, when the view ahead is open (m).
const CLOSE_VIEW := 0.9
## Free length ahead of somebody who has just walked through a door (m).
const SIGHT := 2.2
## Turns of the view tried on the way into a room, and in front of a house on the way out: there
## the camera stands off the wall, so that neither the wall nor the eaves fill the screen (deg).
const INDOOR_TURNS: Array[float] = [
	0.0, 30.0, -30.0, 60.0, -60.0, 90.0, -90.0, 135.0, -135.0, 180.0
]
const OUTDOOR_TURNS: Array[float] = [0.0, 125.0, -125.0, 150.0, -150.0, 180.0, 90.0, -90.0]
## A player this far above the floor of the rooms is no longer in one (m).
const LOST_HEIGHT := 100.0

## Physics layer of the player body.
@export_flags_3d_physics var player_mask := 2
## Half of the fade to black, in seconds.
@export var fade_time := 0.3
## Longest camera distance inside a room (m).
@export var indoor_spring := 2.4

var player: Node3D
## Room the player is in; &"outside" in the open.
var current_room := InteriorRoom.OUTSIDE

var _rooms: Dictionary = {}
var _hidden: Array[Node3D] = []
var _world_environment: WorldEnvironment
var _open_air: Environment
var _room: InteriorRoom
var _building: Node3D
## Ways out the player stands on, the last one reached at the end.
var _exits: Array[StringName] = []
var _busy := false
var _shade: ColorRect
var _prompt: PromptSlip
var _door_open: AudioStreamPlayer
var _door_close: AudioStreamPlayer
var _room_tone := AudioStreamPlayer.new()
## The loop fading out while the next one comes in.
var _room_tail := AudioStreamPlayer.new()
var _bed_name := ""
var _clock: DayNightCycle


## `outdoors` are the nodes hidden while the player is in a room (sun, objects, grass).
func setup(who: Node3D, sky: WorldEnvironment, outdoors: Array[Node3D]) -> void:
	player = who
	_world_environment = sky
	_hidden = outdoors
	_rooms = InteriorRoom.load_data()
	_build_screen()
	_door_open = _door_player("open", 2)
	_door_close = _door_player("close", 4)
	_room_tone.name = "RoomTone"
	_room_tone.bus = &"Ambience"
	add_child(_room_tone)
	_room_tail.name = "RoomTail"
	_room_tail.bus = &"Ambience"
	add_child(_room_tail)


## Adds the way in of every door leaf of `building` that leads to a room. A door under a roof
## that has no collision names in `view` the turn of the view on the way out (deg). A room with
## two street doors tells them apart by `way`: the name of the exit behind that leaf.
func add_building(building: Node3D, doors: Array) -> void:
	for door: Dictionary in doors:
		if not door.has("room"):
			continue
		var area := Area3D.new()
		area.name = "Way_%s" % door["room"]
		area.collision_layer = 0
		area.collision_mask = player_mask
		area.transform = doorstep(door)
		area.position.y += DOOR_AREA.y * 0.5
		area.set_meta(&"room", StringName(String(door["room"])))
		area.set_meta(&"way", StringName(String(door.get("way", InteriorRoom.OUTSIDE))))
		if door.has("view"):
			area.set_meta(&"view", float(door["view"]))
		var collider := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = DOOR_AREA
		collider.shape = box
		area.add_child(collider)
		building.add_child(area)
		area.add_to_group(&"way_in")


## The spot in front of a door leaf, looking away from the building, in building space. A door
## on a narrow balcony names its own distance in `step`; one at the top of a few stairs names in
## `drop` how much lower the ground is, so that nobody lands in mid air.
static func doorstep(door: Dictionary) -> Transform3D:
	var frame := Basis(Vector3.UP, deg_to_rad(float(door["yaw"])))
	var at: Array = door["at"]
	var hinge := Vector3(float(at[0]), float(at[1]) - float(door.get("drop", 0.0)), float(at[2]))
	var out := float(door.get("step", STEP_OUT))
	var spot := hinge + frame * Vector3(float(door["width"]) * 0.5, 0.0, out)
	return Transform3D(frame, spot)


## The room the interact action would lead to from where the player stands, or &"".
func offered() -> StringName:
	if _busy or player == null:
		return &""
	if current_room != InteriorRoom.OUTSIDE:
		return _exits.back() if not _exits.is_empty() else &""
	var way := _way_in()
	return way.get_meta(&"room") if way != null else &""


func _process(_delta: float) -> void:
	if _room != null and not _busy and player.global_position.y > ROOM_DEPTH + LOST_HEIGHT:
		_return_outdoors()  # Wren fell in the room and woke up at the spawn point
	if _room != null and not _busy and bed_name_of(current_room, _hour()) != _bed_name:
		_cross_to(current_room)
	var target := offered()
	_prompt.visible = target != &""
	if target != &"":
		var id := "UI.DOOR.ENTER" if current_room == InteriorRoom.OUTSIDE else "UI.DOOR.PASS"
		if InteriorRoom.is_way_out(target):
			id = "UI.DOOR.LEAVE"
		_prompt.label.text = tr(id).format({"key": HintData.key_label(&"interact")})


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("interact") or offered() == &"":
		return
	get_viewport().set_input_as_handled()
	use_door()


## Goes through the door the player stands at, behind a short fade.
func use_door() -> void:
	var target := offered()
	if target == &"":
		return
	_busy = true
	_door_open.play()
	var way := current_room
	if current_room == InteriorRoom.OUTSIDE:
		_building = _way_in().get_parent() as Node3D
		way = _way_in().get_meta(&"way", InteriorRoom.OUTSIDE)
	var mode := player.process_mode
	player.process_mode = Node.PROCESS_MODE_DISABLED
	await _fade(1.0)
	if InteriorRoom.is_way_out(target):
		_leave(target)
	else:
		await _enter(target, way)
	player.process_mode = mode
	_door_close.play()
	await get_tree().physics_frame
	await _fade(0.0)
	_busy = false
	room_changed.emit(current_room)


func _enter(id: StringName, from: StringName) -> void:
	var next := InteriorRoom.new()
	next.position = Vector3(_building.global_position.x, ROOM_DEPTH, _building.global_position.z)
	add_child(next)
	if not next.build(id, _rooms):
		next.queue_free()
		return
	_drop_room()
	_room = next
	_close_perimeter(next, _rooms["rooms"][String(id)])
	current_room = id
	for area: Area3D in next.find_children("Exit_*", "Area3D", false, false):
		area.collision_mask = player_mask
	next.exit_entered.connect(_on_exit.bind(true))
	next.exit_left.connect(_on_exit.bind(false))
	var sky := next.get_node_or_null("Environment") as WorldEnvironment
	if sky != null and _world_environment != null:
		if _open_air == null:
			_open_air = _world_environment.environment
		_world_environment.environment = sky.environment
		next.remove_child(sky)
		sky.queue_free()
	_show_outdoors(false)
	_sound_room(id)
	var arrival := next.global_transform * next.arrival(from)
	var height := camera_top_of(_rooms["rooms"][String(id)])
	await get_tree().physics_frame
	if next.arrival(from).origin.y > ON_STAIRS:
		arrival.origin = _foot_of_stairs(arrival.origin)
	arrival.basis = _clear_view(arrival)
	_place_player(arrival, indoor_spring, ROOM_DEPTH + height)


## Highest the camera pivot goes over the floor of the room (m): a little under the ceiling, or
## as far as the open stairwell above it lets it follow the player up the last steps.
static func camera_top_of(data: Dictionary) -> float:
	return float(data.get("cam_top", float(data["size"][2]) - 0.3))


## Unseen walls around the room: the doorways are open, and the camera would back out of them.
func _close_perimeter(room: InteriorRoom, data: Dictionary) -> void:
	var size: Array = data["size"]
	var body := StaticBody3D.new()
	body.name = "Perimeter"
	var half := Vector2(float(size[0]), float(size[1])) * 0.5
	var tall := maxf(float(size[2]) + 1.0, camera_top_of(data))
	for side: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		var box := BoxShape3D.new()
		box.size = Vector3(
			WALL if side.x != 0.0 else half.x * 2.0, tall, WALL if side.y != 0.0 else half.y * 2.0
		)
		var wall := CollisionShape3D.new()
		wall.shape = box
		var at := side * (half + Vector2.ONE * WALL * 0.5)
		wall.position = Vector3(at.x, tall * 0.5, at.y)
		body.add_child(wall)
	for way: Dictionary in data["exits"]:
		var board := _door_curtain(way, half, tall)
		if board != null:
			body.add_child(board)
	room.add_child(body)


## Unseen board just inside a street door: the leaf has no collision, and the camera of someone
## who has just come in would stand in it. Ladders and hatches away from the walls have none.
func _door_curtain(way: Dictionary, half: Vector2, tall: float) -> CollisionShape3D:
	var door := Vector3(float(way["at"][0]), 0.0, float(way["at"][2]))
	var arrive := Vector3(float(way["arrive"][0]), 0.0, float(way["arrive"][2]))
	if not InteriorRoom.is_way_out(way["to"]) or float(way["at"][1]) > ON_STAIRS:
		return null
	if door.distance_to(arrive) < CURTAIN_FROM:
		return null
	var off_side := half.x - absf(door.x)
	var off_end := half.y - absf(door.z)
	if minf(off_side, off_end) > DOOR_IN_WALL:
		return null
	var inwards := Vector3.BACK * -signf(door.z)
	if off_side < off_end:
		inwards = Vector3.RIGHT * -signf(door.x)
	var box := BoxShape3D.new()
	box.size = Vector3(DOOR_AREA.x, tall, WALL)
	var board := CollisionShape3D.new()
	board.name = "DoorCurtain"
	board.shape = box
	board.position = door + inwards * (DOOR_GAP - WALL * 0.5) + Vector3.UP * tall * 0.5
	board.rotation.y = atan2(inwards.x, inwards.z)
	return board


func _leave(way: StringName) -> void:
	var door := _door_of(current_room, way)
	_return_outdoors()
	if door != null:
		var spot := door.global_transform
		spot.origin -= Vector3.UP * DOOR_AREA.y * 0.5
		spot.basis = spot.basis.rotated(Vector3.UP, PI)
		# Right behind Wren stands the house: the camera looks along its front instead.
		var turns: Array[float] = OUTDOOR_TURNS.duplicate()
		if door.has_meta(&"view"):
			turns.push_front(door.get_meta(&"view"))
		spot.basis = _clear_view(spot, turns)
		_place_player(spot, INF, INF)


## Frees the room and brings back the open air, wherever the player is.
func _return_outdoors() -> void:
	_drop_room()
	current_room = InteriorRoom.OUTSIDE
	_sound_room(InteriorRoom.OUTSIDE)
	if _open_air != null:
		_world_environment.environment = _open_air
		_open_air = null
	_show_outdoors(true)
	var rig := player.get("camera_rig") as PlayerCamera
	if rig != null:
		rig.spring_limit = INF
		rig.ceiling = INF


## The way to look at `spot` that leaves the camera room behind the player: the wanted one when
## it is free, otherwise the closest turn, or the one with the longest view. Indoors the room
## has to lie ahead, not a wall.
func _clear_view(spot: Transform3D, turns: Array[float] = INDOOR_TURNS) -> Basis:
	var space := get_world_3d().direct_space_state
	var pivot := spot.origin + Vector3.UP * CAMERA_PIVOT
	var best := spot.basis
	var longest := 0.0
	var near := spot.basis
	var near_free := 0.0
	for turn in turns:
		var view := spot.basis.rotated(Vector3.UP, deg_to_rad(turn))
		var ball := SphereShape3D.new()
		ball.radius = 0.25
		var sweep := PhysicsShapeQueryParameters3D.new()
		sweep.shape = ball
		sweep.collision_mask = 1
		sweep.transform.origin = pivot
		sweep.motion = (view.z + Vector3.UP * 0.35).normalized() * indoor_spring
		var free := space.cast_motion(sweep)[0] * indoor_spring
		if longest < CLEAR_VIEW and free > longest + 0.2:
			longest = free
			best = view
		if turns != INDOOR_TURNS:
			if free >= CLEAR_VIEW:
				return view
		elif free >= CLOSE_VIEW and _sees_far(pivot, view):
			if free >= CLEAR_VIEW:
				return view
			if near_free < free:
				near_free = free
				near = view
	return near if near_free > 0.0 else best


## Whether somebody at `pivot` who looks along `view` has the room ahead, not a wall.
func _sees_far(pivot: Vector3, view: Basis) -> bool:
	var ahead := PhysicsRayQueryParameters3D.create(pivot, pivot - view.z * SIGHT, 1)
	return get_world_3d().direct_space_state.intersect_ray(ahead).is_empty()


## The closest free spot on the floor of the room to `top`, a step where neither the player nor
## the camera has room. Returns `top` when there is none.
func _foot_of_stairs(top: Vector3) -> Vector3:
	var space := get_world_3d().direct_space_state
	for ring in range(1, 9):
		for step in 16:
			var around := Vector3.RIGHT.rotated(Vector3.UP, TAU * step / 16.0) * ring * 0.5
			var low := Vector3(top.x + around.x, ROOM_DEPTH + 0.3, top.z + around.z)
			var middle := Vector2(_building.global_position.x, _building.global_position.z)
			var was := middle.distance_to(Vector2(top.x, top.z))
			if middle.distance_to(Vector2(low.x, low.z)) > was - 0.4:
				continue  # towards the walls
			var down := PhysicsRayQueryParameters3D.create(low, low + Vector3.DOWN * 0.6, 1)
			var floor_hit := space.intersect_ray(down)
			if floor_hit.is_empty() or absf(floor_hit["position"].y - ROOM_DEPTH) > 0.2:
				continue
			var body := CapsuleShape3D.new()
			body.radius = 0.4
			body.height = HEADROOM
			var room_for := PhysicsShapeQueryParameters3D.new()
			room_for.shape = body
			room_for.collision_mask = 1
			var spot: Vector3 = floor_hit["position"]
			room_for.transform.origin = spot + Vector3.UP * (HEADROOM * 0.5 + 0.05)
			if space.intersect_shape(room_for, 1).is_empty():
				return spot
	return top


## Which of the ROOM_TONES loops a wooden room plays: the houses take turns.
static func room_tone_of(id: StringName, rooms: Array) -> int:
	var wooden: Array[String] = []
	for room: String in rooms:
		if InteriorRoom.floor_of_room(StringName(room)) == "wood":
			wooden.append(room)
	wooden.sort()
	return wooden.find(String(id)) % ROOM_TONES


## Name of the loop only this kind of room has at `hour`, "" if it has none.
static func bed_name_of(id: StringName, hour: float) -> String:
	for part: String in ROOM_BEDS:
		if not String(id).contains(part):
			continue
		if ROOM_BEDS[part] != "inn":
			return ROOM_BEDS[part]
		if hour >= INN_EVENING.x and hour < INN_EVENING.y:
			return "inn_evening"
		return "inn_quiet" if hour >= INN_DAY.x and hour < INN_DAY.y else "inn_night"
	return ""


## One of the takes of that loop, "" if there is none yet.
static func room_bed_of(id: StringName, hour := 12.0) -> String:
	var bed := bed_name_of(id, hour)
	if bed == "":
		return ""
	var takes := 0
	while ResourceLoader.exists(ROOM_BED % [bed, takes + 1]):
		takes += 1
	return ROOM_BED % [bed, randi_range(1, takes)] if takes > 0 else ""


## The hour of the level's clock, noon where there is none.
func _hour() -> float:
	if _clock == null and get_parent() != null:
		for child in get_parent().get_children():
			if child is DayNightCycle:
				_clock = child
	return _clock.time_of_day if _clock != null else 12.0


## The hour has changed the room: the new loop comes in over the old one.
func _cross_to(id: StringName) -> void:
	var old := _room_tone
	_room_tone = _room_tail
	_room_tail = old
	_sound_room(id)
	_room_tone.volume_db = -40.0
	var fade := create_tween().set_parallel()
	fade.tween_property(_room_tone, "volume_db", 0.0, BED_FADE)
	fade.tween_property(old, "volume_db", -40.0, BED_FADE)
	fade.chain().tween_callback(old.stop)


## The sound of the place: the room's own inside, the land muffled behind it.
func _sound_room(id: StringName) -> void:
	get_tree().call_group(CreatureVoice.HUSH_GROUP, &"set_indoors", id != InteriorRoom.OUTSIDE)
	_bed_name = bed_name_of(id, _hour())
	var path := room_bed_of(id, _hour())
	if path == "" and id != InteriorRoom.OUTSIDE and InteriorRoom.floor_of_room(id) == "wood":
		path = ROOM_TONE % (room_tone_of(id, _rooms["rooms"].keys()) + 1)
	if path == "":
		_room_tone.stop()
		_room_tail.stop()
		return
	var stream := load(path) as AudioStreamOggVorbis
	stream.loop = true
	_room_tone.stream = stream
	_room_tone.volume_db = 0.0
	_room_tone.play()


func _drop_room() -> void:
	_exits.clear()
	if _room != null:
		_room.queue_free()
		_room = null


func _show_outdoors(shown: bool) -> void:
	for node in _hidden:
		node.visible = shown


## Puts the player at `spot`, looking along its -Z, with the camera behind.
func _place_player(spot: Transform3D, spring: float, ceiling: float) -> void:
	player.global_position = spot.origin + Vector3.UP * 0.05
	player.set("velocity", Vector3.ZERO)
	player.reset_physics_interpolation()
	var traversal := player.get("traversal") as PlayerTraversal
	if traversal != null:
		traversal.forget_fall()
	var yaw := MovementMath.yaw_of(-spot.basis.z)
	var visual := player.get("visual") as Node3D
	if visual != null:
		visual.rotation.y = yaw
	var rig := player.get("camera_rig") as PlayerCamera
	if rig != null:
		rig.yaw = yaw
		rig.spring_limit = spring
		rig.ceiling = ceiling
		rig.snap()


func _door_of(room: StringName, way: StringName) -> Area3D:
	if _building == null:
		return null
	for child in _building.get_children():
		if not child.is_in_group(&"way_in") or child.get_meta(&"room") != room:
			continue
		if child.get_meta(&"way", InteriorRoom.OUTSIDE) == way:
			return child as Area3D
	return null


## The way in Wren stands at; the nearest one where the houses of a corner have two side by side.
func _way_in() -> Area3D:
	var best: Area3D = null
	var nearest := INF
	for node in get_tree().get_nodes_in_group(&"way_in"):
		var area := node as Area3D
		if area == null or not area.overlaps_body(player):
			continue
		var far := area.global_position.distance_squared_to(player.global_position)
		if far < nearest:
			nearest = far
			best = area
	return best


func _on_exit(target: StringName, body: Node3D, inside: bool) -> void:
	if body != player:
		return
	_exits.erase(target)
	if inside:
		_exits.append(target)


func _fade(to: float) -> void:
	if fade_time <= 0.0:
		_shade.color.a = to
		return
	var tween := create_tween()
	tween.tween_property(_shade, "color:a", to, fade_time)
	await tween.finished


## The leaf is heard as it opens before the fade, and as it shuts behind Wren.
func _door_player(what: String, takes: int) -> AudioStreamPlayer:
	var stream := AudioStreamRandomizer.new()
	for i in takes:
		stream.add_stream(-1, load(DOOR_SOUND % [what, i + 1]))
	var out := AudioStreamPlayer.new()
	out.stream = stream
	out.bus = &"SFX"
	add_child(out)
	return out


func _build_screen() -> void:
	var layer := CanvasLayer.new()
	layer.name = "Screen"
	layer.layer = 50
	add_child(layer)
	_prompt = PromptSlip.new()
	_prompt.name = "Prompt"
	_prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	# Above the HUD's own prompt and hint.
	_prompt.offset_top = -196.0
	_prompt.offset_bottom = -150.0
	_prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_prompt.hide()
	layer.add_child(_prompt)
	_shade = ColorRect.new()
	_shade.name = "Shade"
	_shade.color = Color(0.09, 0.06, 0.04, 0.0)
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_shade)
