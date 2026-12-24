## The runaway wheel (design/levels/stillmere/dungeon-sentina-wyrmcrest.md, section 7): a machine,
## so nothing is killed. Phase 1 asks to read the rhythm and break the two brake pins, phase 2 to
## use the water and reach the sluice on the balcony, phase 3 to hook the drum while the wheel,
## out of its bearing, is stuck after ploughing the floor. Numbers come from data/sentina_boss.json.
## Every tell is drawn in red ink on the floor before the blow; a death restarts the phase reached.
class_name SentinaBoss
extends Node3D

## A new phase began (1, 2, 3).
signal phase_started(phase: int)
## The wheel is still: the fight is over.
signal defeated

const PATH := "res://src/levels/sentina/data/sentina_boss.json"
const RED_INK := Color(0.72, 0.16, 0.12, 0.6)
const POOL_INK := Color(0.2, 0.34, 0.36, 0.75)
const CREATURE_HURT_LAYER := 16
const WHEEL_SPIN := 1.3
## Above this height Wren is out of the reach of the wheel and of the drum (m).
const FLOOR_REACH := 2.0


## One of the two pegs that hold the brake: the pole breaks it.
class BrakePin:
	extends Node3D
	signal broken
	var health := 30.0

	func can_be_hit() -> bool:
		return health > 0.0

	func apply_damage(info: DamageInfo) -> float:
		var taken := minf(info.amount, health)
		health -= taken
		if health <= 0.0:
			visible = false
			broken.emit()
		return taken


var data: Dictionary
var world: SentinaGraybox
var wheel: Node3D
var phase := 0
var active := false
var pins: Array[BrakePin] = []
var hooks := 0
## "rest", "sweep_warn", "sweep", "bucket_warn", "pool", "plough_warn", "roll", "stuck".
var move := &"rest"

var _clock := 0.0
var _turn := 0
var _water_step := 0
var _water_clock := 0.0
var _mark: MeshInstance3D
var _struck := false
var _lane := 0.0
var _roll_from := 0.0
var _roll_to := 0.0
var _home := Transform3D.IDENTITY


static func load_data() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(PATH))


## Binds the boss to the level and to the wheel it drives.
func setup(level: SentinaGraybox, great_wheel: Node3D) -> void:
	data = load_data()
	world = level
	wheel = great_wheel
	_home = wheel.transform
	Events.actor_died.connect(_on_actor_died)


## Starts the fight, or takes it up again from the phase already reached.
func start() -> void:
	if active or world.has_flag(&"ruota_ferma"):
		return
	active = true
	_enter(maxi(phase, 1))


func _physics_process(delta: float) -> void:
	if not active:
		return
	wheel.rotate_x(delta * WHEEL_SPIN * (0.0 if move == &"stuck" else 1.0))
	# Outside its hall the machine only turns, and waits for Wren to come back.
	if move == &"rest" and not _wren_in_hall():
		_clock = 0.0
		return
	_clock += delta
	if phase == 3:
		_plough(delta)
		return
	if phase == 2:
		_cycle_water(delta)
	_attack()


## The pole on the drum: only while the wheel is stuck and within reach.
func hook() -> bool:
	var player := world.player
	if not active or phase != 3 or move != &"stuck" or player == null:
		return false
	# The drum is hooked from the floor, not from the balcony.
	if player.global_position.y > FLOOR_REACH:
		return false
	var away := (
		Vector2(player.global_position.x, player.global_position.z)
		- Vector2(wheel.position.x, wheel.position.z)
	)
	var reach: float = data["plough"]["hook_reach"]
	if absf(away.x) > reach or absf(away.y) > reach:
		return false
	hooks += 1
	_struck = true
	Feedback.emit(Feedback.Tier.MEDIUM, player.global_position + Vector3.UP, Feedback.GOLD, 0.08)
	if hooks >= int(data["plough"]["hooks"]):
		defeat()
	else:
		_next(&"rest")
	return true


## The sluice on the balcony: holds the water and lets the wheel loose.
func stop_water() -> bool:
	if not active or phase != 2:
		return false
	world.set_water("mid")
	_enter(3)
	return true


