## The kelpie of the Whisper Reeds (design/mechanics/incontro-kelpie.md), the free encounter,
## without the Chancery. By day only its wet hoofprints come out of the black pool. At night it
## grazes at the end of the tongue of mud: it kneels to Wren, drags whoever climbs on into the
## pool, charges who refuses it, and obeys whoever takes its bridle.
##
## Child of a StillmereWorld.
class_name KelpieScenes
extends Node

const CREATURE := &"kelpie"
## Where it grazes, where it looks while it does, and the deep of the pool [x, z].
const HOME := Vector2(246.0, -239.0)
const HOME_LOOKS := Vector2(238.0, -246.0)
const DEEP := Vector2(232.0, -224.0)
## The tongue of mud from the shore (gen_layout.py, KELPIE_TONGUE).
const TONGUE: Array[Vector2] = [
	Vector2(292, -283),
	Vector2(276, -270),
	Vector2(266, -258),
	Vector2(254, -250),
	Vector2(247, -241),
]
## It comes at nightfall and is gone by dawn (hours).
## Where its hoofprints run by day: from the edge of the pool to the grazing lawn.
const PRINTS: Array[Vector2] = [Vector2(240.7, -233.3), HOME]
const NIGHTFALL := 19.5
const DAWN := 5.5
## It never follows farther than this from home (m).
const LEASH := 26.0
## It is loaded when Wren is this near, and let go beyond the second distance (m).
const WAKE := 80.0
const SLEEP := 100.0
const SEEN_WITHIN := 24.0
const WATCH_TIME := 1.5
const CHARGE_SPEED := 9.0
const CHARGE_DAMAGE := 22.0
const CHARGE_KNOCK := 11.0
const DRAG_SPEED := 3.2
## Wren swings up in this time, to this height over the straight way (s, m); it bolts later (s).
const SWING_TIME := 0.7
const SWING_HEIGHT := 0.35
const MOUNT_TIME := 0.95
const THROW_TIME := 0.6
const DROWN_DAMAGE := 45.0
## The water closes over whoever is on its back at this depth (m).
const DROWN_DEPTH := 1.9
## It is out of sight under the pool at this depth (m).
const SUNK_DEPTH := 2.3
## A swing this close is a blow at it (m).
const BLOW_REACH := 2.2
const BRIDLE_REACH := 1.9
const MOUNT_REACH := 2.0
const STRUGGLE_ACTIONS: Array[StringName] = [&"attack_light", &"attack_heavy", &"jump", &"dodge"]

var mind := KelpieMind.new()
var kelpie: Kelpie
var mount_station: Station
var bridle_station: Station
var page_station: Station

var _world: StillmereWorld
var _day: DayNightCycle
var _player: Player
var _rider: RidePose
var _prints: Node3D
var _struggle_label: Label
var _veil := InkVeil.new()
var _ridden := 0.0
var _mounted_from := Vector3.ZERO
var _watched := 0.0
var _charge_to := Vector2.ZERO
var _charge_hit := false
var _blows := 0
## It went into the pool this night: it does not come back until the next.
var _spent := false


## Discs [x, z, radius] that the dressing keeps free: the grazing lawn and the tongue of mud.
static func footprints() -> Array:
	var out := [[HOME.x, HOME.y, 4.5]]
	for i in TONGUE.size() - 1:
		for step in 4:
			var at := TONGUE[i].lerp(TONGUE[i + 1], step / 4.0)
			out.append([at.x, at.y, 1.6])
	for i in PRINTS.size() * 3:
		var mark := PRINTS[0].lerp(PRINTS[1], i / 5.0)
		out.append([mark.x, mark.y, 1.1])
	return out


## Brings the encounter into the land: the mud of the tongue and of the track that comes out of
## the pool, both kept free of plants. It is the last to paint the ground, so it finishes the
## paint. Before the dressing.
static func settle(world: StillmereWorld, layer: int) -> void:
	world.ground.paint_line(TONGUE, 1.4, 1.6, layer)
	world.ground.paint_line(PRINTS, 0.8, 1.0, layer)
	world.ground.finish_paint()
	world.layout.data["trodden"] = world.layout.data.get("trodden", []) + footprints()
	world.add_child(KelpieScenes.new())


