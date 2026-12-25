## The false lights of the west bog and the turned cloak (concept 209, quest S-PP1). From dusk
## to dawn gleams of living ink drift over the black water by the rotten boardwalk and always
## run ahead round a circle: whoever follows them walks in rings. Turning the cloak inside out
## (the old country trick) breaks the round: the lights go out and a thread of ink shows the true
## way, to the reed fairies' lanterns lost by the wrecked wagon.
##
## Hook for Wren's gesture: if the player has `turn_cloak()`, it is called when the prompt is
## used; the lights fall EFFECT_AT seconds later, the moment the lining flashes. The gesture
## lasts TURN_SECONDS. Neither her model nor her clips are touched here.
class_name MarshLights
extends Node3D

signal revealed

enum State { ASLEEP, LURING, TURNING, REVEALED }

## Middle of the round [x, z], in the open bog east of the Cut-Woods Boardwalk.
const SPOT := Vector2(-322.0, -36.0)
## The true way [x, z], from the round to the wagon wreck (S06h).
const WAY: Array[Vector2] = [
	Vector2(-327.0, -33.0),
	Vector2(-329.0, -43.0),
	Vector2(-325.0, -51.0),
	Vector2(-321.0, -58.0),
]
const LANTERNS_FOUND := &"lost_lanterns"
const TURN_SECONDS := 2.4
const EFFECT_AT := 1.6
const LIGHTS := 4
const ROUND := 11.0
## How far round the circle the first light stays ahead of Wren (rad), and between lights.
const LEAD := 0.9
const SPREAD := 0.35
const HEIGHT := 1.2
## Within this distance of the middle Wren is caught in the round.
const CAUGHT_WITHIN := 18.0
const SHOWN_WITHIN := 90.0
const GLOW_ENERGY := 0.7
## Seconds the gleams take to light or go out, and the true way to draw itself.
const LIGHTING := 0.8
const WAY_TIME := 1.6
const LURE := "res://audio/sfx/sfx_false_lights_loop_01.wav"
const REVEAL := "res://audio/sfx/sfx_turned_cloak_reveal_01.wav"
const HEARD_WITHIN := 25.0
const COLOUR := Color(1.0, 0.86, 0.52)

var state := State.ASLEEP
var lights: Array[Node3D] = []
var way: InkTrail

var _glow := OmniLight3D.new()
## How much of the gleams and of the true way shows, 0..1.
var _lit := 0.0
var _way_shown := 0.0
var _station: Station
var _angle := 0.0
var _time := 0.0
var _turning := 0.0
var _clock: DayNightCycle
var _ground: Callable
var _lure := AudioStreamPlayer3D.new()
var _reveal := AudioStreamPlayer3D.new()


## Discs [x, z, radius] that the dressing keeps free, so the way and the wreck are seen.
static func footprints() -> Array:
	return WAY.map(func(at: Vector2) -> Array: return [at.x, at.y, 2.0])


## Builds the lights on the ground given by `ground` (Callable(x, z) -> height).
static func create(ground: Callable) -> MarshLights:
	var marsh := MarshLights.new()
	marsh.name = "MarshLights"
	marsh._ground = ground
	marsh.position = Vector3(SPOT.x, ground.call(SPOT.x, SPOT.y), SPOT.y)
	marsh._add_lights()
	marsh._add_way()
	marsh._add_sounds()
	marsh._add_lanterns()
	marsh._station = Station.create(marsh.tr("Turn the cloak") + "  [{key}]", CAUGHT_WITHIN)
	marsh._station.name = "Station"
	marsh._station.used.connect(marsh.turn)
	marsh.add_child(marsh._station)
	marsh._show(State.ASLEEP)
	marsh._shine(0.0)
	return marsh


## Wren turns her cloak: only while the lights have her.
func turn(player: Node3D) -> void:
	if state != State.LURING:
		return
	if player != null and player.has_method(&"turn_cloak"):
		player.call(&"turn_cloak")
	_turning = 0.0
	_show(State.TURNING)


func _process(delta: float) -> void:
	var player := get_tree().get_first_node_in_group(&"player") as Node3D
	advance(delta, player, _hour())


## One step, `hour` on the clock and `wren` possibly null.
func advance(delta: float, wren: Node3D, hour: float) -> void:
	_time += delta
	_shine(delta)
	if not FairyRing.is_dance_hour(hour):
		if state != State.ASLEEP:
			_show(State.ASLEEP)
		return
	if state == State.ASLEEP:
		_show(State.LURING)
	if state == State.TURNING:
		_turning += delta
		if _turning >= EFFECT_AT:
			_show(State.REVEALED)
			revealed.emit()
	if state == State.REVEALED:
		return
	_drift(delta, wren)


