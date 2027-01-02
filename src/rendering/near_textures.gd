## Textures held in full only while the eye is near the place that wears them. From farther off the
## graphics card would pick their small levels anyway: a small copy of those (made by
## tools/pipelines/copie_lontane.py, in the folder FAR_FOLDER next to the original) stays in memory,
## and the picture is the same. So nothing is ever missing: if the disk is late, a wall is only
## less sharp for a moment.
##
## Add it under the place, set `box`, and call wear() for each texture of each material.
class_name NearTextures
extends Node

const GROUP := &"near_textures"
const FAR_FOLDER := "lontano"
## From this far (m) a copy 512 pixels wide is as sharp as a screen of 1440 lines can show, on a
## texture that covers up to three metres.
const SEEN := 8.0
## Time (s) left to the disk before the eye gets there.
const LEAD := 2.0
## They are let go this much farther (m) than they are asked for, so that walking to and fro on the
## edge does not read them again and again.
const MARGIN := 6.0


## One texture, and every material that wears it.
class Worn:
	var path := ""
	var far: Texture2D
	var full := false
	## It did not load: the small copy stays.
	var broken := false
	var materials: Array[ShaderMaterial] = []
	var parameters: Array[StringName] = []

	func show(texture: Texture2D) -> void:
		full = texture != far
		for i in materials.size():
			materials[i].set_shader_parameter(parameters[i], texture)


## The place that wears them (world).
var box := AABB()
## How fast the eye can come (m/s): Wren at a run.
var fastest := 6.0
## Whether they are wanted in full now.
var wanted := false

var _worn: Dictionary[String, Worn] = {}
## The one the disk is reading.
var _asked: Worn


func _ready() -> void:
	add_to_group(GROUP)


func _exit_tree() -> void:
	if _asked != null:
		# An answer nobody collects would stay in memory.
		ResourceLoader.load_threaded_get(_asked.path)
		_asked = null


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera != null:
		wanted = wants(distance_to(box, camera.global_position), fastest, wanted)
	_step()


## Gives `material` the texture at `path`: the small copy now and the full one when the eye is
## near. A texture without a small copy is given as it is, once and for all.
func wear(material: ShaderMaterial, parameter: StringName, path: String) -> void:
	var small := far_path(path)
	if not ResourceLoader.exists(small):
		material.set_shader_parameter(parameter, load(path))
		return
	if not _worn.has(path):
		_worn[path] = Worn.new()
		_worn[path].path = path
		_worn[path].far = load(small)
	var worn := _worn[path]
	worn.materials.append(material)
	worn.parameters.append(parameter)
	material.set_shader_parameter(parameter, worn.far)


## Lets go of all it was given, the small copies too: who wore them is gone. What the disk is still
## reading is thrown away when it comes.
func forget() -> void:
	_worn.clear()


## How many textures are held in full, and how many could be.
func held() -> Vector2i:
	var full := 0
	for worn: Worn in _worn.values():
		full += int(worn.full)
	return Vector2i(full, _worn.size())


## Reads them all at once, without waiting: for the tools that measure or take pictures.
func fetch_now() -> void:
	wanted = true
	for worn: Worn in _worn.values():
		if not worn.full and worn != _asked:
			worn.show(load(worn.path))


## Where the small copy of the texture at `path` is.
static func far_path(path: String) -> String:
	return path.get_base_dir().path_join(FAR_FOLDER).path_join(path.get_file())


## Distance (m) from `at` to the nearest point of `place`, 0 inside.
static func distance_to(place: AABB, at: Vector3) -> float:
	return at.distance_to(at.clamp(place.position, place.end))


## Whether an eye `distance` metres away, that can come at `speed`, needs them in full.
static func wants(distance: float, speed: float, already: bool) -> bool:
	return distance < SEEN + speed * LEAD + (MARGIN if already else 0.0)


## One thing at each frame: reading, giving and letting go are spread, so that none is felt.
func _step() -> void:
	if _asked != null:
		var status := ResourceLoader.load_threaded_get_status(_asked.path)
		if status == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return
		var texture := ResourceLoader.load_threaded_get(_asked.path) as Texture2D
		if texture == null:
			_asked.broken = true
			push_error("NearTextures: %s does not load" % _asked.path)
		elif wanted:
			_asked.show(texture)
		_asked = null
		return
	for worn: Worn in _worn.values():
		if worn.broken or worn.full == wanted:
			continue
		if not wanted:
			worn.show(worn.far)
		elif ResourceLoader.load_threaded_request(worn.path) == OK:
			_asked = worn
		else:
			worn.broken = true
			push_error("NearTextures: %s cannot be read" % worn.path)
		return
