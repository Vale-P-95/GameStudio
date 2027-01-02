## Lets the lanterns draw their shadows once and keep them, with the plants in them.
##
## The engine keeps the shadow map of a lamp until something in it moves, and a material that reads
## TIME always moves: one fern in the wind within reach of a lantern, and the lantern drew walls,
## roofs and rooms again at every frame, six times over (4.5 million triangles at the quay at dusk).
## It also takes no notice of the visibility ranges: all the levels of a plant were in that shadow
## together, seen or not.
## Here each plant within reach lends the lanterns one still shape, the one of its nearest shadow.
## The sun goes on drawing the plants as they are seen, in the wind.
class_name LanternShade
extends RefCounted

const TWIN := &"LanternTwin"
## Left out by the lanterns, as SUN_ONLY_LAYER is, but not by the open sky: for the high plants.
const SWAYING_LAYER := 1 << 19


## Gives their still shapes to the plants of `land` near its lanterns. To be called once, when
## plants and lanterns are in their places. Returns how many plants it has changed.
static func settle(land: Node) -> int:
	var reaches: Array[AABB] = []
	for light: DirectionalLight3D in land.find_children("*", "DirectionalLight3D", true, false):
		light.shadow_caster_mask &= ~LitRoom.GUEST_LAYER
	for lamp in lanterns_of(land):
		reaches.append(reach_of(lamp))
		lamp.shadow_caster_mask &= ~SWAYING_LAYER
	var changed := 0
	for plants in land.find_children("*", "ShorePlants", true, false):
		var levels: Dictionary[Vector3, Array] = {}
		for drawn in plants.get_children():
			if drawn is MeshInstance3D and _is_reached(drawn, reaches):
				levels.get_or_add(drawn.position, []).append(drawn)
		for at in levels:
			changed += int(_lend(plants, levels[at]))
	return changed


## The lamps that keep a shadow map of the things around them. By day theirs is switched off.
static func lanterns_of(land: Node) -> Array[OmniLight3D]:
	var lamps: Array[OmniLight3D] = []
	for corner: FinishedCorner in land.find_children("*", "FinishedCorner", true, false):
		lamps.append_array(corner.lanterns())
	return lamps


## The engine looks for what throws a shadow in a cube around the lamp, not in a ball.
static func reach_of(lamp: OmniLight3D) -> AABB:
	var corner := Vector3.ONE * lamp.omni_range
	return lamp.global_transform * AABB(-corner, corner * 2.0)


static func _is_reached(drawn: MeshInstance3D, reaches: Array[AABB]) -> bool:
	var box := drawn.global_transform * drawn.get_aabb()
	return reaches.any(func(reach: AABB) -> bool: return reach.intersects(box))


## `levels`: all the versions of one plant, and what throws their shadows.
static func _lend(plants: Node, levels: Array) -> bool:
	var nearest: MeshInstance3D = null
	for drawn: MeshInstance3D in levels:
		if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not drawn.visible:
			continue
		if nearest == null or drawn.visibility_range_begin < nearest.visibility_range_begin:
			nearest = drawn
	if nearest == null:
		return false
	var twin := MeshInstance3D.new()
	twin.name = TWIN
	twin.mesh = nearest.mesh
	twin.transform = nearest.transform
	for i in twin.mesh.get_surface_count():
		twin.set_surface_override_material(
			i, ShorePlants.still_of(twin.mesh.surface_get_material(i))
		)
	twin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	twin.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	twin.layers = LitRoom.GUEST_LAYER
	for drawn: MeshInstance3D in levels:
		var low := drawn.layers == ShorePlants.LOW_LAYER
		drawn.layers = FinishedCorner.SUN_ONLY_LAYER if low else SWAYING_LAYER
	plants.add_child(twin, true)
	return true
