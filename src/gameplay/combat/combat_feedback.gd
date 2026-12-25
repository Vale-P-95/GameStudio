## Camera shake, hit-stop and particle bursts for the whole level.
##
## The single owner of game speed (skill `game-feel`): hit-stop and slow
## motion share one deadline, keep the slowest scale, and restore the scale
## that was active before the first request. Shake uses decaying trauma
## (Squirrel Eiserloh's model) on `h_offset`/`v_offset`, which Phantom
## Camera does not touch, and decays in real time so it never freezes
## off-centre during a hit-stop. Bursts come from small pools.
class_name CombatFeedback
extends Node

const POOL_SIZE := 6
## Bright bursts allowed per real second (WCAG 2.3.1, I-103).
const MAX_FLASHES_PER_SECOND := 3

@export var camera: Camera3D
@export var tiers: FeedbackTiers
@export var max_offset: float = 0.25
## Metres the view is shoved by a light and by a heavy blow.
@export var light_kick: float = 0.07
@export var heavy_kick: float = 0.16
## Trauma lost per real second.
@export var trauma_decay: float = 1.6
## Time scale while hit-stop is active.
@export var hitstop_scale: float = 0.05
@export var enable_hitstop := true

var trauma := 0.0
## Camera shove along the last blow, in metres on screen, and its speed.
var kick := Vector2.ZERO
var _kick_speed := Vector2.ZERO
var _noise := FastNoiseLite.new()
var _time := 0.0
var _last_usec := 0
var _slow_until := 0
var _speed_before := 1.0
var _pools: Dictionary[StringName, Array] = {}
var _next: Dictionary[StringName, int] = {}
var _flash_times: Array[int] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if tiers == null:
		tiers = FeedbackTiers.new()
	_noise.frequency = 2.0
	_last_usec = Time.get_ticks_usec()
	Events.feedback_requested.connect(_on_feedback_requested)
	Events.feedback_event.connect(_on_feedback_event)
	Events.hit_landed.connect(_on_hit_landed)
	_pools[Feedback.INK] = _make_pool(_ink_material(), 0.05)
	_pools[Feedback.DUST] = _make_pool(_dust_material(), 0.12)
	_pools[Feedback.GOLD] = _make_pool(_gold_material(), 0.06)


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var real_dt := (now - _last_usec) / 1_000_000.0
	_last_usec = now
	if _slow_until > 0 and now >= _slow_until:
		_restore_speed()
	_time += real_dt
	trauma = maxf(trauma - trauma_decay * real_dt, 0.0)
	if camera == null:
		return
	var amount := max_offset * trauma * trauma
	_step_kick(minf(real_dt, 1.0 / 30.0))
	camera.h_offset = amount * _noise.get_noise_2d(_time * 60.0, 0.0) + kick.x
	camera.v_offset = amount * _noise.get_noise_2d(0.0, _time * 60.0) + kick.y


func _exit_tree() -> void:
	_restore_speed()


## Shoves the view `distance` metres the way a blow travels, then lets it
## spring back. A blow straight into the screen dips it instead.
func add_kick(direction: Vector3, distance: float) -> void:
	var settings := GameSession.accessibility
	if camera == null or settings.reduce_camera_motion:
		return
	var local := camera.global_basis.inverse() * direction.normalized()
	var across := Vector2(local.x, local.y - 0.5 * absf(local.z))
	_kick_speed += across * distance * 34.0 * settings.shake_strength


## Adds camera trauma, clamped to 1 and scaled by the comfort setting.
func add_trauma(value: float) -> void:
	var strength := GameSession.accessibility.shake_strength
	trauma = minf(trauma + maxf(value, 0.0) * strength, 1.0)


## Freezes the game for `seconds` of real time, scaled by the comfort
## setting (0 never freezes).
func hitstop(seconds: float) -> void:
	if enable_hitstop:
		slow_time(hitstop_scale, seconds * GameSession.accessibility.hitstop_strength)


## Motors and seconds a feedback event sends to the controller (I-161):
## zero for dust (steps, landings) and with vibration turned off.
func rumble_of(tier: int, kind: StringName) -> Vector3:
	var strength := GameSession.accessibility.vibration_strength
	if kind == Feedback.DUST or strength <= 0.0:
		return Vector3.ZERO
	var motors := tiers.rumble_for(tier)
	return Vector3(motors.x * strength, motors.y * strength, motors.z)


## True if a bright burst may play now: never with reduced flashing, and
## at most `MAX_FLASHES_PER_SECOND` in any second. Counts the flash when
## it returns true.
func allow_flash() -> bool:
	if GameSession.accessibility.reduce_flashing:
		return false
	var now := Time.get_ticks_usec()
	while not _flash_times.is_empty() and now - _flash_times[0] >= 1_000_000:
		_flash_times.pop_front()
	if _flash_times.size() >= MAX_FLASHES_PER_SECOND:
		return false
	_flash_times.append(now)
	return true


## Runs the game at `scale` for `seconds` of real time. Overlapping calls
## keep the slowest scale until the latest deadline.
func slow_time(scale: float, seconds: float) -> void:
	if seconds <= 0.0 or not is_inside_tree():
		return
	if _slow_until == 0:
		_speed_before = Engine.time_scale
	_slow_until = maxi(_slow_until, Time.get_ticks_usec() + ceili(seconds * 1_000_000.0))
	Engine.time_scale = minf(Engine.time_scale, maxf(scale, 0.0))