static func is_night(hour: float) -> bool:
	return hour >= NIGHTFALL or hour < DAWN


func _ready() -> void:
	_world = get_parent() as StillmereWorld
	if _world == null:
		return
	if not _world.is_node_ready():
		await _world.ready
	if _world.layout == null:
		return
	_day = _world.get_node_or_null("DayNightCycle") as DayNightCycle
	add_child(_veil)
	_prints = _hoofprints()
	add_child(_prints)
	mind.state_changed.connect(_on_state)
	_struggle_label = _make_label()
	Events.game_loaded.connect(func(_slot: int) -> void: reset())
	_world.rested.connect(func(_poi: String, _preset: String) -> void: reset())


## Back to the start of a night.
func reset() -> void:
	if mind.state == KelpieMind.State.DRAGGING:
		_let_go(false)
	_spent = false
	_sleep()


func hour() -> float:
	return _day.time_of_day if _day != null else 12.0


func _physics_process(delta: float) -> void:
	if _world == null or _world.layout == null:
		return
	if _player == null:
		_find_player()
		return
	var night := is_night(hour())
	if not night:
		_spent = false
	var away := Vector2(_player.global_position.x, _player.global_position.z).distance_to(HOME)
	if kelpie == null:
		if night and away < WAKE and not _spent and not _catalogued():
			_wake()
		return
	if (
		mind.state == KelpieMind.State.GONE
		or (
			away > SLEEP
			and mind.state != KelpieMind.State.DRAGGING
			and not _on_screen(kelpie.global_position + Vector3.UP)
		)
	):
		_sleep()
		return
	if not night and mind.state not in [KelpieMind.State.DRAGGING, KelpieMind.State.CHARGING]:
		mind.leave()
	_sense(delta)
	if mind.state == KelpieMind.State.DRAGGING:
		_drag(delta)
	else:
		mind.think(
			delta, _apart(), Vector2(kelpie.position.x, kelpie.position.z).distance_to(HOME) < 0.3
		)
		_act()
	_offer()


func _unhandled_input(event: InputEvent) -> void:
	if mind.state != KelpieMind.State.DRAGGING:
		return
	for action in STRUGGLE_ACTIONS:
		if InputMap.has_action(action) and event.is_action_pressed(action):
			_blows += 1
			return


## Wren takes the bridle, when its head is down.
func take_bridle() -> bool:
	if kelpie == null or not mind.take_bridle():
		return false
	GameSession.bestiary.sight(CREATURE)
	GameSession.bestiary.add_line(CREATURE, &"bridle")
	return true


## Wren climbs on its back.
func climb_on() -> void:
	if kelpie != null and mind.state == KelpieMind.State.INVITING:
		mind.mount()


## Wren writes it in the Bestiary, once it has bowed to the bridle.
func write_page() -> void:
	if mind.state != KelpieMind.State.BRIDLED:
		return
	GameSession.bestiary.catalogue(CREATURE)
	mind.leave()


func _catalogued() -> bool:
	return GameSession.bestiary.state_of(CREATURE) >= Bestiary.State.CATALOGUED


func _find_player() -> void:
	_player = _world.player as Player
	if _player != null:
		_player.attack_started.connect(_on_swing)


func _wake() -> void:
	kelpie = Kelpie.new()
	kelpie.name = "Kelpie"
	kelpie.ground = _world.height_at
	kelpie.water_level = _world.layout.water_level()
	add_child(kelpie)
	mind = KelpieMind.new()
	mind.state_changed.connect(_on_state)
	if _on_screen(Vector3(HOME.x, _world.height_at(HOME.x, HOME.y) + 1.0, HOME.y)):
		# Seen, it comes up out of the pool and walks to its grass.
		kelpie.place(DEEP, HOME)
		mind.go(KelpieMind.State.RETURNING)
	else:
		kelpie.place(HOME, HOME_LOOKS)
	mount_station = _add_station("UI.KELPIE.MOUNT", MOUNT_REACH, climb_on)
	bridle_station = _add_station("UI.KELPIE.BRIDLE", BRIDLE_REACH, func() -> void: take_bridle())
	page_station = _add_station("UI.KELPIE.PAGE", BRIDLE_REACH, write_page)


