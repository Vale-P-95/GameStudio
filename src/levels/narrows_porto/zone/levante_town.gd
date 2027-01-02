## The little town east of the salt pans, as a greybox (D-142). From the streets of the harbour
## nobody sees it, and only the line of its cliffs is there. From where the sea is open (beach,
## tower, raft), from the salt pans and the heath its masses are drawn, with nothing to walk on.
## The whole town comes up before she gets there.
## Everything is read and built off the main thread, from data/cittadina_grigio.json, written by
## tools/blender/narrows_porto/zone/cittadina.py.
class_name LevanteTown
extends Node3D

## It has gone from one of STATES to another.
signal changed(state: State)

enum State { AWAY, MASSES, WHOLE }

const PLAN := "res://src/levels/narrows_porto/data/cittadina_grigio.json"
const PIECES := "cittadina"
## The pieces of the horizon: drawn from everywhere, whatever the state.
const ALWAYS := "sempre"
## Nobody walks on water: what lies under it holds her.
const WATER := "acqua"
## Nor is she stopped by smoke, which is seen through.
const SMOKE := "fumo"
## What of the plan hides the rest: boxes smaller than houses and terraces, with an account of their
## own. The harbour has used up its own (see HarbourOccluders.ALL).
const SCREENS := "schermi"
const LOOK_EVERY := 10

## The whole town is there when she is in one of these, its masses when she is in one of those.
@export var whole_from: Array[AABB] = []
@export var masses_from: Array[AABB] = []
## Nobody gets in here without the ground being ready: the game waits for it.
@export var ground := AABB()
## How far out of a room (m) she has to go before what it asked for is taken away.
@export var slack := 6.0
@export var tints: Dictionary[String, Color] = {}
## The sound of her steps on what is not stone, by material.
@export var floors: Dictionary[String, String] = {}

## Who it comes up for.
var walker: Node3D
var state := State.AWAY
## Gives a tint its material, sea and all: set by the level.
var paint: Callable

var _holder: Node3D
var _task := -1
var _coming := State.AWAY
var _made: Node3D
var _ticks := 0


func _physics_process(_delta: float) -> void:
	if walker == null:
		return
	if ground.has_point(walker.global_position) and state != State.WHOLE:
		bring(State.WHOLE)
		return
	_ticks += 1
	if _ticks % LOOK_EVERY == 0:
		look_from(walker.global_position)


func _process(_delta: float) -> void:
	if _task >= 0 and WorkerThreadPool.is_task_completed(_task):
		_take_in()


func _exit_tree() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		_made.free()


## Draws the line of the cliffs, once: it stays.
func raise_skyline(pieces: Array) -> void:
	var tools: Dictionary[String, SurfaceTool] = {}
	for piece: Dictionary in pieces:
		if piece.has(ALWAYS):
			_add_drawn(tools, piece["materiale"], NarrowsPorto._faces_of(piece))
	var skyline := Node3D.new()
	skyline.name = "Skyline"
	_draw(skyline, tools)
	_dress(skyline)
	add_child(skyline)


## What there should be for someone at `at`, now that it is in `now`.
func wanted_at(at: Vector3, now := State.AWAY) -> State:
	if _is_in(whole_from, at, slack if now == State.WHOLE else 0.0):
		return State.WHOLE
	if _is_in(masses_from, at, slack if now != State.AWAY else 0.0):
		return State.MASSES
	return State.AWAY


## Begins to bring what belongs to `at`, or takes it away.
func look_from(at: Vector3) -> void:
	if _task >= 0:
		return
	var wanted := wanted_at(at, state)
	if wanted == state:
		return
	if wanted == State.AWAY:
		_replace(null, State.AWAY)
		return
	_coming = wanted
	_task = WorkerThreadPool.add_task(_make.bind(wanted), false, "Levante")


## Brings it at once, and waits for it.
func bring(wanted: State) -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_take_in()
	if state == wanted:
		return
	_coming = wanted
	if wanted == State.AWAY:
		_replace(null, wanted)
		return
	_make(wanted)
	_replace(_made, wanted)


func _take_in() -> void:
	WorkerThreadPool.wait_for_task_completion(_task)
	_task = -1
	_replace(_made, _coming)


