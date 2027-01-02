## Says when the eye is near enough to a room to need the real one instead of its pictures
## (RoomPhoto), and reads its model and its light from the disk meanwhile, without stopping the
## game. Away from it neither is in memory.
class_name RoomSwap
extends Node

signal came(model: PackedScene, layers: TextureLayered)
signal left
## After `came`, when the eye is already there or a tool is waiting.
signal hurried

## Nearer than this (m) the real room is needed even if the disk is late: the game waits for it.
## It happens only when the eye jumps there.
const AT_ONCE := 5.0

var model_path := ""
var layers_path := ""
## The room (world).
var box := AABB()
## How fast the eye can come (m/s): Wren at a run.
var fastest := 6.0
var wanted := false

var _here := false
var _reading := false


func _ready() -> void:
	# The tools that ask for the full textures want the real room too, and before them.
	add_to_group(NearTextures.GROUP)


func _exit_tree() -> void:
	if _reading:
		# An answer nobody collects would stay in memory.
		_collect()


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var distance := NearTextures.distance_to(box, camera.global_position)
	wanted = NearTextures.wants(distance, fastest, wanted)
	if _here:
		if not wanted:
			let_go()
	elif wanted and distance < AT_ONCE:
		fetch_now()
	elif _reading:
		if _has_read():
			_give()
	elif wanted:
		_ask()


## Brings the real room at once, without waiting for the eye to come near.
func fetch_now() -> void:
	wanted = true
	if not _here:
		if not _reading:
			_ask()
		_give()
	if _here:
		hurried.emit()


func let_go() -> void:
	_here = false
	left.emit()


func is_here() -> bool:
	return _here


func _ask() -> void:
	ResourceLoader.load_threaded_request(model_path)
	ResourceLoader.load_threaded_request(layers_path)
	_reading = true


func _has_read() -> bool:
	for path: String in [model_path, layers_path]:
		if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return false
	return true


func _give() -> void:
	var read := _collect()
	var model := read[0] as PackedScene
	var layers := read[1] as TextureLayered
	if model == null or layers == null:
		push_error("RoomSwap: %s or %s does not load" % [model_path, layers_path])
		# The pictures stay, and the disk is not asked again at every frame.
		set_process(false)
		return
	if wanted:
		_here = true
		came.emit(model, layers)


func _collect() -> Array[Resource]:
	_reading = false
	return [
		ResourceLoader.load_threaded_get(model_path), ResourceLoader.load_threaded_get(layers_path)
	]