func _sleep() -> void:
	if kelpie != null:
		kelpie.queue_free()
		for station: Station in [mount_station, bridle_station, page_station]:
			station.queue_free()
	kelpie = null
	mount_station = null
	bridle_station = null
	page_station = null


func _add_station(text: String, reach: float, action: Callable) -> Station:
	var key := HintData.key_label(&"interact")
	var made := Station.create(tr(text).format({"key": key}), reach)
	made.used.connect(func(_who: Node3D) -> void: action.call())
	add_child(made)
	_open(made, false)
	return made


func _open(station: Station, open: bool) -> void:
	station.process_mode = PROCESS_MODE_INHERIT if open else PROCESS_MODE_DISABLED
	station.visible = open


func _offer() -> void:
	if kelpie == null:
		return
	var flank := kelpie.global_position
	var head := kelpie.head_point()
	mount_station.global_position = flank
	bridle_station.global_position = head
	page_station.global_position = head
	_open(mount_station, mind.state == KelpieMind.State.INVITING)
	_open(bridle_station, mind.can_take_bridle())
	_open(page_station, mind.state == KelpieMind.State.BRIDLED and not _catalogued())


func _apart() -> float:
	return kelpie.distance_to(_player.global_position)


## What Wren learns by looking at it.
func _sense(delta: float) -> void:
	var apart := _apart()
	if apart > SEEN_WITHIN or not _on_screen(kelpie.global_position + Vector3.UP):
		_watched = 0.0
		return
	GameSession.bestiary.sight(CREATURE)
	_watched += delta
	if _watched < WATCH_TIME:
		return
	match mind.state:
		KelpieMind.State.GRAZING:
			GameSession.bestiary.add_note(&"grazing_horse")
			GameSession.bestiary.add_line(CREATURE, &"mane")
		KelpieMind.State.INVITING:
			GameSession.bestiary.add_line(CREATURE, &"gentle")


func _on_screen(at: Vector3) -> bool:
	var camera := get_viewport().get_camera_3d()
	return camera == null or camera.is_position_in_frustum(at)


func _on_state(state: KelpieMind.State) -> void:
	if kelpie == null:
		return
	kelpie.halt()
	kelpie.face(Vector2.INF)
	kelpie.drip(state not in [KelpieMind.State.APPROACHING, KelpieMind.State.INVITING])
	match state:
		KelpieMind.State.GRAZING:
			kelpie.play(&"Graze", 0.8)
		KelpieMind.State.LOOKING:
			kelpie.play(&"Look")
		KelpieMind.State.INVITING:
			kelpie.play(&"Invite")
		KelpieMind.State.RISING:
			kelpie.play(&"Rise", 0.15)
		KelpieMind.State.REARING:
			kelpie.play(&"Rear", 0.2)
			kelpie.sound(&"neigh")
		KelpieMind.State.CHARGING:
			# It commits to where Wren stands now: a step aside is enough.
			var at := _flat(_player.global_position)
			var here := _flat(kelpie.global_position)
			_charge_to = _leashed(at + (at - here).normalized() * 4.0)
			_charge_hit = false
			kelpie.walk_to(_charge_to, CHARGE_SPEED, &"Run")
		KelpieMind.State.STUMBLING:
			kelpie.play(&"Shake", 0.25)
			if kelpie.depth() > 0.02:
				kelpie.splash()
		KelpieMind.State.DRAGGING:
			_take()
		KelpieMind.State.BRIDLED:
			kelpie.play(&"Yield", 0.3)
			kelpie.sound(&"neigh", 0.85)


func _act() -> void:
	var here := _flat(kelpie.global_position)
	var wren := _flat(_player.global_position)
	match mind.state:
		KelpieMind.State.LOOKING:
			kelpie.face(wren)
		KelpieMind.State.APPROACHING:
			# It stops side on, a step short, as a horse that offers its flank.
			var near := wren + (here - wren).normalized() * (KelpieMind.INVITE_REACH - 0.6)
			kelpie.walk_to(_leashed(near), 1.1)
		KelpieMind.State.INVITING:
			if kelpie.clip == &"Invite" and mind.time > 2.6:
				kelpie.play(&"InviteHold", 0.2)
		KelpieMind.State.REARING:
			kelpie.face(wren)
		KelpieMind.State.CHARGING:
			if not _charge_hit and kelpie.distance_to(_player.global_position) < 0.75:
				_strike(CHARGE_DAMAGE, CHARGE_KNOCK)
				_charge_hit = true
			if not kelpie.is_moving():
				mind.stumble()
		KelpieMind.State.RETURNING:
			if not kelpie.is_moving() and here.distance_to(HOME) >= 0.3:
				kelpie.walk_to(HOME, 1.3)
		KelpieMind.State.BRIDLED:
			kelpie.face(wren)
			if kelpie.clip == &"Yield" and mind.time > 3.0:
				kelpie.play(&"Bowed", 0.2)
		KelpieMind.State.LEAVING:
			_go_under()


