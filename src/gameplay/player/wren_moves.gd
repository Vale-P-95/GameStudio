## Vault, wall climb and pull-up made from real footage for Wren (D-094): the clips and
## the road the body takes in each one.
##
## The clips play on the spot; the roads say, for every frame, how far the body has gone
## ahead and up. Both come from `tools/blender/wren/anima/al_gioco.py`. Gameplay owns the
## time: the animator shows the clip at the second asked for here.
class_name WrenMoves
extends RefCounted

const PACK := preload("res://assets/art/3d/characters/wren/char_wren_moves.glb")
const ROADS := preload("res://assets/art/3d/characters/wren/char_wren_moves.json")
## The roads of the final Wren (RealWren), whose moves keep their full size.
const REAL_ROADS := preload("res://assets/art/3d/characters/wren/definitivo/wren_mosse.json")
const LIBRARY := &"moves"
## Animation state -> clip.
const CLIPS := {
	&"vault_low": &"moves/Vault_Low",
	&"vault_mid": &"moves/Vault_Mid",
	&"vault_high": &"moves/Vault_High",
	&"wall_climb": &"moves/Climb_Up",
	&"ledge_pull": &"moves/Ledge_Pull",
}
const VAULTS: Array[StringName] = [&"vault_low", &"vault_mid", &"vault_high"]
## Seconds to reach the start of a move, plus some for every metre out of place.
const REACH_TIME := 0.12
const REACH_PER_METRE := 0.25
## After standing up, the first step carries her clear of the edge (s).
const STEP_IN := 0.2


## One vault or pull-up under way.
class Move:
	extends RefCounted
	var state: StringName
	## Second of the clip at the start and at the end, and how fast it runs.
	var from_time := 0.0
	var to_time := 0.0
	var rate := 1.0
	## Foot of the wall face, at the height of the feet at the start.
	var face := Vector3.ZERO
	var into := Vector3.FORWARD
	## Height of the edge above [member face].
	var height := 0.0
	## Height of the landing above [member face].
	var rise := 0.0
	## Stretch of the road past the wall, for deeper obstacles.
	var past := 1.0
	var start := Vector3.ZERO

	func seconds() -> float:
		return (to_time - from_time) / rate

	func clip_time(elapsed: float) -> float:
		return minf(from_time + elapsed * rate, to_time)

	## Where the feet are after [param elapsed] seconds.
	func place(elapsed: float) -> Vector3:
		var off := start - _on_road(from_time)
		var reach := REACH_TIME + REACH_PER_METRE * off.length()
		var left := 1.0 - smoothstep(0.0, reach, elapsed)
		return _on_road(clip_time(elapsed)) + off * left

	func end() -> Vector3:
		return _on_road(to_time)

	func _on_road(time: float) -> Vector3:
		if state == &"ledge_pull":
			return _on_pull(time)
		var data := WrenMoves.road(state)
		var ahead := WrenMoves.sample(data["avanti"], time) - float(data["faccia_davanti"])
		var marks: Dictionary = data["fasi"]
		var hand: float = marks["mano"]
		var down: float = marks["arrivo"]
		# Over the top the clip rises by its own wall: the rest of the height is made up here.
		var over := smoothstep(0.0, hand, time) * (1.0 - smoothstep(hand + 0.15, down, time))
		var up := (height - float(data["cima"])) * over + rise * smoothstep(hand, down, time)
		return face + into * (ahead * (past if ahead > 0.0 else 1.0)) + Vector3.UP * up

	func _on_pull(time: float) -> Vector3:
		var data := WrenMoves.road(state)
		var ahead := WrenMoves.sample(data["avanti"], time) - absf(float(data["faccia"]))
		var up := height - float(data["bordo"]) + WrenMoves.sample(data["su"], time)
		up += (rise - height) * smoothstep(to_time - 0.6, to_time, time)
		return face + into * ahead + Vector3.UP * up


