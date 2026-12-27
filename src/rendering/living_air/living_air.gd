## The living air on a real land of the game, on and off from the outside.
##
## `LivingAir.apply(world)` hangs it on a running land, `LivingAir.remove(world)` takes it off and
## leaves everything as it was. `LivingAir.follow_quality` is what a land calls: on with the medium
## and high quality, off with the low one. TO TURN IT OFF for a land write `"on": false` in
## `data/<land>.json`; for one run of the game add `-- --no-living-air`. While on, it turns
## off what would show the same thing twice: shafts of light, cards of mist, the plain fog of the
## engine, its `--god-rays` and, if `cloud_on_ground` is not zero, the painted shadows of the
## clouds. Rooms have an environment of their own: there the air steps aside.
##
## How it was made and measured: docs/TECNICHE.md, "Aria con volume"; prototypes/aria-viva/.
class_name LivingAir
extends Node

## The air is on: from the next frames it can be seen.
signal started

const NAME := "LivingAir"
const Ground := preload("ground_top.gd")
const Settings := preload("air_settings.gd")
const Flow := preload("land_flow.gd")
const Effect := preload("living_air_effect.gd")
const Fog := preload("heavy_air.gd")
const OFF_ARGUMENT := "--no-living-air"
const CLOUDS := ^"CloudShadows"
const SESSION := ^"/root/GameSession"
## Seconds between two readings of the clock of the game, as often as the clock itself moves.
const EVERY := 0.2
const SHADOW_SETTING := "rendering/lights_and_shadows/directional_shadow/size"
## Frames given to a new land to have its terrain.
const GROUND_TRIES := 120
## What we write on the environment of the land.
const KEPT: Array[StringName] = [&"fog_enabled", &"volumetric_fog_enabled"]
## Darkening of CloudShadows under a high sun (its MAX_STRENGTH): tells how high the sun is.
const CLOUDS_FULL := 0.6

## A script to use in place of the effect: only for the tools (`scatti.gd`).
static var effect_instead: GDScript

var ground: Ground
var settings: Settings
## The LivingAirEffect in use, and HeavyAir on this land (null while off, or if it is missing).
var effect: CompositorEffect
var flow: Flow
## The last reading of the game, see `AirSettings.read`.
var air: Dictionary = {}

var _world: Node3D
var _holder: WorldEnvironment
var _environment: Environment
var _saved: Dictionary = {}
var _had_compositor := false
var _shadow_size: Variant
var _outdoors := true
var _wait := 0.0
var _reads_ground := false
var _tries := 0
var _floor := NAN
var _floor_at := Vector3.INF


## On or off as the quality of the picture wants. Every land with an air file may call it, also many
## times; the file and the command line can keep it off.
static func follow_quality(world: Node3D, high: bool) -> void:
	if not high:
		remove(world)
	elif is_wanted(world):
		apply(world)


## True where the air has a renderer to run on, a file for this land and nobody turned it off.
static func is_wanted(world: Node3D) -> bool:
	if RenderingServer.get_rendering_device() == null:
		return false
	if RenderingServer.get_current_rendering_method() != "forward_plus":
		return false
	if OFF_ARGUMENT in OS.get_cmdline_user_args():
		return false
	var found := Settings.for_world(world)
	return found != null and bool(found.get("data").get("on", false))


## Hangs the air on a running land and returns it, or null if this land cannot have it: no air
## file, no terrain, no effect, another renderer. Asking twice gives the same one.
static func apply(world: Node3D) -> Node:
	var there := world.get_node_or_null(NAME)
	if there != null:
		return there
	var made := new()
	made.name = NAME
	if not made._can_start(world):
		made.free()
		return null
	world.add_child(made)
	return made


## Takes the air off a land and puts back all it had turned off, at once.
static func remove(world: Node3D) -> void:
	var there := world.get_node_or_null(NAME)
	if there == null:
		return
	there.call("_stop")
	world.remove_child(there)
	there.queue_free()


## True once the ground is known and the air draws.
func is_on() -> bool:
	return effect != null


## Lays the fog anew around the camera, as this hour should have it, and lets it run downhill for
## a few frames. For a journey to a far place, a jump of the clock, a new number.
func settle() -> void:
	if effect == null:
		return
	_floor = NAN
	_read()
	effect.call("cut")
	if flow != null:
		flow.settle(air)


