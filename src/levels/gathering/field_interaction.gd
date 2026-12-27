## What the interact key does in a land (D-057): pick up the gathering point
## underfoot, or rest and open the binder's bench. Also puts the belt on the
## Stores and tells the HUD what can be done here.
class_name FieldInteraction
extends Node

const TOOLS_DIR := "res://src/resources/tools"
## Seconds of kneeling for something on the ground, and of reaching to a table.
const KNEEL_TIME := 2.2
const REACH_TIME := 1.4
## Radius cleared of grass around a collectible (m).
const CLEARING := 1.6

## Gathering points of this land, or null where there are none yet.
var gathering: Gathering
## Collectibles of this land, or null where there are none yet.
var collectibles: Collectibles
## Land weapons of this land, or null where there are none yet.
var weapon_finds: WeaponFinds
var catalog := ItemCatalog.new()
## Loose objects of rooms and lands.
var props: PropHandler
var _world: StillmereWorld
var _player: Player
var _stores: Stores
var _animator: PlayerAnimator
var _rig: EquipmentRig
var _hands_free := false
var _prompt: String = ""
var _busy := false
## Wren's numbers before the passive skills.
var _base_stats: PlayerStats
var _rng := RandomNumberGenerator.new()


func setup(world: StillmereWorld, player: Player, stores: Stores) -> void:
	_world = world
	_player = player
	_stores = stores


func _ready() -> void:
	_bind_kit()
	_bind_skills()
	for node in _player.find_children("*", "PlayerAnimator", true, false):
		_animator = node
	for node in _player.find_children("*", "EquipmentRig", true, false):
		_rig = node
	props = PropHandler.new()
	props.name = "Props"
	props.setup(_player, _stores, GameSession.props, catalog)
	add_child(props)
	_build_collectibles()
	_build_weapon_finds()
	_carry_weapons()
	GameSession.arsenal.changed.connect(_carry_weapons)
	if _world.gathering_path == "":
		return
	gathering = Gathering.new()
	gathering.name = "Gathering"
	_world.add_child(gathering)
	var water := _world.layout.water_level() if _world.layout.has_water() else -INF
	gathering.build(
		_world.gathering_path, _world.height_at, water, StillmereWorld.LAYER_PLAYER_BODY
	)


func _process(_delta: float) -> void:
	_free_hands(_busy or props.mode == PropHandler.Mode.HOLDING)
	var text := ""
	var point := gathering.in_reach(_player) if gathering != null else null
	var spot := collectibles.in_reach(_player) if collectibles != null else null
	var arms := weapon_finds.in_reach(_player) if weapon_finds != null else null
	var values := {"key": HintData.key_label(&"interact")}
	if _at_a_door():
		text = ""  # the same key opens the door, which has its own prompt
	elif props.prompt(values["key"]) != "":
		text = props.prompt(values["key"])
	elif arms != null:
		var found := WeaponFindsData.weapon(arms.weapon_id)
		values["name"] = tr(found.display_name) if found != null else ""
		text = tr(arms.prompt_key()).format(values)
	elif weapon_finds != null and weapon_finds.at_stall(_player):
		text = tr("UI.HUD.OPEN_STALL").format(values)
	elif spot != null:
		values["name"] = tr(Collection.key(spot.id, "NAME"))
		text = tr(spot.prompt_key()).format(values)
	elif point != null:
		values["name"] = Gathering.item_name(point, catalog)
		text = tr("UI.HUD.GATHER_PROMPT").format(values)
	elif _rest_point_in_reach() != "":
		text = tr("UI.HUD.REST_PROMPT").format(values)
	if text != _prompt:
		_prompt = text
		Events.action_prompt_changed.emit(text)


func _at_a_door() -> bool:
	return _world.visits != null and _world.visits.offered() != &""


## Weapons leave Wren's hands while she picks something up or carries it.
func _free_hands(free: bool) -> void:
	if _rig != null and free != _hands_free:
		_hands_free = free
		_rig.set_hands_free(free)
		if _animator != null:
			_animator.set_hands_free(free)


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("interact"):
		return
	if _busy:
		return
	if _use_prop() or _take_weapon_with_gesture():
		get_viewport().set_input_as_handled()
		return
	if weapon_finds != null and weapon_finds.at_stall(_player) and not _at_a_door():
		open_stall()
		get_viewport().set_input_as_handled()
		return
	if _collect_with_gesture() or _gather_with_gesture():
		get_viewport().set_input_as_handled()
		return
	var poi := _rest_point_in_reach()
	if poi != "":
		var land := _world.scene_file_path
		GameSession.travel.note_refuge(land, poi, _player.global_position)
		_world.rest(poi)
		open_bench()
		get_viewport().set_input_as_handled()


