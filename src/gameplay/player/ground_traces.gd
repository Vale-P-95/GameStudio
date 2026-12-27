## What Wren's feet do to the ground: earth thrown up when she runs on soil, wet prints for a few
## steps when she comes out of the water. Listens to the same footfalls as PlayerSounds, so the
## dust, the print and the sound of a step are one.
class_name GroundTraces
extends Node

const GroundHeight := preload("res://src/levels/ground_height.gd")

@export var player: Player
## Below this pace (m/s) a step raises nothing; at `full_speed` it raises all it can.
@export var kick_speed: float = 3.2
@export var full_speed: float = 6.0
## Dust of the slowest run, over that of a sprint.
@export var least_kick: float = 0.45
## Water this deep (m) wets the soles; as deep as `soaking_depth` it soaks the boots.
@export var wetting_depth: float = 0.03
@export var soaking_depth: float = 0.5
## Prints left by boots only just wet, and by soaked ones.
@export var fewest_prints: int = 6
@export var most_prints: int = 12
## Seconds a print takes to dry.
@export var drying_seconds: float = 22.0
## Rain stronger than this lays the dust and hides wet prints.
@export var rain_that_wets: float = 0.05
## Metres from the toes, where the footfall is read, back to the middle of the boot.
@export var toes_to_middle: float = 0.09

var _kick: EarthKick
var _prints: Array[WetPrint] = []
var _next := 0
var _soaked := 0
## Wet steps still to come.
var _wet_steps := 0


func _ready() -> void:
	# Out of the body, or the traces would walk along with it.
	_kick = EarthKick.new()
	_kick.name = "EarthKick"
	_kick.top_level = true
	add_child(_kick)
	for i in most_prints:
		var one := WetPrint.new()
		one.top_level = true
		one.dries_in(drying_seconds)
		_prints.append(one)
		add_child(one)
	# PlayerSounds finds the feet when the player is ready, before this one asks for them.
	player.ready.connect(_listen, CONNECT_ONE_SHOT)


func _listen() -> void:
	var sounds := player.get_node_or_null("PlayerSounds") as PlayerSounds
	var contacts := sounds.contacts() if sounds != null else null
	if contacts != null:
		contacts.landed.connect(_on_foot_landed)


func _physics_process(_delta: float) -> void:
	var depth := player.water_surface_y - player.global_position.y
	if not is_nan(depth) and depth >= wetting_depth:
		_soaked = maxi(_soaked, prints_for(depth))
		_wet_steps = _soaked
	else:
		_soaked = 0


## Prints left after water of this depth.
func prints_for(depth: float) -> int:
	var part := clampf(inverse_lerp(wetting_depth, soaking_depth, depth), 0.0, 1.0)
	return roundi(lerpf(fewest_prints, most_prints, part))


## How hard a step at `pace` (m/s) throws the earth, 0..1.
func kick_for(pace: float) -> float:
	if pace < kick_speed:
		return 0.0
	return lerpf(least_kick, 1.0, clampf(inverse_lerp(kick_speed, full_speed, pace), 0.0, 1.0))


func _on_foot_landed(foot: Vector3, left: bool) -> void:
	if player.is_on_floor() and not _in_water() and _on_bare_ground():
		step(foot, left)
	else:
		_wet_steps = maxi(_wet_steps - 1, 0)


## A foot comes down on dry land with the toes at `foot`.
func step(foot: Vector3, left: bool) -> void:
	var wet := _wet_steps
	_wet_steps = maxi(_wet_steps - 1, 0)
	var land := player.get_parent()
	var ground := Vector3(foot.x, player.global_position.y, foot.z)
	if _rain(land) > rain_that_wets:
		return
	var soil := GroundUnderfoot.at(land, ground)
	if soil.is_empty():
		return
	var terrain := land.get(&"terrain") as Terrain3D
	ground.y = GroundHeight.at(terrain, ground.x, ground.z)
	if wet > 0:
		_print(ground, left, soil, float(wet) / most_prints, terrain)
		return  # wet soles raise no dust
	var pace := Vector2(player.velocity.x, player.velocity.z).length()
	_kick.step(ground, player.velocity, soil, kick_for(pace))


func _print(at: Vector3, left: bool, soil: Dictionary, wetness: float, terrain: Terrain3D) -> void:
	var way := player.facing()
	at -= way * toes_to_middle
	at.y = GroundHeight.at(terrain, at.x, at.z)
	if is_nan(at.y):
		return
	var slope := _slope(terrain, at)
	# Clear for most of the walk, faint only in the last steps.
	var strength := pow(clampf(wetness, 0.0, 1.0), 0.35) * float(soil["prints"])
	_prints[_next].lay(at, way, slope, left, soil["color"], strength)
	_next = (_next + 1) % _prints.size()


## Normal of the ground as it is drawn around `at`, over the length of a boot.
static func _slope(terrain: Terrain3D, at: Vector3) -> Vector3:
	var reach := 0.15
	var east := GroundHeight.at(terrain, at.x + reach, at.z)
	var west := GroundHeight.at(terrain, at.x - reach, at.z)
	var south := GroundHeight.at(terrain, at.x, at.z + reach)
	var north := GroundHeight.at(terrain, at.x, at.z - reach)
	var up := Vector3(west - east, reach * 2.0, north - south)
	return up.normalized() if up.is_finite() else Vector3.UP


func _in_water() -> bool:
	return player.water_surface_y - player.global_position.y >= wetting_depth


## False on whatever stands over the painted ground: planks, stairs, rocks, floors.
func _on_bare_ground() -> bool:
	for i in player.get_slide_collision_count():
		var hit := player.get_slide_collision(i)
		if hit.get_normal().y > 0.6 and not hit.get_collider() is Terrain3D:
			return false
	return true


static func _rain(land: Node) -> float:
	var rain := land.get_node_or_null("RainWeather") as RainWeather
	return rain.amount if rain != null else 0.0