## True when the fog has finished running to its place after `settle` or after the start.
func is_settled() -> bool:
	return flow == null or flow.is_settled()


func _init() -> void:
	# After the clock of the game, that writes its fog in the same frame.
	process_priority = 100


func _ready() -> void:
	ground = Ground.new()
	ground.name = "AirGround"
	ground.with_flow = true
	add_child(ground)


func _process(delta: float) -> void:
	if not _reads_ground:
		_read_ground()
		return
	if effect == null:
		if ground.is_built() and _clock_is_ready():
			_start()
		return
	_match_shadow_size()
	var outdoors := _holder.environment == _environment
	if outdoors != _outdoors:
		# In a room the air of the land is off: its layers and its fog know nothing of walls.
		_outdoors = outdoors
		effect.call("show", outdoors)
	if not outdoors:
		return
	_silence_fog()
	var numbers: Object = effect.get("settings")
	numbers.set("time", float(numbers.get("time")) + delta)
	if flow != null:
		flow.drive(_world, delta, air)
	_wait -= delta
	if _wait <= 0.0:
		_wait = EVERY
		_read()


## A land that has just been built has the regions of its terrain only some frames later.
func _read_ground() -> void:
	_reads_ground = ground.setup(_world, settings.data["water"])
	_tries += 1
	if not _reads_ground and _tries >= GROUND_TRIES:
		push_warning("LivingAir: this land has no terrain to read")
		set_process(false)


func _exit_tree() -> void:
	_stop()


func _can_start(world: Node3D) -> bool:
	if RenderingServer.get_current_rendering_method() != "forward_plus":
		push_warning("LivingAir: only with the forward_plus renderer")
		return false
	settings = Settings.for_world(world)
	if settings == null:
		push_warning("LivingAir: no air file for this land")
		return false
	_world = world
	_environment = world.get("environment")
	for node: WorldEnvironment in world.find_children("*", "WorldEnvironment", true, false):
		if node.environment == _environment:
			_holder = node
	return _holder != null and world.get("sun") is DirectionalLight3D


## The clock turns `--god-rays` on when it loads its keys: before that there is nothing to save.
func _clock_is_ready() -> bool:
	var clock := _world.get_node_or_null(NodePath(settings.data["clock_nodes"]["clock"]))
	return (
		clock == null or not clock.is_processing() or not (clock.get("_keys") as Array).is_empty()
	)


func _start() -> void:
	_save()
	for path: String in settings.data["off"]["nodes"]:
		var node := _world.get_node_or_null(NodePath(path)) as Node3D
		if node != null:
			node.hide()
	_silence_fog()
	_match_shadow_size()
	_read_air()
	_start_flow()
	var made: CompositorEffect = _effect_script().new()
	made.set("quality", int(settings.data["quality"]))
	if flow != null:
		made.set("heavy", flow.air)
	effect = made
	_read()
	if _holder.compositor == null:
		_holder.compositor = Compositor.new()
	made.call("attach", _holder.compositor, _world.get("sun"))
	started.emit()


func _effect_script() -> GDScript:
	return effect_instead if effect_instead != null else Effect


## The flowing fog: if it does not start, there is none.
func _start_flow() -> void:
	var made := Flow.new()
	if made.setup(Fog, ground, settings.data["flow"], air):
		flow = made
	else:
		push_warning("LivingAir: HeavyAir does not start, no low fog")
		made.release()


## The land climbs and falls by a hundred metres and more: the height from which the low air is
## measured goes with the bottom of the valley around the camera, slowly enough not to be seen.
func _read_air() -> void:
	air = settings.read(_world)
	var spec: Dictionary = settings.data["air"]
	var eye: Vector3 = ground.eye()
	var reach := float(spec["floor_reach_m"])
	var now := ground.floor_around(eye, reach, float(spec["floor_share"]))
	var slow := 1.0 - exp(-EVERY / float(spec["floor_follow_s"]))
	# A jump of the eye (a journey, a cut) takes the new valley at once, or it would start in fog.
	var jumped := not is_nan(_floor) and eye.distance_to(_floor_at) > reach * 0.5
	_floor = now if jumped or is_nan(_floor) else lerpf(_floor, now, slow)
	_floor_at = eye
	air["floor_y"] = _floor
	if jumped and flow != null:
		flow.settle(air)