func _drift(delta: float, wren: Node3D) -> void:
	var ahead := _time * 0.12
	if wren != null:
		var at := wren.global_position - global_position
		var caught := Vector2(at.x, at.z).length() < CAUGHT_WITHIN
		# The prompt goes with her, wherever the round has taken her.
		_station.position = at if caught else Vector3.ZERO
		if caught:
			ahead = atan2(at.x, at.z) + LEAD
	_angle = lerp_angle(_angle, ahead, 1.0 - exp(-1.5 * delta))
	for i in lights.size():
		var turn_at := _angle + i * SPREAD
		var radius := ROUND + sin(_time * 0.5 + i * 2.0)
		var x := sin(turn_at) * radius
		var z := cos(turn_at) * radius
		var y: float = _ground.call(SPOT.x + x, SPOT.y + z) - position.y
		lights[i].position = Vector3(x, y + HEIGHT + 0.25 * sin(_time * 1.7 + i), z)


func _is_luring() -> bool:
	return state == State.LURING or state == State.TURNING


## The gleams grow and go out, and the way draws itself, a little at each frame.
func _shine(delta: float) -> void:
	_lit = move_toward(_lit, 1.0 if _is_luring() else 0.0, delta / LIGHTING)
	_glow.light_energy = GLOW_ENERGY * _lit
	for i in lights.size():
		lights[i].visible = _lit > 0.0
		lights[i].scale = Vector3.ONE * maxf((1.0 - 0.15 * i) * _lit, 0.001)
	_way_shown = move_toward(_way_shown, 1.0 if state == State.REVEALED else 0.0, delta / WAY_TIME)
	way.unroll(_way_shown)


func _show(next: State) -> void:
	state = next
	var luring := _is_luring()
	if luring != _lure.playing and _lure.is_inside_tree():
		_lure.playing = luring
	if next == State.REVEALED and _reveal.is_inside_tree():
		_reveal.play()
	_station.visible = next == State.LURING
	_station.set_deferred("monitoring", next == State.LURING)


func _add_lights() -> void:
	var gleam := SphereMesh.new()
	gleam.radius = 0.09
	gleam.height = 0.18
	gleam.radial_segments = 8
	gleam.rings = 4
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = COLOUR
	paint.emission_enabled = true
	paint.emission = COLOUR
	paint.emission_energy_multiplier = 2.5
	gleam.material = paint
	for i in LIGHTS:
		var light := MeshInstance3D.new()
		light.name = "Gleam%d" % (i + 1)
		light.mesh = gleam
		light.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		light.visibility_range_end = SHOWN_WITHIN
		add_child(light)
		lights.append(light)
	# One lamp for all, on the leading gleam: the look of many at the cost of one.
	_glow.light_color = COLOUR
	_glow.omni_range = 4.0
	_glow.distance_fade_enabled = true
	_glow.distance_fade_begin = 45.0
	lights[0].add_child(_glow)


## The lure comes from the leading gleam; the reveal from where the way starts.
func _add_sounds() -> void:
	var loop := load(LURE).duplicate() as AudioStreamWAV
	loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
	loop.loop_end = int(loop.get_length() * loop.mix_rate)
	_lure.name = "Lure"
	_lure.stream = loop
	_reveal.name = "Reveal"
	_reveal.stream = load(REVEAL)
	for speaker: AudioStreamPlayer3D in [_lure, _reveal]:
		speaker.bus = &"SFX" if AudioServer.get_bus_index(&"SFX") >= 0 else &"Master"
		speaker.max_distance = HEARD_WITHIN
		speaker.unit_size = 5.0
	lights[0].add_child(_lure)
	_reveal.position = Vector3(WAY[0].x, position.y, WAY[0].y) - position
	add_child(_reveal)


func _add_way() -> void:
	way = InkTrail.new()
	way.name = "TrueWay"
	way.wander = 0.3
	var route := PackedVector3Array()
	for at in WAY:
		route.append(Vector3(at.x, 0.0, at.y))
	way.build(route, func(x: float, z: float) -> float: return maxf(_ground.call(x, z), 0.0))
	way.position = -position
	add_child(way)


## The fairies' lost seed-pod lanterns at the end of the way, noted on the map once found.
func _add_lanterns() -> void:
	var last: Vector2 = WAY[WAY.size() - 1]
	var places: Array[Vector2] = [Vector2(0.0, 0.0), Vector2(0.7, -0.4), Vector2(-0.5, -0.6)]
	for i in places.size():
		var at := last + places[i]
		var lantern := MeshInstance3D.new()
		lantern.name = "LostLantern%d" % (i + 1)
		lantern.mesh = KitLibrary.mesh("marsh_pod_post", 0)
		lantern.position = Vector3(at.x, _ground.call(at.x, at.y), at.y) - position
		lantern.rotation = Vector3(0.35 * (i - 1), i * 2.1, 0.25 * i)
		lantern.visibility_range_end = SHOWN_WITHIN
		add_child(lantern)
	var landmark := MapLandmark.new()
	landmark.name = "Landmark"
	landmark.id = LANTERNS_FOUND
	landmark.kind = MapLandmark.Kind.GROVE
	landmark.notice_radius = 3.0
	landmark.position = Vector3(last.x, _ground.call(last.x, last.y), last.y) - position
	add_child(landmark)


func _hour() -> float:
	if _clock == null:
		var clocks := get_tree().root.find_children("*", "DayNightCycle", true, false)
		if clocks.is_empty():
			return 12.0
		_clock = clocks[0]
	return _clock.time_of_day
