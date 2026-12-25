## The living air on a real land of the game, on and off from the outside.
##
## `LivingAir.apply(world)` hangs it on a running land, `LivingAir.remove(world)` takes it off and
## leaves everything as it was. Off by default: nothing in the game calls it. While on, it turns
## off what would show the same thing twice: shafts of light, cards of mist, the plain fog of the
## engine and its `--god-rays`. Rooms have an environment of their own: there the air steps aside.
##
## The volume (`../volume/`) and the flowing fog (`../flusso/`) are loaded at run time. Without the
## volume `apply` changes nothing and returns null; without the flow the mist lies still.
class_name LivingAir
extends Node

## The air is on: from the next frames it can be seen.
signal started

const NAME := "LivingAir"
const Ground := preload("ground_top.gd")
const Settings := preload("air_settings.gd")
const Flow := preload("land_flow.gd")
const Fill := preload("land_fill.gd")
const VOLUME := "volume/air_volume.gd"
const INPUTS := "volume/air_inputs.gd"
const FLOW := "flusso/heavy_air.gd"
## Seconds between two readings of the clock of the game, as often as the clock itself moves.
const EVERY := 0.2
const SHADOW_SETTING := "rendering/lights_and_shadows/directional_shadow/size"
const FOG_SETTINGS := "rendering/environment/volumetric_fog/"
## What we or the volume may write on the environment of the land.
const KEPT: Array[StringName] = [
	&"fog_enabled",
	&"volumetric_fog_enabled",
	&"volumetric_fog_density",
	&"volumetric_fog_albedo",
	&"volumetric_fog_emission",
	&"volumetric_fog_emission_energy",
	&"volumetric_fog_anisotropy",
	&"volumetric_fog_length",
	&"volumetric_fog_detail_spread",
	&"volumetric_fog_gi_inject",
	&"volumetric_fog_ambient_inject",
	&"volumetric_fog_sky_affect",
	&"volumetric_fog_temporal_reprojection_enabled",
	&"volumetric_fog_temporal_reprojection_amount",
]

var ground: Ground
var settings: Settings
## The AirVolume in use, and HeavyAir on this land (null while off, or if the piece is missing).
var volume: CompositorEffect
var flow: Flow
## The last reading of the game, see `AirSettings.read`.
var air: Dictionary = {}

var _world: Node3D
var _holder: WorldEnvironment
var _environment: Environment
var _fill: Fill
var _saved: Dictionary = {}
var _had_compositor := false
var _shadow_size: Variant
var _wait := 0.0


# In these two the class cannot name itself: loaded by its full path, from out of the project, the
# name is not known.
## Hangs the air on a running land and returns it, or null if this land cannot have it: no air
## file, no terrain, no volume, another renderer. Asking twice gives the same one.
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


## True once the ground is known and the volume draws.
func is_on() -> bool:
	return volume != null


func _init() -> void:
	# After the clock of the game, that writes its fog in the same frame.
	process_priority = 100


func _ready() -> void:
	ground = Ground.new()
	ground.name = "AirGround"
	ground.with_flow = _piece(FLOW) != null
	add_child(ground)
	if not ground.setup(_world, settings.data["water"]):
		push_warning("LivingAir: this land has no terrain to read")
		set_process(false)


func _process(delta: float) -> void:
	if volume == null:
		if ground.is_built() and _clock_is_ready():
			_start()
		return
	var outdoors := _holder.environment == _environment
	volume.enabled = outdoors
	(volume.get("_tail") as CompositorEffect).enabled = outdoors
	if not outdoors:
		return
	_silence_fog()
	if flow != null:
		flow.drive(_world, delta, air)
	_wait -= delta
	if _wait <= 0.0:
		_wait = EVERY
		_read()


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
	if _piece(VOLUME) == null or _piece(INPUTS) == null:
		push_warning("LivingAir: the volume is missing, nothing changes")
		return false
	_world = world
	_environment = world.get("environment")
	for node: WorldEnvironment in world.find_children("*", "WorldEnvironment", true, false):
		if node.environment == _environment:
			_holder = node
	return _holder != null and world.get("sun") is DirectionalLight3D


## A script of a sister folder, or null if it is not there or does not compile.
func _piece(path: String) -> GDScript:
	var root := (get_script() as Script).resource_path.get_base_dir().get_base_dir()
	var full := root.path_join(path)
	if not ResourceLoader.exists(full) and not FileAccess.file_exists(full):
		return null
	var script := load(full) as GDScript
	return script if script != null and script.can_instantiate() else null


## The clock turns `--god-rays` on when it loads its keys: before that there is nothing to save.
func _clock_is_ready() -> bool:
	var clock := _world.get_node_or_null(NodePath(settings.data["clock_nodes"]["clock"]))
	return (
		clock == null or not clock.is_processing() or not (clock.get("_keys") as Array).is_empty()
	)


