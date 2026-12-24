## Hands and feet of the dungeon survey: opens La Sentina, moves the real Wren with the stick, the
## jump and the interact key, and notices when she leaves the plan. HeroDriver does the same on the
## lands, but it needs their terrain.
extends RefCounted

enum Walk { PLAIN, HELPED, STUCK }

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")

const SCENE := "res://src/levels/sentina/sentina_graybox.tscn"
## Standing places: [x, height of the floor, z]. Together with LEGS they are the plan as it is
## walked; the layout says only which rooms touch.
const PLACES := {
	"approdo": [-42.0, 6.0, 11.5],
	"scala": [-32.0, 4.2, 11.5],
	"dormitorio": [-17.0, 2.4, 11.5],
	"rampa_ruota": [-4.0, 1.2, 11.5],
	"ruota": [5.0, 0.0, 5.0],
	"passo_chiuse": [25.0, 0.0, 12.0],
	"chiuse": [27.2, 0.0, 12.0],
	"ballatoio": [40.5, 3.2, 12.0],
	"passo_kappa": [43.0, 3.2, 12.0],
	"cengia": [45.2, 3.2, 12.0],
	"pozzo": [54.5, 0.0, 13.0],
	"porta_bassa_ovest": [5.0, -1.4, 27.0],
	"sala_di_sotto": [5.0, -2.4, 33.0],
	"porta_bassa_est": [19.0, -1.4, 27.0],
	"volte": [19.0, -2.4, 33.0],
	"passo_gola": [42.6, -2.4, 33.0],
	"gola": [45.5, -2.4, 33.0],
	"molo": [50.0, 0.0, 28.0],
	"salita_camino": [-17.0, 5.2, 2.0],
	"sala_grande": [-17.0, 8.0, -6.5],
}
## Ways between two places: [from, to, corners on the way, heights it is open at by design, gate].
## An empty list of heights means all of them.
const LEGS := [
	["approdo", "scala", [], [], ""],
	["scala", "dormitorio", [], [], ""],
	["dormitorio", "rampa_ruota", [], [], ""],
	["rampa_ruota", "ruota", [[2.0, 11.5]], [], ""],
	["ruota", "passo_chiuse", [[19.0, 5.0], [20.0, 12.0]], [], ""],
	["passo_chiuse", "chiuse", [], [], ""],
	["ballatoio", "passo_kappa", [], [], ""],
	["passo_kappa", "cengia", [], [], ""],
	["cengia", "pozzo", [[45.2, 17.5], [46.5, 17.5], [54.8, 17.5]], [], ""],
	["ruota", "porta_bassa_ovest", [[4.0, 19.0], [4.0, 22.0]], [], ""],
	["porta_bassa_ovest", "sala_di_sotto", [], ["low"], ""],
	["ruota", "porta_bassa_est", [[19.0, 5.0], [20.0, 12.0], [19.0, 22.0]], [], ""],
	["porta_bassa_est", "volte", [], ["low"], "kappa_libero"],
	["volte", "passo_gola", [[38.5, 33.0]], ["low"], "ruota_ferma"],
	["passo_gola", "gola", [], ["low"], ""],
	["gola", "molo", [[45.5, 45.5], [50.0, 45.5], [50.0, 39.0]], ["low"], ""],
	["dormitorio", "salita_camino", [], [], "gola_vista"],
	["salita_camino", "sala_grande", [], [], ""],
]

## Ticks of the physics in a second.
const TICKS := 60
## This close to a spot she has arrived (m).
const NEAR := 0.5
## No advance of STEP metres in PATIENCE ticks: she is stuck. A climb gets more time.
const STEP := 0.4
const PATIENCE := 75
const PATIENCE_MOVING := 300
const LEG_SECONDS := 45.0
## Tried when she does not advance: [side of the push, ticks, jump].
const TRICKS := [
	[0.0, 30, true], [1.0, 30, false], [-1.0, 30, false], [1.0, 60, true], [-1.0, 60, true]
]
## A place is reached only at its own height: a balcony is not the floor below it (m).
const SAME_FLOOR := 1.3
## This far past the edge of a room she is on the other side of its wall (m).
const OUTSIDE := 0.05
## Standing this close to the height of the ceiling she is on top of the walls (m).
const ON_WALL := 0.05
## This far under the lowest floor she is lost (m).
const VOID := 4.0
const JUMP_EVERY := 24

