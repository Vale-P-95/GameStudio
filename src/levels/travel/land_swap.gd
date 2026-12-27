## Takes Wren from one land to another: the old one is gone, memory included, before the next is
## built, and the light she left behind comes along. The caller covers the screen.
class_name LandSwap
extends RefCounted

## Frames for the land taken away to be freed for good.
const FREE_FRAMES := 2
## Hour from which each light of the castle holds; before the first one it is still night.
const CASTLE_LIGHTS: Array[Array] = [[5.5, "dawn"], [9.0, "golden"], [19.5, "night"]]
const CASTLE_NIGHT := "night"
## Light of the castle under a story or weather light of the marsh, which has no hour.
const CASTLE_GREY := "day"

## Land scene path -> light it had when Wren left it, for the way back.
static var _left: Dictionary[String, String] = {}


## Replaces the current scene of `tree` with the land at `land`, Wren at `spot` (null: where the
## land puts her) looking `view` degrees (NAN: as the land has it). Returns the new land.
static func go(tree: SceneTree, land: String, spot: Variant = null, view := NAN) -> Node:
	var here := tree.current_scene
	var light := ""
	if here != null:
		light = _light_for(here, land)
		# Out of the tree at once, so two lands are never alive together.
		tree.root.remove_child(here)
		here.queue_free()
		for i in FREE_FRAMES:
			await tree.process_frame
	LandMemory.release()
	return PlayKit.open_land(tree, land, spot, view, light)


## The same behind the dark of a closed book, for a door: no journey to draw.
static func through_a_door(tree: SceneTree, land: String, spot: Vector3, view: float) -> void:
	var fade := ScreenFade.cover(tree, "UI.MENU.LOADING")
	# Two frames, so the dark is on screen before the land is built.
	await tree.process_frame
	await tree.process_frame
	fade.lift_over(await go(tree, land, spot, view))


## Opens `land` anew behind the dark, as it was last saved.
static func reload(tree: SceneTree, land: String, spot: Variant) -> void:
	var fade := ScreenFade.cover(tree)
	fade.lift_over(await go(tree, land, spot))


## The light of the castle at `hour`.
static func castle_light(hour: float) -> String:
	var light := CASTLE_NIGHT
	for step in CASTLE_LIGHTS:
		if hour >= float(step[0]):
			light = step[1]
	return light


## The light the land at `next` opens with, "" for its own; notes the one `here` is left with.
static func _light_for(here: Node, next: String) -> String:
	var clock: DayNightCycle = null
	for child in here.get_children():
		if child is DayNightCycle:
			clock = child
	if clock == null:
		if here is SentinaExterior:
			_left[here.scene_file_path] = (here as SentinaExterior).preset
		return _left.get(next, "")
	_left.clear()
	_left[here.scene_file_path] = clock.nearest_preset()
	if next != LandPassages.CASTLE:
		return ""
	return CASTLE_GREY if clock.holding else castle_light(clock.time_of_day)