func defeat() -> void:
	active = false
	move = &"rest"
	_clear_mark()
	for pin in pins:
		pin.queue_free()
	pins.clear()
	# The wheel stops and stops lifting: the lake drains and the way down to the Throat is dry.
	world.set_water("low")
	world.set_flag(&"ruota_ferma")
	defeated.emit()


func _enter(next: int) -> void:
	phase = next
	_turn = 0
	_next(&"rest")
	if phase == 1:
		_build_pins()
	elif phase == 2:
		_water_step = 0
		_water_clock = float(data["water_hold"])
	phase_started.emit(phase)


func _next(state: StringName) -> void:
	move = state
	_clock = 0.0
	if state == &"rest":
		_clear_mark()


func _cycle_water(delta: float) -> void:
	_water_clock += delta
	if _water_clock < float(data["water_hold"]) or world.is_water_moving():
		return
	var steps: Array = data["water_cycle"]
	world.set_water(steps[_water_step % steps.size()])
	_water_step += 1
	_water_clock = 0.0


## Phases 1 and 2: a paddle sweeping one side of the frame, then a bucket tipping over Wren.
func _attack() -> void:
	var sweep: Dictionary = data["sweep"]
	var bucket: Dictionary = data["bucket"]
	match move:
		&"rest":
			if _clock < float(data["pause"]):
				return
			_turn += 1
			_struck = false
			var at := world.player.global_position
			if _turn % 2 == 1:
				var side := -1.0 if at.x < wheel.position.x else 1.0
				# The paddle reaches from the frame outwards, on Wren's side of the wheel.
				var out := float(sweep["half_width"]) + 1.5
				var centre := Vector3(wheel.position.x + side * out, 0.0, at.z)
				_draw_mark(
					centre, Vector2(sweep["half_width"], sweep["half_depth"]) * 2.0, RED_INK, false
				)
				_next(&"sweep_warn")
			else:
				var size := Vector2.ONE * float(bucket["radius"]) * 2.0
				_draw_mark(Vector3(at.x, 0.0, at.z), size, RED_INK, true)
				_next(&"bucket_warn")
		&"sweep_warn":
			if _clock >= float(sweep["warn"]):
				_next(&"sweep")
		&"sweep":
			if not _struck and _in_box(sweep["half_width"], sweep["half_depth"]):
				_strike(sweep["damage"], true)
			if _clock >= float(sweep["active"]):
				_next(&"rest")
		&"bucket_warn":
			if _clock >= float(bucket["warn"]):
				if _in_circle(bucket["radius"]):
					_strike(bucket["damage"], false)
				# The blow may have felled her: the phase is already reset.
				if not active:
					return
				(_mark.material_override as StandardMaterial3D).albedo_color = POOL_INK
				_next(&"pool")
		&"pool":
			# The spilled water drags at the legs.
			if _in_circle(bucket["radius"]):
				world.player.environment_speed_scale = 0.5
			if _clock >= float(bucket["pool"]):
				_next(&"rest")


## Phase 3: the wheel picks Wren's lane, rolls down it and stays stuck for a moment.
func _plough(_delta: float) -> void:
	var plough: Dictionary = data["plough"]
	match move:
		&"rest":
			if _clock < float(data["pause"]):
				return
			var lanes: Array = plough["lanes"]
			var at := world.player.global_position
			_lane = lanes[0] if absf(at.x - lanes[0]) < absf(at.x - lanes[1]) else lanes[1]
			var near: float = plough["from"]
			var far: float = plough["to"]
			# It starts from the end away from Wren and runs towards her.
			_roll_from = near if at.z > (near + far) * 0.5 else far
			_roll_to = far if _roll_from == near else near
			wheel.position = Vector3(_lane, world.layout.data["wheel"]["radius"], _roll_from)
			var length := far - near + 4.0
			var width: float = float(plough["half_width"]) * 2.0
			_draw_mark(
				Vector3(_lane, 0.0, (near + far) * 0.5), Vector2(width, length), RED_INK, false
			)
			_next(&"plough_warn")
		&"plough_warn":
			if _clock >= float(plough["warn"]):
				_struck = false
				_next(&"roll")
		&"roll":
			var t := clampf(_clock / float(plough["roll"]), 0.0, 1.0)
			wheel.position.z = lerpf(_roll_from, _roll_to, t * t)
			var at := world.player.global_position
			var under := absf(at.x - _lane) <= float(plough["half_width"])
			if (
				not _struck
				and under
				and absf(at.z - wheel.position.z) <= 2.0
				and at.y < FLOOR_REACH
			):
				_strike(plough["damage"], false)
			if t >= 1.0:
				_clear_mark()
				_next(&"stuck")
				Feedback.emit(Feedback.Tier.MEDIUM, wheel.position, Feedback.DUST, 0.1)
		&"stuck":
			if _clock >= float(plough["stuck"]):
				_next(&"rest")


