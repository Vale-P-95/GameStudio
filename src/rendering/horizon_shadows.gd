## Long shadows of the sun at any distance for a land, from a map seen from above (see
## HorizonShadowMap). Off unless asked: the land adds the node with `false`, and nothing changes
## until `set_enabled(true)` or the `--horizon-shadows` user argument.
##
## Switching on takes a few seconds without stopping the game: HorizonScan walks the land a slice
## a frame, HorizonField is composed on another thread, then the shaders of ground, grass, trees,
## stones and houses learn to read the map (HorizonShadowCode), one a frame. Until all is ready the
## picture is the usual one; after that Godot's shadow reaches only [member shadow_reach] metres
## and the map does the rest.
class_name HorizonShadows
extends Node

enum Stage { OFF, SCAN, COMPOSE, DRESS, ON }

const Scan := preload("res://src/rendering/horizon_scan.gd")
const ARGUMENT := "--horizon-shadows"
## Cells on the side of the field and of the map.
const SIDE := 1024
## Where Godot's own shadow starts to fade, as a share of its reach.
const NEAR_FADE := 0.85
## Seconds between two looks at the shader of the terrain, which others rewrite too.
const LOOK_EVERY := 0.5
## Longest slice of work in a frame: this many microseconds, or this share of a slow frame.
const SLICE := 2500
const SLICE_SHARE := 0.15

## How far Godot's own shadow reaches while the map is in use (m).
@export var shadow_reach := 60.0

var map: HorizonShadowMap
## Instances found in the land, milliseconds from the switch to the first shadow, and the longest
## slice of work in between, for the measures.
var occluders := 0
var build_ms := 0
var longest_slice_ms := 0.0

var _start_on := false
var _stage := Stage.OFF
var _world: StillmereWorld
var _normal_reach := 0.0
var _started := 0
var _next_look := 0.0
var _scan: Scan
var _field: HorizonField
var _task := -1
var _to_dress: Array[Shader] = []
var _dressed: Array[Shader] = []


func _init(on := false) -> void:
	name = "HorizonShadows"
	_start_on = on
	set_process(false)


func _ready() -> void:
	_world = get_parent() as StillmereWorld
	# Godot turns processing on at ready for any script with _process: off again until in use.
	set_process(false)
	if _start_on or ARGUMENT in OS.get_cmdline_user_args():
		# The land is still being built: trees and dressing come after this node.
		if not _world.is_node_ready():
			await _world.ready
		set_enabled(true)


## True from the switch on, also while the map is still being prepared (see `is_live`).
func is_enabled() -> bool:
	return _stage != Stage.OFF


## True when the long shadows are in the picture.
func is_live() -> bool:
	return _stage == Stage.ON


## Switches the technique on or off at run time. Returns false, leaving the land as it was, when
## there is no compute or the terrain shader has changed.
func set_enabled(on: bool) -> bool:
	if on == is_enabled():
		return true
	if not on:
		_switch_off()
		return true
	var material := _world.terrain.material
	if material.shader_override == null or RenderingServer.get_rendering_device() == null:
		return false
	var code: String = material.shader_override.code
	if not HorizonShadowCode.fits(code) and not code.contains(HorizonShadowCode.INCLUDE):
		push_warning("HorizonShadows: the terrain shader changed, shadows stay as they were")
		return false
	_started = Time.get_ticks_msec()
	longest_slice_ms = 0.0
	var skipped: Array[Node] = [_world.terrain, _world.player]
	skipped.append_array(_world.ground.grass)
	var shown: Array[Node] = []
	shown.append_array(_world._outdoors())
	_scan = Scan.new(_world, skipped, shown)
	map = HorizonShadowMap.new()
	map.name = "Map"
	map.size = SIDE
	map.cell = _world.layout.terrain_size() / SIDE
	map.takeover = Vector2(shadow_reach * 0.67, shadow_reach * NEAR_FADE)
	add_child(map)
	_follow_sun()
	_stage = Stage.SCAN
	set_process(true)
	return true


## Tells the horizon shadows of a land, if it has any in use, that a shader is now worn there: the
## techniques that swap shaders at run time (MeadowShade, CanopyVolume) call it at every swap, so
## that they can be switched in any order.
static func adopt(land: Node, shader: Shader) -> void:
	for node: Node in land.get_children():
		if node is HorizonShadows:
			(node as HorizonShadows)._adopt(shader)


func _adopt(shader: Shader) -> void:
	match _stage:
		Stage.SCAN:
			_scan.shaders[shader] = true
		Stage.COMPOSE, Stage.DRESS:
			if not _to_dress.has(shader):
				_to_dress.append(shader)
		Stage.ON:
			_dress(shader)