static func road(state: StringName) -> Dictionary:
	var roads := REAL_ROADS if RealWren.enabled() else ROADS
	return (roads.data as Dictionary)[String(CLIPS[state]).get_file()]


## Value at [param time] seconds of a road kept frame by frame. Pure.
static func sample(values: Array, time: float) -> float:
	var at := clampf(time * 60.0, 0.0, values.size() - 1.0)
	var low := int(at)
	return lerpf(values[low], values[mini(low + 1, values.size() - 1)], at - low)


## The vault whose wall is nearest to [param height]. Pure.
static func vault_for(height: float) -> StringName:
	var best := VAULTS[0]
	for id in VAULTS:
		if absf(road(id)["cima"] - height) < absf(road(best)["cima"] - height):
			best = id
	return best


## A vault of a wall [param height] tall and [param depth] deep, from [param distance]
## metres before it at [param speed] m/s.
static func vault(height: float, depth: float, distance: float, speed: float) -> Move:
	var move := Move.new()
	move.state = vault_for(height)
	move.height = height
	var data := road(move.state)
	var marks: Dictionary = data["fasi"]
	move.from_time = _when(data["avanti"], float(data["faccia_davanti"]) - distance)
	move.from_time = minf(move.from_time, float(marks["stacco"]))
	move.to_time = marks["libero"]
	var run: float = sample(data["avanti"], 0.1) * 10.0
	move.rate = clampf(speed / run, 0.9, 1.25)
	var landing: float = sample(data["avanti"], marks["arrivo"]) - float(data["faccia_davanti"])
	move.past = maxf(1.0, (depth + 0.35) / landing)
	return move


## A pull-up onto an edge [param height] above the feet. A low edge starts with the arms
## already bent. At [param rate] 1 the move runs as it was made.
static func pull(height: float, rate: float) -> Move:
	var move := Move.new()
	move.state = &"ledge_pull"
	move.height = height
	move.rise = height
	move.rate = rate
	var data := road(move.state)
	move.from_time = _when(data["su"], float(data["bordo"]) - height)
	move.to_time = float((data["fasi"] as Dictionary)["6"]) + STEP_IN
	return move


## Metres climbed in one turn of the climbing clip, and its seconds.
static func climb_stride() -> Vector2:
	var data := road(&"wall_climb")
	return Vector2(data["passo"], data["dura"])


static func add_clips(target: AnimationPlayer) -> void:
	if target.has_animation_library(LIBRARY):
		return
	var pack := PACK.instantiate()
	var source := pack.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	target.add_animation_library(LIBRARY, source.get_animation_library(&""))
	pack.free()


## A clip shown at the second asked for, through its "seek" node.
static func seekable(clip: StringName) -> AnimationNodeBlendTree:
	var anim := AnimationNodeAnimation.new()
	anim.animation = clip
	var blend := AnimationNodeBlendTree.new()
	blend.add_node(&"clip", anim)
	blend.add_node(&"seek", AnimationNodeTimeSeek.new())
	blend.connect_node(&"seek", 0, &"clip")
	blend.connect_node(&"output", 0, &"seek")
	return blend


## Adds a state for each move to [param machine] and returns their names.
static func add_states(machine: AnimationNodeStateMachine) -> Array[StringName]:
	var ids: Array[StringName] = []
	for id: StringName in CLIPS:
		machine.add_node(id, seekable(CLIPS[id]))
		ids.append(id)
	return ids


## Keeps the clip of the move under way at the second the body has reached.
static func follow(tree: AnimationTree, traversal: PlayerTraversal) -> void:
	var state := traversal.clip_state()
	if CLIPS.has(state):
		tree.set("parameters/%s/seek/seek_request" % state, traversal.clip_time())


## First second at which a road that only grows reaches [param value]. Pure.
static func _when(values: Array, value: float) -> float:
	for i in values.size():
		if values[i] >= value:
			return i / 60.0
	return (values.size() - 1) / 60.0