## Called with every new copy of the dungeon: a self check plants its defects here.
var plant := Callable()
## Every walk as it went, for who wants to check the survey by hand.
var log_lines: PackedStringArray = []
var ticks := 0
var walked := 0.0

var _tree: SceneTree
var _book: FindingBook
var _world: SentinaGraybox
var _wren: Player
var _label := ""
var _out := false
var _last := Vector3.ZERO


func _init(tree: SceneTree, book: FindingBook) -> void:
	_tree = tree
	_book = book


func _open_world() -> void:
	_close_world()
	_world = (load(SCENE) as PackedScene).instantiate()
	_tree.root.add_child(_world)
	_wren = _world.player
	_wren.read_device_input = false
	_out = false
	if plant.is_valid():
		plant.call(_world)
	_last = _wren.global_position
	await _wait(10)


func _close_world() -> void:
	if _world != null:
		_world.free()
		_world = null
		_wren = null


func _set_lake(level: String) -> void:
	_world.set_water(level)
	await _settle()


func _settle() -> void:
	while _world.is_water_moving():
		await _tick()
	await _wait(6)


func _wait(count: int) -> void:
	for i in count:
		await _tick()


func _stand(place: String) -> void:
	await _put(_spot(PLACES[place]) + Vector3.UP * 0.1)


## Stands her somewhere, floating if the lake is over it, with full strength.
func _put(at: Vector3) -> void:
	_stop()
	_out = false
	at.y = maxf(at.y, _world.water_level - StillmereWater.DEEP_MIN + 0.05)
	_wren.velocity = Vector3.ZERO
	_wren.global_position = at
	_wren._set_state(Player.State.MOVE)
	_wren.traversal.forget_fall()
	_wren.health.reset()
	_wren.stamina.configure(_wren.stats)
	_wren.reset_physics_interpolation()
	_last = at
	await _wait(10)


## Presses the real "interact" key for a moment.
func _press() -> void:
	for pressed: bool in [true, false]:
		var event := InputEventAction.new()
		event.action = &"interact"
		event.pressed = pressed
		Input.parse_input_event(event)
		Input.flush_buffered_events()
		await _wait(2)


func _walk_line(line: Array, hop := false) -> Walk:
	var worst := Walk.PLAIN
	for spot: Vector2 in line:
		worst = maxi(worst, await _walk(spot, LEG_SECONDS, NEAR, hop)) as Walk
		if worst == Walk.STUCK:
			break
	return worst


## Walks straight to a spot as a player does: when she does not advance she jumps and steps aside.
func _walk(goal: Vector2, seconds := LEG_SECONDS, near := NEAR, keen := false) -> Walk:
	var best := _flat().distance_to(goal)
	var still := 0
	var tricks := 0
	var until := ticks + int(seconds * TICKS)
	while _flat().distance_to(goal) > near:
		if _out or ticks > until:
			_stop()
			return Walk.STUCK
		_steer(_flat().direction_to(goal))
		_wren.input.sprint = keen
		await _tick()
		var now := _flat().distance_to(goal)
		if now < best - STEP:
			best = now
			still = 0
			continue
		still += 1
		if still <= (PATIENCE if _wren.state == Player.State.MOVE else PATIENCE_MOVING):
			continue
		if tricks == TRICKS.size():
			_stop()
			return Walk.STUCK
		var trick: Array = TRICKS[tricks]
		var way := _flat().direction_to(goal)
		var side := way.orthogonal() * float(trick[0])
		await _push((way * 0.4 + side).normalized(), trick[1] / float(TICKS), trick[2])
		tricks += 1
		still = 0
		best = minf(best, _flat().distance_to(goal))
	_stop()
	await _wait(6)
	return Walk.PLAIN if tricks == 0 else Walk.HELPED


## Runs in one direction for some seconds, jumping if asked, until she is out of the plan.
func _push(way: Vector2, seconds: float, jump: bool, roll := false) -> void:
	var was_out := _out
	for i in int(seconds * TICKS):
		_steer(way)
		_wren.input.sprint = true
		_wren.input.jump_pressed = jump and i % JUMP_EVERY == 0
		_wren.input.dodge_pressed = roll and i % (JUMP_EVERY * 3) == JUMP_EVERY
		await _tick()
		if _out and not was_out:
			break
	_stop()