## True while a hit-stop or slow motion holds the game speed.
func is_slowed() -> bool:
	return _slow_until > 0


## Plays a burst of `count` particles of `kind` at `position`.
func burst(kind: StringName, position: Vector3, count: int) -> void:
	var pool: Array = _pools.get(kind, [])
	if pool.is_empty() or count <= 0:
		return
	var index: int = _next.get(kind, 0)
	_next[kind] = (index + 1) % pool.size()
	var emitter: GPUParticles3D = pool[index]
	emitter.global_position = position
	emitter.amount_ratio = clampf(float(count) / emitter.amount, 0.0, 1.0)
	emitter.restart()


func _step_kick(delta: float) -> void:
	_kick_speed += (-320.0 * kick - 24.0 * _kick_speed) * delta
	kick += _kick_speed * delta


func _on_hit_landed(info: DamageInfo) -> void:
	var strong := info.heavy or info.weak_point
	add_kick(info.direction, heavy_kick if strong else light_kick)


func _vibrate(motors: Vector3) -> void:
	# Nothing shakes on the desk while keyboard and mouse are playing.
	if motors == Vector3.ZERO or HintData.device == InputGlyphs.Device.KEYBOARD:
		return
	for pad in Input.get_connected_joypads():
		Input.start_joy_vibration(pad, motors.x, motors.y, motors.z)


func _restore_speed() -> void:
	if _slow_until > 0:
		Engine.time_scale = _speed_before
		_slow_until = 0


func _on_feedback_requested(value: float, seconds: float) -> void:
	add_trauma(value)
	hitstop(seconds)


func _on_feedback_event(tier: int, position: Vector3, kind: StringName, stop: float) -> void:
	add_trauma(tiers.trauma_for(tier))
	hitstop(stop if stop >= 0.0 else tiers.hitstop_for(tier))
	_vibrate(rumble_of(tier, kind))
	# Large ink bursts and gold splashes are the bright ones: past the
	# flash limit they play as a plain medium ink burst.
	var bright := kind == Feedback.GOLD or (kind == Feedback.INK and tier == Feedback.Tier.LARGE)
	if bright and not allow_flash():
		kind = Feedback.INK
		tier = mini(tier, Feedback.Tier.MEDIUM)
	burst(kind, position, tiers.particles_for(tier))


func _make_pool(material: ParticleProcessMaterial, size: float) -> Array:
	var quad := QuadMesh.new()
	quad.size = Vector2(size, size)
	var draw := StandardMaterial3D.new()
	draw.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	draw.vertex_color_use_as_albedo = true
	draw.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	draw.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	draw.albedo_texture = _spark_texture()
	quad.material = draw
	var pool: Array = []
	for i in POOL_SIZE:
		var emitter := GPUParticles3D.new()
		emitter.amount = 40
		emitter.one_shot = true
		emitter.emitting = false
		emitter.explosiveness = 0.95
		emitter.lifetime = 0.6
		emitter.process_material = material
		emitter.draw_pass_1 = quad
		emitter.local_coords = false
		add_child(emitter)
		pool.append(emitter)
	return pool


## A soft round dot: bare quads read as flying squares.
func _spark_texture() -> GradientTexture2D:
	var gradient := Gradient.new()
	gradient.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
	gradient.colors = PackedColorArray([Color.WHITE, Color.WHITE, Color(1.0, 1.0, 1.0, 0.0)])
	var texture := GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = 32
	texture.height = 32
	return texture


func _ink_material() -> ParticleProcessMaterial:
	var mat := ParticleProcessMaterial.new()
	mat.direction = Vector3.UP
	mat.spread = 70.0
	mat.initial_velocity_min = 2.5
	mat.initial_velocity_max = 5.5
	mat.gravity = Vector3(0.0, -14.0, 0.0)
	mat.scale_min = 0.6
	mat.scale_max = 1.6
	mat.color_ramp = _ramp(UiPalette.LIVING_INK, Color(UiPalette.GOLD, 0.0))
	return mat


func _gold_material() -> ParticleProcessMaterial:
	var mat := _ink_material()
	mat.initial_velocity_max = 6.5
	mat.color_ramp = _ramp(UiPalette.GOLD, Color(UiPalette.GOLD, 0.0))
	return mat


func _dust_material() -> ParticleProcessMaterial:
	var mat := ParticleProcessMaterial.new()
	mat.direction = Vector3.UP
	mat.spread = 85.0
	mat.initial_velocity_min = 0.6
	mat.initial_velocity_max = 1.8
	mat.gravity = Vector3(0.0, -1.0, 0.0)
	mat.damping_min = 2.0
	mat.damping_max = 3.0
	mat.scale_min = 1.0
	mat.scale_max = 2.5
	mat.color_ramp = _ramp(Color(0.55, 0.5, 0.4, 0.7), Color(0.55, 0.5, 0.4, 0.0))
	return mat


func _ramp(from: Color, to: Color) -> GradientTexture1D:
	var gradient := Gradient.new()
	gradient.set_color(0, from)
	gradient.set_color(1, to)
	var tex := GradientTexture1D.new()
	tex.gradient = gradient
	return tex