func _process(delta: float) -> void:
	var before := Time.get_ticks_usec()
	match _stage:
		Stage.SCAN:
			if _scan.work(maxi(SLICE, int(delta * 1000000.0 * SLICE_SHARE))):
				_compose()
		Stage.COMPOSE:
			if WorkerThreadPool.is_task_completed(_task):
				_take_field()
		Stage.DRESS:
			_follow_sun()
			if not _to_dress.is_empty():
				_dress(_to_dress.pop_back())
			elif map.has_map():
				_go_live()
		Stage.ON:
			_follow_sun()
			_hold_reach()
			_next_look -= delta
			if _next_look <= 0.0:
				_next_look = LOOK_EVERY
				_patch_ground()
			return
	longest_slice_ms = maxf(longest_slice_ms, (Time.get_ticks_usec() - before) / 1000.0)


## Does at once what is left to prepare, stopping the game: for a loading screen and for tools.
## The first map still takes a few frames.
func finish() -> void:
	if _stage == Stage.SCAN:
		while not _scan.work(SLICE):
			pass
		_compose()
	if _stage == Stage.COMPOSE:
		_take_field()
	while not _to_dress.is_empty():
		_dress(_to_dress.pop_back())


## Hands the field to another thread.
func _compose() -> void:
	occluders = _scan.occluders
	_to_dress.assign(_scan.shaders.keys())
	for ring: GrassRing in _world.ground.grass:
		for paint in ring.materials():
			if paint != null and not paint.shader in _to_dress:
				_to_dress.append(paint.shader)
	_field = HorizonField.new(SIDE, map.cell)
	var heights := _heights()
	var width := roundi(sqrt(heights.size()))
	_task = WorkerThreadPool.add_task(
		_field.compose.bind(heights, width, _scan.jobs), false, "HorizonField"
	)
	_scan = null
	_stage = Stage.COMPOSE


func _take_field() -> void:
	WorkerThreadPool.wait_for_task_completion(_task)
	_task = -1
	map.setup(_field.packed, _field.max_height)
	_field = null
	_stage = Stage.DRESS


## The heights of the terrain, one a metre, as the plugin keeps them.
func _heights() -> PackedFloat32Array:
	var whole: Image = _world.terrain.data.layered_to_image(Terrain3DRegion.TYPE_HEIGHT)
	var side := int(_world.layout.terrain_size())
	if whole != null and whole.get_size() == Vector2i(side, side):
		whole.convert(Image.FORMAT_RF)
		return whole.get_data().to_float32_array()
	# A land with missing regions: ask point by point, on a coarser grid.
	var heights := PackedFloat32Array()
	var width := side / 4
	for z in width:
		for x in width:
			heights.append(_world.height_at(x * 4.0 - side * 0.5, z * 4.0 - side * 0.5))
	return heights


func _dress(shader: Shader) -> void:
	var code := shader.code
	var dressed := HorizonShadowCode.dressed(code)
	if dressed != code:
		HorizonShadowMap.declare()
		shader.code = dressed
		_dressed.append(shader)


func _go_live() -> void:
	_patch_ground()
	_normal_reach = _world.sun.directional_shadow_max_distance
	_world.sun.directional_shadow_max_distance = shadow_reach
	map.show_map(true)
	build_ms = Time.get_ticks_msec() - _started
	_stage = Stage.ON


## GroundMemory writes the terrain shader anew at every change of quality.
func _patch_ground() -> void:
	var shader: Shader = _world.terrain.material.shader_override
	if shader != null and HorizonShadowCode.fits(shader.code):
		shader.code = HorizonShadowCode.patched(shader.code)


## A sun that is hidden or spent gives no shadow: the map rests.
func _follow_sun() -> void:
	if _world.sun.is_visible_in_tree() and _world.sun.light_energy > 0.0:
		map.set_sun(_world.sun.global_basis.z)


## The day cycle writes the land's own reach when it loads.
func _hold_reach() -> void:
	if not is_equal_approx(_world.sun.directional_shadow_max_distance, shadow_reach):
		_normal_reach = _world.sun.directional_shadow_max_distance
		_world.sun.directional_shadow_max_distance = shadow_reach


func _switch_off() -> void:
	set_process(false)
	_scan = null
	if _task >= 0:
		_field.stop = true
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
	_field = null
	if _stage == Stage.ON and is_instance_valid(_world.sun):
		_world.sun.directional_shadow_max_distance = _normal_reach
	_stage = Stage.OFF
	remove_child(map)  # full light for every shader before their code changes
	map.queue_free()
	map = null
	_to_dress.clear()
	for shader in _dressed:
		shader.code = HorizonShadowCode.unpatched(shader.code)
	_dressed.clear()
	if is_instance_valid(_world.terrain) and _world.terrain.material != null:
		var ground: Shader = _world.terrain.material.shader_override
		if ground != null and ground.code.contains(HorizonShadowCode.INCLUDE):
			ground.code = HorizonShadowCode.unpatched(ground.code)


func _exit_tree() -> void:
	# The shaders are shared with the other lands: they must not keep reading a map that is gone.
	if is_enabled():
		_switch_off()