## Down the lip and into the black water until it has closed over its head.
func _go_under() -> void:
	if not kelpie.is_moving() and _flat(kelpie.global_position).distance_to(DEEP) > 0.5:
		kelpie.walk_to(DEEP, 1.9)
		kelpie.sound(&"plunge", 0.9)
	if kelpie.depth() > SUNK_DEPTH:
		_spent = true
		mind.go(KelpieMind.State.GONE)


func _take() -> void:
	_blows = 0
	_ridden = 0.0
	_mounted_from = _player.global_position
	_player.set_physics_process(false)
	_player.velocity = Vector3.ZERO
	var skeletons := _player.find_children("*", "Skeleton3D", true, false)
	if not skeletons.is_empty():
		_rider = RidePose.new()
		_rider.influence = 0.0
		skeletons[0].add_child(_rider)
	# It gets up under Wren as they settle, and only then it bolts.
	kelpie.play(&"Rise", 0.15)


func _drag(delta: float) -> void:
	var blows := _blows
	_blows = 0
	var still := _ridden < MOUNT_TIME
	_ridden += delta
	_carry()
	if still:
		if _ridden >= MOUNT_TIME:
			_bolt()
		return
	if kelpie.depth() > 0.1 and Engine.get_physics_frames() % 18 == 0:
		kelpie.splash()
	var drowned := kelpie.depth() > DROWN_DEPTH
	match mind.drag(delta, blows, drowned):
		KelpieMind.Drag.FREED:
			GameSession.bestiary.add_line(CREATURE, &"sticks")
			_let_go(true)
		KelpieMind.Drag.DROWNED:
			GameSession.bestiary.add_line(CREATURE, &"sticks")
			kelpie.sound(&"plunge")
			_veil.sweep(_wake_on_the_mud)


func _bolt() -> void:
	kelpie.sound(&"neigh", 1.1)
	kelpie.walk_to(DEEP, DRAG_SPEED, &"Run")
	# A heavy lurching canter, not yet the full gallop.
	kelpie.play(&"Run", 0.35, 0.8)
	_struggle_label.text = tr("UI.KELPIE.STRUGGLE")
	_struggle_label.visible = true


## Holds Wren on its back; at first they swing themselves up from where they stood.
func _carry() -> void:
	# Their feet hang below the back: the node of Wren is at their feet.
	var seat := kelpie.back_point() + Vector3.DOWN * 0.85
	var up := smoothstep(0.0, SWING_TIME, _ridden)
	_player.global_position = (
		_mounted_from.lerp(seat, up) + Vector3.UP * sin(up * PI) * SWING_HEIGHT
	)
	if _rider != null:
		_rider.influence = smoothstep(0.15 * SWING_TIME, SWING_TIME, _ridden)
	var visual := _player.get_node_or_null("Visual") as Node3D
	if visual != null:
		var along := kelpie.global_rotation.y + PI
		visual.global_rotation.y = lerp_angle(
			visual.global_rotation.y, along, clampf(up * up + 0.1, 0.0, 1.0)
		)


func _let_go(thrown: bool) -> void:
	_struggle_label.visible = false
	if _rider != null:
		_rider.queue_free()
		_rider = null
	if _player == null:
		return
	_player.velocity = Vector3.ZERO
	if thrown and kelpie != null:
		kelpie.halt()
		kelpie.splash()
		_throw()
	else:
		_player.set_physics_process(true)


