## The fairies of the reeds and their ring of bent rushes, by the Woodcutters' Fire: the last
## rest before the hodag (design/bestiary/schede-dettaglio/stillmere.md, "Fate"). By day they
## hang among the cattails and pass for them; at dusk they rise and circle over the ring. They
## watch Wren, bow to her if she comes gently, and go up above the reeds while she runs, fights
## or stands too close. Stepping on the ring offends them until the day turns.
class_name FairyRing
extends Node3D

enum Mood { HIDDEN, DANCING, WARY }

## The middle of the ring [x, z]: the shallow edge of the pool west of the fire, off the boards.
const SPOT := Vector2(-351.5, -107.0)
const FIRE := Vector2(-345.0, -100.0)
const MODELS: Array[String] = [
	"res://assets/art/creatures/fate/fate_vicina.glb",
	"res://assets/art/creatures/fata_uomo/fata_uomo_vicina.glb",
	"res://assets/art/creatures/fata_tonda/fata_tonda_vicina.glb",
]
const RADIUS := 1.35
## Upright cattails around it [turn from the fire in degrees, distance]: open towards the fire.
const CLUMPS: Array[Vector2] = [
	Vector2(62.0, 2.1),
	Vector2(98.0, 2.5),
	Vector2(128.0, 2.0),
	Vector2(156.0, 2.7),
	Vector2(182.0, 2.1),
	Vector2(214.0, 2.5),
	Vector2(240.0, 2.05),
	Vector2(284.0, 2.3),
]
## The clump each fairy hides by, and its height over the ring (m).
const HIDEOUTS: Array[int] = [2, 4, 6]
const HIDEOUT_HEIGHTS: Array[float] = [0.95, 1.05, 0.85]
## The dance: height, swell and speed of the circle (m, m, m/s) and the seconds between one
## fairy rising and the next.
const DANCE_RADIUS := 0.95
const DANCE_HEIGHT := 0.95
const DANCE_SWELL := 0.28
const DANCE_SPEED := 0.75
const RISE_GAP := 0.9
## Above the tips of the cattails.
const WARY_HEIGHT := 2.75
## Hours of the dance: from just before sunset to just after dawn.
const DUSK := 18.4
const DAWN := 6.2
## Wren frightens them at a run (m/s) within this distance, and in any way when too close (m).
const RUNNING := 5.0
const HEARS_RUN := 14.0
const TOO_CLOSE := 2.6
const SEES := 16.0
const GREETS := 7.0
const CALMS_AFTER := 5.0
const AWAKE_WITHIN := 60.0
const SHOWN_WITHIN := 75.0
const COLOURS := {
	"root": "#3F4A2C", "body": "#6E7E42", "tip": "#B0A560", "fresh": "#58703C", "ear": "#4E3626"
}
const NO_TINT := Color(1.0, 1.0, 1.0)
const GLOW := Color(0.86, 0.95, 0.62)
const PASS := "res://audio/sfx/sfx_fairy_pass_%02d.wav"
## Seconds between two passes that are heard while they dance.
const PASS_EVERY := Vector2(4.5, 9.0)

var mood := Mood.HIDDEN
var fairies: Array[Fairy] = []

var _time := 0.0
var _scare_left := 0.0
var _mood_time := 0.0
var _offended := false
var _greeted := false
var _was_dancing_hour := false
var _clock: DayNightCycle
var _light: OmniLight3D
var _motes: CPUParticles3D
## A rustle of wings on each fairy, and whether it has set off since the mood changed.
var _wings: Array[AudioStreamPlayer3D] = []
var _off: Array[bool] = []
var _next_pass := 0.0


## Discs [x, z, radius] that the dressing keeps free, so the ring is seen.
static func footprints() -> Array:
	return [[SPOT.x, SPOT.y, 1.9]]


## Builds the ring on the ground given by `ground` (Callable(x, z) -> height).
static func create(ground: Callable) -> FairyRing:
	var ring := FairyRing.new()
	ring.name = "FairyRing"
	ring.position = Vector3(SPOT.x, ground.call(SPOT.x, SPOT.y), SPOT.y)
	var level := func(at: Vector3) -> float:
		return ground.call(SPOT.x + at.x, SPOT.y + at.z) - ring.position.y
	var paint := GrassRing.make_material(
		{"colours": COLOURS, "freshness": 0.4, "thins_out": 0.0, "fade_out": [55, 70]}, {}
	)
	ring.add_child(_plant("BentRushes", FairyRingMesh.build(RADIUS, level), paint, [Transform3D()]))
	var clumps: Array[Transform3D] = []
	for i in CLUMPS.size():
		var at := clump_place(i)
		var size := Vector3.ONE * (0.95 + 0.09 * (i % 4))
		clumps.append(
			Transform3D(Basis(Vector3.UP, i * 2.4).scaled(size), at + Vector3.UP * level.call(at))
		)
	ring.add_child(_plant("Cattails", GrassMeshes.patch("cattail"), paint, clumps))
	ring._add_glow()
	for i in MODELS.size():
		var fairy := Fairy.new()
		fairy.name = "Fairy%d" % (i + 1)
		ring.add_child(fairy)
		fairy.setup((load(MODELS[i]) as PackedScene).instantiate() as Node3D, i / 3.0)
		fairy.position = ring._hideout(i)
		fairy.goal = fairy.position
		ring.fairies.append(fairy)
		ring._add_wings(fairy)
	return ring