func _use_prop() -> bool:
	if props.mode == PropHandler.Mode.IDLE and props.target == null:
		return false
	var taking := props.mode == PropHandler.Mode.IDLE
	taking = taking and props.action_of(props.target) != "examine"
	if not taking:
		return props.use()
	var body := props.target
	_gesture(body.global_position, props.use)
	return true


func _collect_with_gesture() -> bool:
	var spot := collectibles.in_reach(_player) if collectibles != null else null
	if spot == null:
		return false
	_gesture(spot.global_position, collectibles.collect.bind(spot, GameSession.skills))
	return true


func _take_weapon_with_gesture() -> bool:
	var spot := weapon_finds.in_reach(_player) if weapon_finds != null else null
	if spot == null:
		return false
	_gesture(spot.global_position, weapon_finds.take.bind(spot, _stores, catalog))
	return true


func _gather_with_gesture() -> bool:
	var point := gathering.in_reach(_player) if gathering != null else null
	if point == null:
		return false
	_gesture(point.global_position, gather)
	return true


## Wren turns to `at` and reaches for it; `act` happens when the hand arrives.
func _gesture(at: Vector3, act: Callable) -> void:
	_busy = true
	var to := at - _player.global_position
	var visual := _player.get("visual") as Node3D
	if visual != null and Vector2(to.x, to.z).length() > 0.05:
		visual.rotation.y = MovementMath.yaw_of(to)
	_player.input.move = Vector2.ZERO
	_player.velocity = Vector3.ZERO
	_player.read_device_input = false
	var high := to.y > 0.5
	var seconds := REACH_TIME if high else KNEEL_TIME
	if _animator != null:
		_animator.gesture(&"reach" if high else &"pickup", seconds)
	await get_tree().create_timer(seconds * 0.55).timeout
	act.call()
	await get_tree().create_timer(seconds * 0.45).timeout
	_player.read_device_input = true
	_busy = false


## Picks up the gathering point Wren stands on. False if there is none.
func gather() -> bool:
	var point := gathering.in_reach(_player) if gathering != null else null
	if point == null:
		return false
	var times := 1
	if _rng.randf() < SkillEffects.chance(GameSession.skills, &"gather_double"):
		times = 2
	var text := tr("UI.HUD.GATHERED").format(
		{"count": point.count * times, "name": Gathering.item_name(point, catalog)}
	)
	gathering.collect(point, _stores, catalog, times)
	Events.margin_note_requested.emit(text)
	return true


## A rest: the kit is restocked and the plants grow back.
func restock() -> void:
	_player.belt.refill()
	if gathering != null:
		gathering.regrow()
	var keys: Array[String] = []
	for node in get_tree().get_nodes_in_group(Machine.GROUP):
		keys.append(String(node.get("key")))
	GameSession.machines.rested(keys)


## Opens the binder's bench over the game.
func open_bench() -> BenchPanel:
	var bench := BenchPanel.new()
	bench.setup(_stores, catalog, _player.belt, _all_tools(), GameSession.skills)
	bench.can_travel = not _player.is_in_combat() and not _destinations().is_empty()
	bench.travel_requested.connect(open_travel)
	bench.can_choose_weapons = not GameSession.arsenal.owned.is_empty()
	bench.weapons_requested.connect(open_rack.bind(bench))
	# The rest saved before the bench opened: keep what was changed here too.
	bench.closed.connect(GameSession.save_game)
	add_child(bench)
	return bench


## The weapon rack over the bench; back returns there.
func open_rack(bench: BenchPanel) -> ArsenalPanel:
	var own: Dictionary = _player.get_meta(ArsenalFit.OWN_META)
	var weapons: Array[Weapon] = []
	weapons.assign(own["melee"])
	weapons.resize(Arsenal.MELEE_SLOTS)
	weapons.append(own["ranged"])
	var panel := ArsenalPanel.new()
	panel.setup(GameSession.arsenal, weapons)
	bench.add_child(panel)
	panel.closed.connect(bench.focus_close)
	panel.closed.connect(GameSession.save_game)
	return panel


## The stall of this land's weapon maker.
func open_stall() -> WeaponShopPanel:
	var panel := WeaponShopPanel.new()
	var goods: Array = weapon_finds.stall.entry["goods"]
	panel.setup(weapon_finds.land, goods, _stores, GameSession.arsenal, GameSession.page_rewards)
	add_child(panel)
	return panel