func _start() -> void:
	_save()
	var off: Dictionary = settings.data["off"]
	for path: String in off["nodes"]:
		var node := _world.get_node_or_null(NodePath(path)) as Node3D
		if node != null:
			node.hide()
	if off["god_rays"]:
		_environment.volumetric_fog_enabled = false
	_silence_fog()
	var sun: DirectionalLight3D = _world.get("sun")
	# The volume works out the light by itself: the engine must not add its own.
	sun.light_volumetric_fog_energy = 0.0
	air = settings.read(_world)
	_start_flow()
	_fill = Fill.new(ground)
	_fill.flow = flow
	var inputs: RefCounted = _piece(INPUTS).new()
	_fill.fill(inputs)
	volume = _piece(VOLUME).new()
	volume.set("sun", sun)
	volume.set("inputs", inputs)
	volume.set("length_m", float(settings.data["air"]["volume_length_m"]))
	_read()
	volume.call("attach", _holder)
	started.emit()


## The flowing fog: without its folder, or if it does not start, the mist lies still.
func _start_flow() -> void:
	var script := _piece(FLOW)
	if script == null:
		return
	var made := Flow.new()
	if made.setup(script, ground, settings.data["flow"], air):
		flow = made
	else:
		push_warning("LivingAir: HeavyAir does not start, the mist lies still")
		made.release()


func _read() -> void:
	air = settings.read(_world)
	_fill.take(air)
	var sky: Color = air["sky_light"]
	volume.set("sky_radiance", Vector3(sky.r, sky.g, sky.b))
	volume.set("sun_gain", air["sun_gain"])
	volume.set("lobes", Vector3(air["forward_g"], air["back_g"], air["back_share"]))
	if &"sun_tint" in volume:
		volume.set("sun_tint", air["sun_tint"])


## Presets turn the fog back on whenever they are applied. A scene of the story may close the view
## with a fog of its own (the ring of the leshy): that one is part of the game and stays.
func _silence_fog() -> void:
	var off: Dictionary = settings.data["off"]
	if not off["engine_fog"]:
		return
	var story := (
		_environment.fog_mode == Environment.FOG_MODE_DEPTH
		and _environment.fog_depth_end < float(off["story_fog_end"])
	)
	if _environment.fog_enabled != story:
		_environment.fog_enabled = story


func _save() -> void:
	_saved = {"environment": {}, "shown": {}}
	for key in KEPT:
		_saved["environment"][key] = _environment.get(key)
	for path: String in settings.data["off"]["nodes"]:
		var node := _world.get_node_or_null(NodePath(path)) as Node3D
		if node != null:
			_saved["shown"][node] = node.visible
	_saved["sun_fog"] = (_world.get("sun") as DirectionalLight3D).light_volumetric_fog_energy
	_had_compositor = _holder.compositor != null
	# The volume looks for the shadow map by the size written in the project, but each land sets its
	# own: for as long as the air is on the project says the size of this land. Never saved to disk.
	_shadow_size = ProjectSettings.get_setting(SHADOW_SETTING)
	ProjectSettings.set_setting(SHADOW_SETTING, _land_shadow_size())


func _land_shadow_size() -> int:
	var own: Variant = _world.get("shadow_map_size")
	var high: Variant = _world.get("high_quality")
	# 2048 is the size `apply_quality(false)` gives in every land.
	return int(own) if own != null and high != false else 2048


func _stop() -> void:
	if volume == null:
		return
	var ours: Array = [volume, volume.get("_tail")]
	var rest := _holder.compositor.compositor_effects.filter(
		func(one: CompositorEffect) -> bool: return not one in ours
	)
	_holder.compositor.compositor_effects = rest
	if not _had_compositor and rest.is_empty():
		_holder.compositor = null
	for key: StringName in _saved["environment"]:
		_environment.set(key, _saved["environment"][key])
	for node: Node3D in _saved["shown"]:
		if is_instance_valid(node):
			node.visible = _saved["shown"][node]
	var sun: DirectionalLight3D = _world.get("sun")
	if is_instance_valid(sun):
		sun.light_volumetric_fog_energy = _saved["sun_fog"]
	# These two have no reader: the project settings are what the engine started from.
	RenderingServer.environment_set_volumetric_fog_filter_active(
		int(ProjectSettings.get_setting(FOG_SETTINGS + "use_filter")) > 0
	)
	RenderingServer.environment_set_volumetric_fog_volume_size(
		int(ProjectSettings.get_setting(FOG_SETTINGS + "volume_size")),
		int(ProjectSettings.get_setting(FOG_SETTINGS + "volume_depth"))
	)
	ProjectSettings.set_setting(SHADOW_SETTING, _shadow_size)
	# In this order: who reads goes before what it reads.
	volume = null
	_fill = null
	if flow != null:
		flow.release()
		flow = null