func _replace(made: Node3D, now: State) -> void:
	if _holder != null:
		_holder.queue_free()
	_holder = made
	_made = null
	state = now
	if made != null:
		_dress(made)
		add_child(made)
	changed.emit(now)


func _dress(made: Node3D) -> void:
	for drawn: MeshInstance3D in made.find_children("*", "MeshInstance3D", false, false):
		var tint: Color = tints.get(drawn.get_meta(&"material"), Color.GRAY)
		drawn.material_override = paint.call(tint) if tint.a == 1.0 else _veil(tint)


static func _veil(tint: Color) -> StandardMaterial3D:
	var veil := StandardMaterial3D.new()
	veil.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	veil.albedo_color = tint
	return veil


static func _is_in(rooms: Array[AABB], at: Vector3, more: float) -> bool:
	return rooms.any(func(room: AABB) -> bool: return room.grow(more).has_point(at))


## Off the main thread: touches nothing that is in the tree.
func _make(wanted: State) -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PLAN))
	var tools: Dictionary[String, SurfaceTool] = {}
	var bodies: Dictionary[String, StaticBody3D] = {}
	var made := Node3D.new()
	made.name = "Masses" if wanted == State.MASSES else "Whole"
	for piece: Dictionary in plan[PIECES]:
		if wanted == State.MASSES and not piece.has("lontano"):
			continue
		var faces := NarrowsPorto._faces_of(piece)
		if wanted == State.WHOLE and not piece.get("materiale", "") in [WATER, SMOKE]:
			_add_solid(made, bodies, piece, faces)
		if piece.has("materiale") and not piece.has(ALWAYS):
			_add_drawn(tools, piece["materiale"], faces)
	_draw(made, tools)
	if wanted == State.WHOLE:
		made.add_child(_screens_of(plan[SCREENS]))
	_made = made


static func _screens_of(boxes: Array) -> OccluderInstance3D:
	var corners := PackedVector3Array()
	var faces := PackedInt32Array()
	for box: Dictionary in boxes:
		var first := corners.size()
		var at: Array = box["vertici"]
		for i in range(0, at.size(), 3):
			corners.append(Vector3(at[i], at[i + 1], at[i + 2]))
		for i: int in box["facce"]:
			faces.append(first + i)
	var shape := ArrayOccluder3D.new()
	shape.set_arrays(corners, faces)
	var screens := OccluderInstance3D.new()
	screens.name = "Screens"
	screens.occluder = shape
	return screens


static func _add_drawn(
	tools: Dictionary[String, SurfaceTool], material: String, faces: PackedVector3Array
) -> void:
	if not tools.has(material):
		tools[material] = SurfaceTool.new()
		tools[material].begin(Mesh.PRIMITIVE_TRIANGLES)
		tools[material].set_smooth_group(-1)
	for at in faces:
		tools[material].add_vertex(at)


static func _draw(made: Node3D, tools: Dictionary[String, SurfaceTool]) -> void:
	for material: String in tools:
		tools[material].generate_normals()
		var drawn := MeshInstance3D.new()
		drawn.name = "Town_" + material
		drawn.mesh = tools[material].commit()
		drawn.set_meta(&"material", material)
		made.add_child(drawn)


func _add_solid(
	made: Node3D,
	bodies: Dictionary[String, StaticBody3D],
	piece: Dictionary,
	faces: PackedVector3Array
) -> void:
	var is_step := piece.has("gradino")
	var sound: String = floors.get(piece.get("materiale", ""), "stone")
	var title := "Steps" if is_step else "Solid_" + sound
	if not bodies.has(title):
		var body := StaticBody3D.new()
		body.name = title
		body.collision_layer = NarrowsPorto.STEP_LAYER if is_step else NarrowsPorto.WORLD_LAYER
		body.collision_mask = 0
		body.set_meta(&"floor", sound)
		made.add_child(body)
		bodies[title] = body
	var shape := CollisionShape3D.new()
	shape.name = piece["nome"]
	if piece["concavo"]:
		var hollow := ConcavePolygonShape3D.new()
		hollow.set_faces(faces)
		shape.shape = hollow
	else:
		var hull := ConvexPolygonShape3D.new()
		hull.points = faces
		shape.shape = hull
	bodies[title].add_child(shape, true)