func _carry_weapons() -> void:
	ArsenalFit.apply(_player, GameSession.arsenal)


func _rest_point_in_reach() -> String:
	for node in get_tree().get_nodes_in_group("rest_point"):
		var area := node as Area3D
		if area != null and area.overlaps_body(_player):
			return String(area.get_meta("poi_id"))
	return ""


## Each land with a list next to its layout gets its collectibles.
func _build_collectibles() -> void:
	var land := _world.layout_path.get_file().trim_suffix("_layout.json")
	if not Collection.LANDS.has(land):
		return
	GameSession.collection.current_land = land
	collectibles = Collectibles.new()
	collectibles.name = "Collectibles"
	_world.add_child(collectibles)
	for row: Dictionary in GameSession.collection.rows(land):
		if not row.has("room"):
			_world.ground.clearings.append(Vector3(float(row["x"]), float(row["z"]), CLEARING))
	var water := _world.layout.water_level() if _world.layout.has_water() else -INF
	collectibles.build(
		land, GameSession.collection, _world.height_at, water, StillmereWorld.LAYER_PLAYER_BODY
	)
	await get_tree().physics_frame
	await get_tree().physics_frame
	collectibles.settle()


## The weapons left in the world, the chests and the stall of this land.
func _build_weapon_finds() -> void:
	var land := WeaponFindsData.land_id(_world.layout_path)
	var with_weapons := not WeaponFindsData.land(land).is_empty()
	if not with_weapons and WeaponFindsData.containers(land).is_empty():
		return
	if with_weapons:
		GameSession.arsenal.enter(land)
	for spot in WeaponFinds.clearings(land):
		_world.ground.clearings.append(spot)
	weapon_finds = WeaponFinds.new()
	weapon_finds.name = "WeaponFinds"
	_world.add_child(weapon_finds)
	var water := _world.layout.water_level() if _world.layout.has_water() else -INF
	weapon_finds.build(
		land, GameSession.arsenal, _world.height_at, water, StillmereWorld.LAYER_PLAYER_BODY
	)
	await get_tree().physics_frame
	await get_tree().physics_frame
	weapon_finds.settle()


## The passive skills act on Wren's own copy of the numbers and on the tools.
func _bind_skills() -> void:
	_base_stats = _player.stats
	_player.stats = _base_stats.duplicate() as PlayerStats
	_player.tools.skills = GameSession.skills
	_apply_skills()
	GameSession.skills.changed.connect(_apply_skills)


func _apply_skills() -> void:
	SkillEffects.apply(_player.stats, _base_stats, GameSession.skills)
	var stamina := _player.stamina
	stamina.max_stamina = _player.stats.max_stamina
	stamina.current = minf(stamina.current, stamina.max_stamina)
	stamina.changed.emit(stamina.current, stamina.max_stamina)


## The guides' page with the other refuges read.
func open_travel() -> TravelScreen:
	var config: TravelConfig = load(RoadWalker.CONFIG_PATH)
	var screen := TravelScreen.new()
	screen.setup(_destinations(), _stores, config.fare)
	add_child(screen)
	var was_paused := get_tree().paused
	get_tree().paused = true
	var back := func() -> void:
		get_tree().paused = was_paused
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	screen.closed.connect(back)
	screen.chosen.connect(
		func(refuge: Dictionary) -> void:
			back.call()
			JourneyPage.travel(get_tree(), refuge)
	)
	return screen


func _destinations() -> Array[Dictionary]:
	return TravelScreen.elsewhere(
		GameSession.travel.refuges(), _world.scene_file_path, _player.global_position
	)


## The belt draws on the Stores, with the slots chosen at the bench.
func _bind_kit() -> void:
	bind_belt(_player, _stores, catalog)


## The same for any scene with a `player`: her belt and pouch take from `stores`.
static func bind_belt(player: Player, stores: Stores, items: ItemCatalog) -> void:
	stores.stock_starter(items)
	player.belt.bind_stores(stores, items)
	player.pouch.bind_stores(stores, items)
	if stores.belt_tools.is_empty():
		return
	var by_id := {}
	for t in _all_tools():
		by_id[t.id] = t
	var chosen: Array[QuickToolData] = []
	for id in stores.belt_tools:
		chosen.append(by_id.get(id))
	player.belt.equip(chosen)


static func _all_tools() -> Array[QuickToolData]:
	var out: Array[QuickToolData] = []
	for res in DataRegistry.load_dir(TOOLS_DIR):
		if res is QuickToolData:
			out.append(res)
	return out
