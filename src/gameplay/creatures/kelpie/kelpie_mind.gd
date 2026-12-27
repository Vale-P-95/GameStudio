## What the kelpie decides to do (design/mechanics/incontro-kelpie.md). Pure logic, without
## nodes: whoever owns the body tells it what it senses each tick and shows the state it is in.
class_name KelpieMind
extends RefCounted

signal state_changed(state: State)

enum State {
	GRAZING,
	LOOKING,
	APPROACHING,
	INVITING,
	RISING,
	REARING,
	CHARGING,
	STUMBLING,
	DRAGGING,
	RETURNING,
	BRIDLED,
	LEAVING,
	GONE,
}

## Outcomes of a drag.
enum Drag { HELD, FREED, DROWNED }

## Wren within this distance is noticed (m).
const NOTICE := 14.0
## It stops this far from them to kneel (m).
const INVITE_REACH := 3.2
## Farther than this the invitation or the hunt is over (m).
const GIVE_UP := 9.0
const LOSE := 24.0
## This close to its side the skin takes hold (m), after this long (s).
const TOUCH := 1.15
const TOUCH_TIME := 0.45
const LOOK_TIME := 2.0
const RISE_TIME := 1.2
const REAR_TIME := 1.8
## It waits this long to be mounted before it loses patience (s).
const PATIENCE := 9.0
## How long its head stays low after a charge: the chance to take the bridle (s).
const STUMBLE_TIME := 2.6
## Longest run of one charge (s), and rest before the next rear (s).
const CHARGE_TIME := 2.4
const RECHARGE := 1.6
## Blows of struggle that break the hold of its skin.
const STRUGGLE_NEEDED := 8
## A struggle fades at this rate (blows per second): it has to be quick.
const STRUGGLE_FADE := 0.8
## The hold lasts at most this long before the pool closes over them (s).
const DRAG_TIME := 6.0
## After the bridle it waits this long, then goes back to the deep (s).
const BRIDLED_TIME := 45.0

var state := State.GRAZING
## Seconds in the present state.
var time := 0.0
var struggle := 0.0
var refused := 0
var _touching := 0.0
var _rest := 0.0


func go(next: State) -> void:
	state = next
	time = 0.0
	_touching = 0.0
	state_changed.emit(next)


## Advances the mind. `apart` is the distance of Wren from its middle (m), `at_home` whether it
## stands on its grazing spot.
func think(delta: float, apart: float, at_home := true) -> void:
	time += delta
	_rest = maxf(_rest - delta, 0.0)
	match state:
		State.GRAZING:
			if apart < NOTICE:
				go(State.LOOKING)
		State.LOOKING:
			if time >= LOOK_TIME:
				if apart > NOTICE + 2.0:
					go(State.GRAZING)
				elif refused > 0 and apart < GIVE_UP:
					go(State.REARING)
				else:
					go(State.APPROACHING)
		State.APPROACHING:
			if apart <= INVITE_REACH:
				go(State.INVITING)
			elif apart > NOTICE + 4.0:
				go(State.RETURNING)
		State.INVITING:
			if _takes_hold(delta, apart):
				mount()
			elif apart > GIVE_UP:
				refused += 1
				go(State.RISING)
			elif time >= PATIENCE:
				provoke()
		State.RISING:
			if time >= RISE_TIME:
				go(State.REARING if apart <= GIVE_UP and refused > 0 else State.RETURNING)
		State.REARING:
			if time >= REAR_TIME:
				go(State.CHARGING)
		State.CHARGING:
			if time >= CHARGE_TIME:
				stumble()
		State.STUMBLING:
			if time >= STUMBLE_TIME:
				_rest = RECHARGE
				go(State.RETURNING)
		State.RETURNING:
			if apart < GIVE_UP and refused > 0 and _rest <= 0.0:
				go(State.REARING)
			elif at_home:
				refused = 0 if apart > LOSE else refused
				go(State.GRAZING)
		State.BRIDLED:
			if time >= BRIDLED_TIME:
				leave()


## Wren struck at it, or stayed too long without climbing on.
func provoke() -> void:
	match state:
		State.GRAZING, State.LOOKING, State.APPROACHING, State.RETURNING:
			refused += 1
			go(State.REARING)
		State.INVITING:
			refused += 1
			go(State.RISING)
		State.STUMBLING:
			# A blow while it is down keeps it down a little longer.
			time = maxf(time - 0.6, 0.0)


## Wren climbed on, or touched its hide.
func mount() -> void:
	if state in [State.BRIDLED, State.LEAVING, State.GONE, State.DRAGGING, State.STUMBLING]:
		return
	struggle = 0.0
	go(State.DRAGGING)


## One tick of the drag; `blows` new blows of struggle, `drowned` when the water closes over.
func drag(delta: float, blows: int, drowned: bool) -> Drag:
	if state != State.DRAGGING:
		return Drag.HELD
	struggle = maxf(struggle - STRUGGLE_FADE * delta, 0.0) + blows
	time += delta
	if struggle >= STRUGGLE_NEEDED:
		refused += 1
		_rest = RECHARGE
		go(State.RETURNING)
		return Drag.FREED
	if drowned or time >= DRAG_TIME:
		refused = 0
		go(State.RETURNING)
		return Drag.DROWNED
	return Drag.HELD


## The end of a charge.
func stumble() -> void:
	if state == State.CHARGING:
		go(State.STUMBLING)


func can_take_bridle() -> bool:
	return state == State.STUMBLING


## Wren's hand closed on the bridle: it must obey.
func take_bridle() -> bool:
	if not can_take_bridle():
		return false
	refused = 0
	go(State.BRIDLED)
	return true


func leave() -> void:
	if state != State.GONE and state != State.LEAVING:
		go(State.LEAVING)


func _takes_hold(delta: float, apart: float) -> bool:
	_touching = _touching + delta if apart < TOUCH else 0.0
	return _touching >= TOUCH_TIME