## Hour, sun, wind and rain of the game, then what the file of the land says of the effect.
func _read() -> void:
	_read_air()
	var numbers: Object = effect.get("settings")
	numbers.call("take_land", air)
	var own: Dictionary = settings.effect_numbers(air)
	var sky := _environment.sky.sky_material as ShaderMaterial if _environment.sky else null
	if sky != null:
		for name: StringName in [&"cloud_coverage", &"cloud_place"]:
			if own.has(name):
				continue
			var value: Variant = sky.get_shader_parameter(name)
			if value != null:
				own[name] = value
	var clouds := _cloud_shadows()
	if clouds != null:
		# As much as the game would have darkened the ground at this hour.
		var shown: Variant = (clouds.material_override as ShaderMaterial).get_shader_parameter(
			"strength"
		)
		var share := clampf(float(shown) / CLOUDS_FULL, 0.0, 1.0) if shown != null else 1.0
		own[&"cloud_on_ground"] = float(own.get(&"cloud_on_ground", 0.0)) * share
		_hide_clouds(clouds)
	numbers.call("take", own)


func _cloud_shadows() -> GeometryInstance3D:
	return _world.get_node_or_null(CLOUDS) as GeometryInstance3D


## The clock shows and hides this node by itself at every tick: its layers are ours to empty.
func _hide_clouds(clouds: GeometryInstance3D) -> void:
	if float(settings.data["effect"].get("cloud_on_ground", 0.0)) <= 0.0:
		return
	if not _saved["layers"].has(clouds):
		_saved["layers"][clouds] = clouds.layers
	clouds.layers = 0


## Presets turn the fog back on whenever they are applied. A scene of the story may close the view
## with a fog of its own (the ring of the leshy): that one is part of the game and stays.
func _silence_fog() -> void:
	var off: Dictionary = settings.data["off"]
	if off["god_rays"] and _environment.volumetric_fog_enabled:
		_environment.volumetric_fog_enabled = false
	if not off["engine_fog"]:
		return
	var story := (
		_environment.fog_mode == Environment.FOG_MODE_DEPTH
		and _environment.fog_depth_end < float(off["story_fog_end"])
	)
	if _environment.fog_enabled != story:
		_environment.fog_enabled = story


func _save() -> void:
	_saved = {"environment": {}, "shown": {}, "layers": {}}
	for key in KEPT:
		_saved["environment"][key] = _environment.get(key)
	for path: String in settings.data["off"]["nodes"]:
		var node := _world.get_node_or_null(NodePath(path)) as Node3D
		if node != null:
			_saved["shown"][node] = node.visible
	_had_compositor = _holder.compositor != null
	_shadow_size = ProjectSettings.get_setting(SHADOW_SETTING)


## The effect looks for the shadow map by the size written in the project, but each land and each
## quality sets its own: for as long as the air is on the project says the true one. Never saved
## to disk. A wrong size here would change the shadows of the game.
func _match_shadow_size() -> void:
	var size := _land_shadow_size()
	if int(ProjectSettings.get_setting(SHADOW_SETTING)) != size:
		ProjectSettings.set_setting(SHADOW_SETTING, size)


func _land_shadow_size() -> int:
	# 2048 is the size of every land under the high quality.
	if _world.get("high_quality") == false:
		return 2048
	var session := get_node_or_null(SESSION)
	var graphics: Variant = session.get("graphics") if session != null else null
	if graphics is Object and (graphics as Object).has_method("shadow_map_size"):
		return int((graphics as Object).call("shadow_map_size", _world))
	var own: Variant = _world.get("shadow_map_size")
	return int(own) if own != null else 4096


func _stop() -> void:
	if effect == null:
		return
	effect.call("detach", _holder.compositor)
	if not _had_compositor and _holder.compositor.compositor_effects.is_empty():
		_holder.compositor = null
	for key: StringName in _saved["environment"]:
		_environment.set(key, _saved["environment"][key])
	for node: Node3D in _saved["shown"]:
		if is_instance_valid(node):
			node.visible = _saved["shown"][node]
	for node: VisualInstance3D in _saved["layers"]:
		if is_instance_valid(node):
			node.layers = _saved["layers"][node]
	ProjectSettings.set_setting(SHADOW_SETTING, _shadow_size)
	# In this order: who reads goes before what it reads.
	effect = null
	if flow != null:
		flow.release()
		flow = null