func _wren_in_hall() -> bool:
	var at := world.player.global_position
	return SentinaLayout.rect_of(world.layout.space("ruota")).has_point(Vector2(at.x, at.z))


func _in_box(half_width: float, half_depth: float) -> bool:
	var away := world.player.global_position - _mark.global_position
	return absf(away.x) <= half_width and absf(away.z) <= half_depth and away.y < FLOOR_REACH


func _in_circle(radius: float) -> bool:
	var away := world.player.global_position - _mark.global_position
	return Vector2(away.x, away.z).length() <= radius and away.y < FLOOR_REACH


## One red-ink blow: it cannot be parried; the sweep passes under a jump.
func _strike(amount: float, jumpable: bool) -> void:
	_struck = true
	var player := world.player
	var info := DamageInfo.new()
	info.attacker = self
	info.amount = amount
	info.knockback = 4.0
	info.parryable = false
	info.jumpable = jumpable
	var away := player.global_position - Vector3(wheel.position.x, player.global_position.y, 12.0)
	info.direction = Vector3(away.x, 0.0, away.z).normalized()
	(player.get_node("Hurtbox") as Hurtbox).receive_hit(info)


func _draw_mark(at: Vector3, size: Vector2, ink: Color, round_shape: bool) -> void:
	_clear_mark()
	_mark = MeshInstance3D.new()
	if round_shape:
		var disc := CylinderMesh.new()
		disc.top_radius = size.x * 0.5
		disc.bottom_radius = size.x * 0.5
		disc.height = 0.04
		_mark.mesh = disc
	else:
		var slab := BoxMesh.new()
		slab.size = Vector3(size.x, 0.04, size.y)
		_mark.mesh = slab
	var paint := StandardMaterial3D.new()
	paint.albedo_color = ink
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mark.material_override = paint
	add_child(_mark)
	_mark.global_position = at + Vector3.UP * 0.06


func _clear_mark() -> void:
	if _mark != null:
		_mark.queue_free()
		_mark = null


func _build_pins() -> void:
	if not pins.is_empty():
		return
	for spot: Array in data["pins"]:
		var pin := BrakePin.new()
		pin.health = data["pin_health"]
		pin.position = Vector3(spot[0], spot[1], spot[2])
		pin.add_child(SentinaProps.create("brake_pin"))
		var hurtbox := Hurtbox.new()
		hurtbox.collision_layer = CREATURE_HURT_LAYER
		hurtbox.collision_mask = 0
		hurtbox.damageable = pin
		hurtbox.receiver = pin
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(0.8, 1.6, 0.8)
		shape.shape = box
		shape.position.y = 0.9
		hurtbox.add_child(shape)
		pin.add_child(hurtbox)
		pin.broken.connect(_on_pin_broken)
		add_child(pin)
		pins.append(pin)


func _on_pin_broken() -> void:
	for pin in pins:
		if pin.health > 0.0:
			return
	_enter(2)


## A fall restarts the phase reached: the wheel goes back to its bearing. The Player respawns by
## herself; the level then puts her at the door of the hall.
func _on_actor_died(actor: Node) -> void:
	if not active or actor != world.player:
		return
	active = false
	_next(&"rest")
	wheel.transform = _home
	world.set_water("mid")
	var entry: Array = data["entry"]
	world.restart_at = Vector3(entry[0], entry[1], entry[2])