## The grass shader takes the tint of the land from the instance, so even one plant is a MultiMesh.
static func _plant(
	title: String, mesh: Mesh, paint: Material, places: Array[Transform3D]
) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = mesh
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform(i, places[i])
		many.set_instance_custom_data(i, NO_TINT)
	var plants := MultiMeshInstance3D.new()
	plants.name = title
	plants.multimesh = many
	plants.material_override = paint
	return plants


## Where clump `i` stands, from the middle of the ring.
static func clump_place(i: int) -> Vector3:
	var to_fire := FIRE - SPOT
	var turn := atan2(to_fire.x, to_fire.y) + deg_to_rad(CLUMPS[i].x)
	return Vector3(sin(turn), 0.0, cos(turn)) * CLUMPS[i].y


static func is_dance_hour(hour: float) -> bool:
	return hour >= DUSK or hour < DAWN


## True when Wren at `gap` metres and `speed` m/s, or with her weapon at work, scares them.
static func scares(gap: float, speed: float, fighting: bool) -> bool:
	if gap < TOO_CLOSE:
		return true
	return gap < HEARS_RUN and (speed > RUNNING or fighting)


func _process(delta: float) -> void:
	var eye := get_viewport().get_camera_3d()
	var far := eye.global_position.distance_to(global_position) if eye != null else 0.0
	for fairy in fairies:
		fairy.visible = far < SHOWN_WITHIN
		fairy.rest(far > AWAKE_WITHIN)
	if far > AWAKE_WITHIN:
		return
	advance(delta, get_tree().get_first_node_in_group(&"player") as Node3D, _hour())


## One step of their evening, `hour` on the clock and `wren` possibly null.
func advance(delta: float, wren: Node3D, hour: float) -> void:
	_time += delta
	_mood_time += delta
	_scare_left = maxf(_scare_left - delta, 0.0)
	var dance_hour := is_dance_hour(hour)
	if dance_hour != _was_dancing_hour:
		_was_dancing_hour = dance_hour
		_offended = false
	var gap := INF
	var seen := Vector3.INF
	if wren != null:
		seen = to_local(wren.global_position)
		gap = Vector2(seen.x, seen.z).length()
		var body := wren as Player
		var speed := body.velocity.length() if body != null else 0.0
		var fighting := body != null and body.state == Player.State.ATTACK
		if scares(gap, speed, fighting):
			_scare_left = CALMS_AFTER
		if gap < RADIUS:
			_offended = true
	var next := Mood.DANCING if dance_hour else Mood.HIDDEN
	if _scare_left > 0.0 or _offended:
		next = Mood.WARY
	if next != mood:
		mood = next
		_mood_time = 0.0
		_off.fill(false)
	_next_pass -= delta
	if mood == Mood.DANCING and _off.all(func(up: bool) -> bool: return up) and _next_pass <= 0.0:
		_next_pass = randf_range(PASS_EVERY.x, PASS_EVERY.y)
		_wings.pick_random().play()
	if gap > SEES:
		_greeted = false
	elif gap < GREETS and mood != Mood.WARY and not _greeted:
		_greeted = true
		_nearest(seen).bow()
	for i in fairies.size():
		_place(i, seen, gap)
		fairies[i].fly(delta)
	_shine(delta)