## Thrown off towards the shore, in an arc.
func _throw() -> void:
	var from := _player.global_position
	var here := _flat(kelpie.global_position)
	var land := here + (HOME - here).limit_length(3.0)
	var to := Vector3(land.x, _world.height_at(land.x, land.y) + 0.2, land.y)
	var flight := create_tween()
	flight.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	flight.tween_method(
		func(t: float) -> void:
			_player.global_position = from.lerp(to, t) + Vector3.UP * 4.0 * t * (1.0 - t) * 0.9,
		0.0,
		1.0,
		THROW_TIME
	)
	flight.tween_callback(_player.set_physics_process.bind(true))


func _wake_on_the_mud() -> void:
	_let_go(false)
	var spot := TONGUE[TONGUE.size() - 2]
	_player.global_position = Vector3(spot.x, _world.height_at(spot.x, spot.y) + 0.2, spot.y)
	_strike(DROWN_DAMAGE, 0.0)
	if kelpie != null:
		kelpie.place(HOME, HOME_LOOKS)


## A blow on Wren through their guard and dodge, as any creature's.
func _strike(damage: float, knock: float) -> void:
	var hurtbox := _player.get_node_or_null("Hurtbox") as Hurtbox
	if hurtbox == null:
		return
	var info := DamageInfo.new()
	info.attacker = kelpie
	info.amount = damage
	info.poise_damage = damage
	info.knockback = knock
	info.parryable = false
	info.heavy = true
	info.hitstop = 0.08
	if kelpie != null:
		var way := _player.global_position - kelpie.global_position
		info.direction = Vector3(way.x, 0.0, way.z).normalized()
	hurtbox.receive_hit(info)


func _on_swing(_attack: AttackData) -> void:
	if kelpie != null and kelpie.distance_to(_player.global_position) < BLOW_REACH:
		mind.provoke()


## A point no farther from home than it will go.
func _leashed(at: Vector2) -> Vector2:
	return HOME + (at - HOME).limit_length(LEASH)


static func _flat(at: Vector3) -> Vector2:
	return Vector2(at.x, at.z)


func _make_label() -> Label:
	var layer := CanvasLayer.new()
	layer.layer = 6
	add_child(layer)
	var label := Label.new()
	label.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	label.grow_horizontal = Control.GROW_DIRECTION_BOTH
	label.offset_top = -170.0
	label.offset_bottom = -130.0
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override(&"font_size", 30)
	label.add_theme_color_override(&"font_color", UiPalette.PAPER)
	label.add_theme_color_override(&"font_outline_color", Color("#2b1c12"))
	label.add_theme_constant_override(&"outline_size", 8)
	label.visible = false
	layer.add_child(label)
	return label


## Horseshoe puddles on the mud, out of the pool and up to where it grazes: the clue by day.
func _hoofprints() -> Node3D:
	var root := Node3D.new()
	root.name = "Hoofprints"
	var from := PRINTS[0]
	var way := (HOME - from).normalized()
	var steps := int(from.distance_to(HOME) / 0.55)
	for i in steps:
		var side := way.orthogonal() * (0.2 if i % 2 == 0 else -0.2)
		var at := from + way * i * 0.55 + side
		if _world.height_at(at.x, at.y) < _world.layout.water_level() + 0.04:
			continue
		var mark := HoofPrint.new()
		var normal := _world.terrain.data.get_normal(Vector3(at.x, 0.0, at.y))
		if not normal.is_finite():
			normal = Vector3.UP
		var ahead := Vector3(way.x, 0.0, way.y).slide(normal).normalized()
		mark.transform = Transform3D(
			Basis(normal.cross(ahead), normal, ahead),
			Vector3(at.x, _world.height_at(at.x, at.y), at.y)
		)
		# No two steps fall the same.
		mark.rotate_object_local(Vector3.UP, 0.17 * sin(i * 2.3))
		root.add_child(mark)
	var clue := Area3D.new()
	clue.collision_layer = 0
	clue.collision_mask = Station.LAYER_PLAYER_BODY
	var reach := SphereShape3D.new()
	reach.radius = 2.5
	var collider := CollisionShape3D.new()
	collider.shape = reach
	clue.add_child(collider)
	var middle := from.lerp(HOME, 0.6)
	clue.position = Vector3(middle.x, _world.height_at(middle.x, middle.y), middle.y)
	clue.body_entered.connect(
		func(body: Node3D) -> void:
			if body.is_in_group(&"player"):
				GameSession.bestiary.add_note(&"hoof_pools")
	)
	root.add_child(clue)
	return root