func _steer(way: Vector2) -> void:
	var stick := Vector3(way.x, 0.0, way.y).rotated(Vector3.UP, -_wren.camera_yaw)
	_wren.input.move = Vector2(stick.x, stick.z)


func _stop() -> void:
	_wren.input.move = Vector2.ZERO
	_wren.input.sprint = false


## One tick of the game; notices when she is no longer inside the plan.
func _tick() -> void:
	await _tree.physics_frame
	ticks += 1
	var at := _wren.global_position
	if at.distance_to(_last) < 1.0:
		walked += at.distance_to(_last)
	_last = at
	if _out:
		return
	if _is_outside(at):
		_out = true
		log_lines.append("OUT %s: %s" % [_label, at])


## Out of every room, on top of the walls, or under the floor. The ceilings are only drawn: a jump
## may take her head through one, so over a room she counts as out only when she stands there.
func _is_outside(at: Vector3) -> bool:
	if at.y < _lowest() - 1.0:
		return true
	var ceiling := -INF
	for space: Dictionary in _world.layout.data["spaces"]:
		if SentinaLayout.rect_of(space).grow(OUTSIDE).has_point(Vector2(at.x, at.z)):
			ceiling = maxf(ceiling, float(space["ceiling"]))
	return at.y > ceiling + 1.0 or (_wren.is_on_floor() and at.y > ceiling - ON_WALL)


func _add(
	kind: String,
	severity: FindingBook.Severity,
	at: Vector3,
	subject: String,
	text: String,
	anywhere := false
) -> void:
	var space := _space_at(Vector2(at.x, at.z))
	var details := {"place": _label}
	if not space.is_empty():
		var eye := _center(space)
		eye.y = float(space["floor"]) + 2.2
		details["photo_from"] = [eye.x, eye.y, eye.z]
		details["photo_at"] = [at.x, at.y + 1.0, at.z]
	_book.add(kind, severity, at, subject, "La Sentina: " + text, details, anywhere)


func _line(leg: Array) -> PackedVector2Array:
	var line := PackedVector2Array([_place_flat(leg[0])])
	for corner: Array in leg[2]:
		line.append(Vector2(corner[0], corner[1]))
	line.append(_place_flat(leg[1]))
	return line


func _place_flat(place: String) -> Vector2:
	return Vector2(PLACES[place][0], PLACES[place][2])


## True when she stands at the height of a place, or floats over it.
func _is_at(place: String) -> bool:
	var floats := _world.water_level - StillmereWater.DEEP_MIN
	var height := maxf(PLACES[place][1], floats)
	return absf(_wren.global_position.y - height) < SAME_FLOOR


func _point(id: String) -> Dictionary:
	for point: Dictionary in _world.layout.data["points"]:
		if point["id"] == id:
			return point
	return {}


func _space_at(at: Vector2) -> Dictionary:
	for space: Dictionary in _world.layout.data["spaces"]:
		if SentinaLayout.rect_of(space).has_point(at):
			return space
	return {}


## Name of a room as the plan gives it, for the text of a finding.
func _name_of(place: String) -> String:
	var space := _world.layout.space(place)
	var known: String = space.get("name", "")
	return "«%s»" % (known if known != "" else place.replace("_", " "))


func _center(space: Dictionary) -> Vector3:
	var middle := SentinaLayout.rect_of(space).get_center()
	return Vector3(middle.x, float(space["floor"]), middle.y)


func _center_flat(place: String) -> Vector2:
	var space := _world.layout.space(place)
	if space.is_empty():
		return _place_flat(place)
	return SentinaLayout.rect_of(space).get_center()


func _lowest() -> float:
	var low := INF
	for space: Dictionary in _world.layout.data["spaces"]:
		low = minf(low, float(space["floor"]))
	return low


func _flat() -> Vector2:
	return Vector2(_wren.global_position.x, _wren.global_position.z)


static func _spot(value: Array) -> Vector3:
	return Vector3(value[0], value[1], value[2])