func _place(i: int, seen: Vector3, gap: float) -> void:
	var fairy := fairies[i]
	var breath := Vector3(sin(_time * 0.7 + i * 2.1), sin(_time * 1.1 + i), cos(_time * 0.6 + i))
	# One after the other, never like a flock on a string.
	var up := _mood_time > i * RISE_GAP * (0.25 if mood == Mood.WARY else 1.0)
	fairy.dancing = mood == Mood.DANCING and up
	fairy.watched = seen + Vector3.UP * 1.5 if gap < SEES else Vector3.ZERO
	if not up:
		return
	if not _off[i]:
		_off[i] = true
		_next_pass = PASS_EVERY.x
		if fairy.visible:
			_wings[i].play()
	match mood:
		Mood.HIDDEN:
			fairy.goal = _hideout(i) + breath * 0.035
		Mood.DANCING:
			var turn := _time * DANCE_SPEED / DANCE_RADIUS + i * TAU / fairies.size()
			var height := DANCE_HEIGHT + DANCE_SWELL * sin(turn * 2.0 + i)
			fairy.goal = Vector3(sin(turn) * DANCE_RADIUS, height, cos(turn) * DANCE_RADIUS)
		Mood.WARY:
			fairy.goal = _hideout(i) * Vector3(0.9, 0.0, 0.9) + breath * 0.12
			fairy.goal.y += WARY_HEIGHT + 0.22 * i


func _add_wings(fairy: Fairy) -> void:
	var takes := AudioStreamRandomizer.new()
	takes.random_pitch = 1.12
	var n := 1
	while ResourceLoader.exists(PASS % n):
		takes.add_stream(-1, load(PASS % n))
		n += 1
	var wings := AudioStreamPlayer3D.new()
	wings.stream = takes
	wings.bus = &"SFX"
	wings.volume_db = -8.0
	wings.unit_size = 4.0
	wings.max_distance = 26.0
	fairy.add_child(wings)
	_wings.append(wings)
	# They are already in the reeds when the level opens: nothing to hear.
	_off.append(true)


## By its clump, on the side of the ring.
func _hideout(i: int) -> Vector3:
	return clump_place(HIDEOUTS[i]) * 0.97 + Vector3.UP * HIDEOUT_HEIGHTS[i]


func _nearest(to: Vector3) -> Fairy:
	var best := fairies[0]
	for fairy in fairies:
		if fairy.position.distance_squared_to(to) < best.position.distance_squared_to(to):
			best = fairy
	return best


## The light of the dance: faint, warm green, only while they circle.
func _shine(delta: float) -> void:
	var lit := mood == Mood.DANCING
	_light.light_energy = move_toward(_light.light_energy, 0.55 if lit else 0.0, delta * 0.25)
	_light.visible = _light.light_energy > 0.0
	_motes.emitting = lit


func _add_glow() -> void:
	_light = OmniLight3D.new()
	_light.light_color = GLOW
	_light.light_energy = 0.0
	_light.omni_range = 4.0
	_light.position.y = 0.9
	_light.distance_fade_enabled = true
	_light.distance_fade_begin = 45.0
	add_child(_light)
	var dot := StandardMaterial3D.new()
	dot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dot.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dot.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	dot.vertex_color_use_as_albedo = true
	var puff := GradientTexture2D.new()
	puff.width = 32
	puff.height = 32
	puff.fill = GradientTexture2D.FILL_RADIAL
	puff.fill_from = Vector2(0.5, 0.5)
	puff.fill_to = Vector2(0.5, 0.02)
	puff.gradient = Gradient.new()
	puff.gradient.colors = PackedColorArray([Color.WHITE, Color(1.0, 1.0, 1.0, 0.0)])
	dot.albedo_texture = puff
	var quad := QuadMesh.new()
	quad.size = Vector2(0.022, 0.022)
	quad.material = dot
	var fade := Gradient.new()
	fade.offsets = PackedFloat32Array([0.0, 0.25, 0.7, 1.0])
	fade.colors = PackedColorArray(
		[Color(GLOW, 0.0), Color(GLOW, 0.85), Color(GLOW, 0.6), Color(GLOW, 0.0)]
	)
	_motes = CPUParticles3D.new()
	_motes.name = "Pollen"
	_motes.mesh = quad
	_motes.amount = 34
	_motes.lifetime = 4.5
	_motes.emitting = false
	_motes.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	_motes.emission_ring_axis = Vector3.UP
	_motes.emission_ring_radius = RADIUS
	_motes.emission_ring_inner_radius = 0.6
	_motes.emission_ring_height = 0.5
	_motes.position.y = 0.45
	_motes.direction = Vector3.UP
	_motes.spread = 40.0
	_motes.gravity = Vector3(0.0, 0.03, 0.0)
	_motes.initial_velocity_min = 0.05
	_motes.initial_velocity_max = 0.16
	_motes.orbit_velocity_min = 0.0
	_motes.color_ramp = fade
	_motes.visibility_range_end = 40.0
	add_child(_motes)


func _hour() -> float:
	if _clock == null:
		var clocks := get_tree().root.find_children("*", "DayNightCycle", true, false)
		if clocks.is_empty():
			return 12.0
		_clock = clocks[0]
	return _clock.time_of_day
