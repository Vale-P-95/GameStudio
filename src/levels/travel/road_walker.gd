## Watches Wren on the roads of a land: learns the stretches she walks and tells her when she
## is on one she already knew, where the sprint is faster (D-062).
class_name RoadWalker
extends Node3D

const CONFIG_PATH := "res://src/resources/travel/travel_config.tres"
## Seconds between two looks at the road under Wren.
const LOOK_EVERY := 0.1

var config: TravelConfig
var road_map: TravelRoads

var _land := ""
var _player: Player
var _log: TravelLog
## Stretches walked and not yet left far enough behind.
var _fresh: Dictionary[String, bool] = {}
var _wait := 0.0
var _ink: CPUParticles3D


func setup(land: String, paths: Dictionary, player: Player, log_book: TravelLog) -> void:
	config = load(CONFIG_PATH)
	road_map = TravelRoads.build(paths, config.stretch)
	_land = land
	_player = player
	_log = log_book
	_player.road_ramp = config.road_ramp


func _ready() -> void:
	add_to_group("road_walker")
	# No faster until Wren has a run made for that speed; the realistic one turns hers to any.
	if RealWren.enabled():
		_player.road_speed = config.road_speed
	for node in _player.find_children("*", "PlayerAnimator", true, false):
		if (node as PlayerAnimator).has_road_run():
			_player.road_speed = config.road_speed
	_ink = _build_ink()
	add_child(_ink)


func _physics_process(delta: float) -> void:
	_ink.emitting = _player.road_blend > 0.5
	if _ink.emitting:
		_ink.global_position = _player.global_position + Vector3.UP * 0.1
	_wait -= delta
	if _wait <= 0.0:
		_wait = LOOK_EVERY
		look(_player.global_position)


## Learns and checks the road under `at`.
func look(at: Vector3) -> void:
	var flat := Vector2(at.x, at.z)
	var id := road_map.nearest(flat, config.road_reach)
	_player.on_known_road = id != "" and _log.knows(_land, id)
	if id != "" and not _log.knows(_land, id):
		_fresh[id] = true
	for fresh: String in _fresh.keys():
		if road_map.middle(fresh).distance_to(flat) > config.learn_distance:
			_log.learn(_land, fresh)
			_fresh.erase(fresh)


## The walked stretches of this land as lines on the ground plane, for the map.
func known_lines() -> Array[PackedVector2Array]:
	var out: Array[PackedVector2Array] = []
	for id in road_map.stretches:
		if _log.knows(_land, id) and road_map.stretches[id].size() > 1:
			out.append(road_map.stretches[id])
	return out


## Small drops of sepia ink left behind on a known road.
func _build_ink() -> CPUParticles3D:
	var drops := CPUParticles3D.new()
	drops.top_level = true
	drops.emitting = false
	drops.amount = 24
	drops.lifetime = 0.7
	drops.local_coords = false
	drops.direction = Vector3.UP
	drops.spread = 60.0
	drops.initial_velocity_min = 0.3
	drops.initial_velocity_max = 0.9
	drops.gravity = Vector3(0.0, -2.0, 0.0)
	var dot := SphereMesh.new()
	dot.radius = 0.035
	dot.height = 0.07
	dot.radial_segments = 6
	dot.rings = 3
	var ink := StandardMaterial3D.new()
	ink.albedo_color = UiPalette.SEPIA
	ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dot.material = ink
	drops.mesh = dot
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return drops
