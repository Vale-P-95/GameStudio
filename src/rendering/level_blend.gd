## Changes the levels of detail of houses, fences, rocks, props and people without a jump.
##
## The engine swaps one model for the next in a single frame. Here, for a moment, both are drawn
## and each pixel of the screen passes from the old one to the new one at its own time. The
## change takes the same time whether one walks or runs, and longer for what is large. One who
## stands on the border never sees it go back and forth: the finer model leaves a little farther
## than where it comes.
##
## It costs nothing while nothing changes: the paints that leave out pixels (twins of the real
## ones) are worn only for the moment of the change, because a paint with `discard` is slower
## in the depth pass. A switch is looked at again only after the camera has moved enough to
## reach it.
##
## Works on whatever has `visibility_range_end` of a level equal to `visibility_range_begin` of
## the next (or a hand more, OVERLAP), measured from the same point (LodBounds), and on whatever
## ends with no next level and no fade of its own: small things and shadows. Far things draw back
## with DrawDistance.
class_name LevelBlend
extends Node

## Length of the change of a small thing, and of one that fills the picture (s): what is large
## on the screen passes so slowly that the eye does not catch it.
const SECONDS := 0.45
const LARGE_SECONDS := 1.2
## The finer level comes at its distance, and leaves this much farther: a share of it, up to so
## many metres.
const STAYS := 0.05
const STAYS_AT_MOST := 3.0
## How far past its border a level still waits for its change (m): the engine never swaps first.
const SLACK := 4.0
## How finely the walk of the camera is told (m).
const STRETCH := 0.1
## A step of the camera longer than this is a cut (m): nobody saw the picture before.
const CUT := 6.0
## Meta of a twin: the shader its paint wore when it was made.
const CODE_OF := &"code_of"
## People and creatures move by themselves: they are looked at this often (s).
const MOVER_WAIT := 0.1
## Two levels whose centres are this close belong to the same thing (m).
const SAME_PLACE := 0.05
## A level may begin up to this much before the nearer one ends (m): without this node they overlap
## for a moment, and there is never none.
const OVERLAP := 0.35

## Frames in which every new twin is drawn with none of its pixels left: its pipeline is ready
## before the first change needs it. A land takes some of them to put on its light and its effects,
## and each of those asks for other pipelines.
const WARM_FRAMES := 30
const WARM_AHEAD := 2.0
const WARM_SIZE := 0.02

## On a thing that DrawDistance knows but whose paint cannot draw back by itself: it goes here.
const ENDS_HERE := &"level_blend_end"


## One border between two levels of one thing.
class Switch:
	var near: Array[GeometryInstance3D] = []
	var far: Array[GeometryInstance3D] = []
	var at: Vector3
	## Radius of the thing (m), to know whether it is in view.
	var radius: float
	var distance: float
	## Length of its change (s).
	var seconds := SECONDS
	var is_far := false
	## Share of the change already done; below 0 when nothing is changing.
	var done := -1.0
	## The far levels whose shadow is already thrown by a near one, with the same shape.
	var shaded: Array[GeometryInstance3D] = []


## Off where the paints are compiled by the processor: hundreds of them fill the memory.
var warms := true
## Off: the engine swaps the levels by itself, as if this node were not there.
var enabled := true:
	set(value):
		if enabled != value:
			enabled = value
			_settle_all()
## Changes begun since the start, for the checks.
var changes := 0

## Still switches by the stretch of the walk at which they must be looked at again: a harbour full
## of tufts has hundreds of them in every metre, and a frame must not take them all.
var _due: Dictionary[int, Array] = {}
var _movers: Array[Switch] = []
var _changing: Array[Switch] = []
## Stretches (STRETCH) walked by the camera, and the one up to which `_due` is done.
var _walked := 0.0
var _seen_to := 0
var _eye := Vector3.INF
## Index of the last mover looked at.
var _mover := 0
var _waiting: Array[Node] = []
## Paints that leave out pixels, by the paint they stand for, and their shaders by code.
var _twins: Dictionary[Material, ShaderMaterial] = {}
var _shaders: Dictionary[String, Shader] = {}
## Pairs of twin and kind of mesh already drawn once, in each way of making the picture.
var _warmed: Dictionary[String, bool] = {}
## The way the picture was made when the twins were last drawn (picture_of).
var _picture := Vector2i(-1, -1)
## How many changes wear the twins of a shared mesh right now.
var _dressed: Dictionary[Mesh, int] = {}


func _ready() -> void:
	# After those who change a paint in this same frame, as ShorePlants does with the needles.
	process_priority = 1
	_waiting = get_parent().find_children("*", "GeometryInstance3D", true, false)
	get_tree().node_added.connect(_on_node_added)


## The shared meshes outlive the land: they must not keep its twins.
func _exit_tree() -> void:
	while not _changing.is_empty():
		_end(_changing[-1])


## Makes a level vanish softly at `end` metres, whatever its paint is.
static func end_at(level: GeometryInstance3D, end: float) -> void:
	level.visibility_range_end = end
	level.set_meta(DrawDistance.DONE, true)
	level.set_meta(ENDS_HERE, true)


func _on_node_added(node: Node) -> void:
	# Kept for the next frame: whoever adds a node may still set its ranges.
	if node is GeometryInstance3D and get_parent().is_ancestor_of(node):
		_waiting.append(node)


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or not enabled:
		return
	# Where the picture is taken from: with physics interpolation it is not where the node is.
	var eye := camera.get_camera_transform().origin
	var step := eye.distance_to(_eye) if _eye.is_finite() else INF
	_eye = eye
	if not _waiting.is_empty():
		_take_in(_waiting)
		_waiting = []
	elif picture_of(get_viewport()) != _picture:
		_warm_up(_all_switches())
	_go_on(delta)
	var view := camera.get_frustum()
	if step > CUT:
		_look_at_all()
		return
	_walked += step / STRETCH
	for stretch in range(_seen_to, int(_walked) + 1):
		if step > 0.0 or stretch > _seen_to:
			for switch: Switch in _taken(stretch):
				if _has_moved(switch):
					_movers.append(switch)
					continue
				_look(switch, view)
				_put_off(switch)
	_seen_to = int(_walked)
	_look_at_movers(view, ceili(_movers.size() * delta / MOVER_WAIT))


## The switches of a land, one for each border between two levels of a thing, or between a thing
## and nothing. `nodes` may hold anything: what has no border is left alone.
static func switches_of(nodes: Array[Node]) -> Array[Switch]:
	var starting: Dictionary[Vector3i, Array] = {}
	for node in nodes:
		var level := node as GeometryInstance3D
		if _is_level(level) and level.visibility_range_begin > 0.0:
			var cell := Vector3i(_centre(level).floor())
			if not starting.has(cell):
				starting[cell] = []
			starting[cell].append(level)
	var found: Array[Switch] = []
	var by_far: Dictionary[GeometryInstance3D, Switch] = {}
	for node in nodes:
		var near := node as GeometryInstance3D
		if not _is_level(near) or near.visibility_range_end <= 0.0:
			continue
		var switch: Switch = null
		var at := _centre(near)
		for far in _next_levels(starting, near, at):
			if switch == null:
				switch = by_far.get(far)
			if switch == null:
				switch = _new_switch(near, at)
				found.append(switch)
			if not by_far.has(far):
				by_far[far] = switch
				switch.far.append(far)
		if switch == null and _vanishes_at_once(near):
			switch = _new_switch(near, at)
			found.append(switch)
		if switch != null:
			switch.near.append(near)
	return found


static func _new_switch(near: GeometryInstance3D, at: Vector3) -> Switch:
	var switch := Switch.new()
	switch.at = at
	switch.distance = near.visibility_range_end
	switch.radius = (near.global_transform * _box(near)).size.length() * 0.5
	if near is MeshInstance3D:
		var share := clampf(switch.radius / maxf(switch.distance, 0.1), 0.0, 0.5) * 2.0
		switch.seconds = lerpf(SECONDS, LARGE_SECONDS, share)
	return switch


## True for a thing that nothing else takes away softly.
static func _vanishes_at_once(node: GeometryInstance3D) -> bool:
	return not node.has_meta(DrawDistance.DONE) or node.has_meta(ENDS_HERE)


## Plants change stem by stem and overlap; joined cells of trees hide one another.
static func _is_level(node: GeometryInstance3D) -> bool:
	return (
		node != null
		and is_instance_valid(node)
		and node.is_inside_tree()
		and node.visibility_parent.is_empty()
		and node.visibility_range_fade_mode == GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	)


static func _next_levels(
	starting: Dictionary[Vector3i, Array], near: GeometryInstance3D, at: Vector3
) -> Array[GeometryInstance3D]:
	var cells: Dictionary[Vector3i, bool] = {}
	for corner in 8:
		var aside := Vector3(corner & 1, corner >> 1 & 1, corner >> 2 & 1) * 2.0 - Vector3.ONE
		cells[Vector3i((at + aside * SAME_PLACE).floor())] = true
	var found: Array[GeometryInstance3D] = []
	for cell in cells:
		for far: GeometryInstance3D in starting.get(cell, []):
			var early := near.visibility_range_end - far.visibility_range_begin
			if early > -0.01 and early < OVERLAP and _centre(far).distance_to(at) < SAME_PLACE:
				found.append(far)
	return found


static func _box(node: GeometryInstance3D) -> AABB:
	return node.custom_aabb if node.custom_aabb.has_volume() else node.get_aabb()


static func _centre(node: GeometryInstance3D) -> Vector3:
	return node.global_transform * _box(node).get_center()


static func _is_mover(node: GeometryInstance3D) -> bool:
	return node is MeshInstance3D and (node as MeshInstance3D).skin != null


func _take_in(nodes: Array[Node]) -> void:
	nodes = nodes.filter(func(node: Variant) -> bool: return is_instance_valid(node))
	var found := switches_of(nodes)
	_warm_up(found)
	for switch in found:
		switch.is_far = switch.at.distance_to(_eye) >= switch.distance
		_settle(switch)
		if _is_mover(switch.near[0]):
			_movers.append(switch)
		else:
			_put_off(switch)


## What of the picture asks for other programs of the same paint: the samples of its edges, and
## whether it is rebuilt from the frames before. The engine makes them again by itself only for what
## stands in the land, and the twins are worn by nothing while nothing changes.
static func picture_of(view: Viewport) -> Vector2i:
	var rebuilt := view.use_taa or view.scaling_3d_mode == Viewport.SCALING_3D_MODE_FSR2
	return Vector2i(view.msaa_3d, int(rebuilt))


func _all_switches() -> Array[Switch]:
	var all: Array[Switch] = []
	for stretch in _due:
		all.append_array(_due[stretch])
	all.append_array(_movers)
	all.append_array(_changing)
	return all.filter(_is_alive)


## Draws once each new pair of twin and kind of mesh. Compiled at the first change, they would
## make the game stop for a moment while one walks. Done again when the picture is made another way.
func _warm_up(switches: Array[Switch]) -> void:
	_picture = picture_of(get_viewport())
	var camera := get_viewport().get_camera_3d()
	if camera == null or not warms or DisplayServer.get_name() == "headless":
		return
	var holder := _samples_of(switches)
	if holder.get_child_count() == 0:
		holder.free()
		return
	camera.add_child(holder)
	holder.position = Vector3.FORWARD * WARM_AHEAD
	for i in WARM_FRAMES:
		await get_tree().process_frame
	if is_instance_valid(holder):
		holder.queue_free()


## One speck for each pair of `switches` not yet drawn in the picture as it is made now.
func _samples_of(switches: Array[Switch]) -> Node3D:
	var holder := Node3D.new()
	for switch in switches:
		for node in switch.near + switch.far:
			if _is_bare_shadow(node):
				_warm(holder, node, TwinCode.shade())
				continue
			for material in paints_of(node):
				var twin := twin_of(material)
				if twin != material:
					_warm(holder, node, twin as ShaderMaterial)
	return holder


func _warm(holder: Node3D, node: GeometryInstance3D, twin: ShaderMaterial) -> void:
	var mesh := mesh_of(node)
	if mesh == null:
		return
	var key := (
		"%s %d %s %d %s"
		% [
			picture_of(get_viewport()),
			twin.shader.get_instance_id(),
			node.get_class(),
			node.cast_shadow,
			vertex_kind(mesh),
		]
	)
	if _warmed.has(key):
		return
	_warmed[key] = true
	var sample: GeometryInstance3D
	if node is MultiMeshInstance3D:
		var many := (node as MultiMeshInstance3D).multimesh
		var one := MultiMesh.new()
		one.transform_format = many.transform_format
		one.use_colors = many.use_colors
		one.use_custom_data = many.use_custom_data
		one.mesh = mesh
		one.instance_count = 1
		# A new one has no size at all, and would not be drawn.
		one.set_instance_transform(0, Transform3D.IDENTITY)
		sample = MultiMeshInstance3D.new()
		(sample as MultiMeshInstance3D).multimesh = one
	else:
		sample = MeshInstance3D.new()
		(sample as MeshInstance3D).mesh = mesh
	sample.set_meta(DrawDistance.DONE, true)
	sample.material_override = twin
	sample.cast_shadow = node.cast_shadow
	# The ground or a wall before the camera must not keep it out of the picture.
	sample.ignore_occlusion_culling = true
	holder.add_child(sample)
	sample.transform = before_the_eye(mesh.get_aabb(), WARM_SIZE)
	_set_phase(sample, -1.0)


## Brings a box, wherever it is and however large, to a speck around the origin. A cliff modelled
## far from its own origin stayed out of the picture, and was not drawn.
static func before_the_eye(box: AABB, size: float) -> Transform3D:
	var share := size / maxf(box.get_longest_axis_size(), 0.001)
	return Transform3D(Basis().scaled(Vector3.ONE * share), -box.get_center() * share)


## The kinds of vertices of a mesh: each needs its own pipeline. Shapes made by the engine, such as
## a QuadMesh, do not tell theirs and go by their class.
static func vertex_kind(mesh: Mesh) -> String:
	if not mesh is ArrayMesh:
		return mesh.get_class()
	var kind := ""
	for i in mesh.get_surface_count():
		kind += " %d" % (mesh as ArrayMesh).surface_get_format(i)
	return kind


## The different paints a node shows.
static func paints_of(node: GeometryInstance3D) -> Array[Material]:
	if node.material_override != null:
		return [node.material_override]
	var found: Array[Material] = []
	var mesh := mesh_of(node)
	for i in mesh.get_surface_count() if mesh != null else 0:
		var paint := mesh.surface_get_material(i)
		if node is MeshInstance3D:
			paint = (node as MeshInstance3D).get_active_material(i)
		if paint != null and not found.has(paint):
			found.append(paint)
	return found


static func mesh_of(node: GeometryInstance3D) -> Mesh:
	if node is MeshInstance3D:
		return (node as MeshInstance3D).mesh
	if node is MultiMeshInstance3D and (node as MultiMeshInstance3D).multimesh != null:
		return (node as MultiMeshInstance3D).multimesh.mesh
	return null


## Where the finer level leaves (m).
static func _leaves_at(switch: Switch) -> float:
	return switch.distance + minf(switch.distance * STAYS, STAYS_AT_MOST)


func _taken(stretch: int) -> Array:
	var switches: Array = _due.get(stretch, [])
	_due.erase(stretch)
	return switches


## Puts a still switch where the walk will find it before the camera can reach its border.
func _put_off(switch: Switch) -> void:
	if not _is_alive(switch):
		return
	var gap := switch.at.distance_to(_eye)
	var left := gap - switch.distance if switch.is_far else _leaves_at(switch) - gap
	var stretch := int(_walked + maxf(left, 0.0) / STRETCH)
	if not _due.has(stretch):
		_due[stretch] = []
	_due[stretch].append(switch)


## True for a still thing that is not where it was: a raft, the sling of a hoist. From then on it is
## looked at like people and creatures.
func _has_moved(switch: Switch) -> bool:
	return _is_alive(switch) and _centre(switch.near[0]).distance_to(switch.at) > SAME_PLACE


func _is_alive(switch: Switch) -> bool:
	for node: Variant in switch.near + switch.far:
		if not is_instance_valid(node):
			return false
	return true


## Looks at the next `count` movers: a few at every frame, so the work never piles up.
func _look_at_movers(view: Array[Plane], count: int) -> void:
	var gone := false
	for i in mini(count, _movers.size()):
		_mover = (_mover + 1) % _movers.size()
		var switch := _movers[_mover]
		if not _is_alive(switch):
			gone = true
			continue
		if switch.near[0].is_visible_in_tree():
			switch.at = _centre(switch.near[0])
			_look(switch, view)
	if gone:
		_movers = _movers.filter(_is_alive)


## Starts a change when the camera has crossed the border of a switch.
func _look(switch: Switch, view: Array[Plane]) -> void:
	if switch.done >= 0.0 or not _is_alive(switch):
		return
	var gap := switch.at.distance_to(_eye)
	var beyond := gap >= (switch.distance if switch.is_far else _leaves_at(switch))
	if beyond == switch.is_far:
		return
	switch.is_far = beyond
	if _is_in_view(switch, view):
		_begin(switch)
	else:
		_settle(switch)


func _is_in_view(switch: Switch, view: Array[Plane]) -> bool:
	if not switch.near[0].is_visible_in_tree():
		return false
	for plane in view:
		if plane.distance_to(switch.at) > switch.radius:
			return false
	return true


## After a cut of the camera every thing takes its level at once.
func _look_at_all() -> void:
	while not _changing.is_empty():
		_end(_changing[-1])
	var all: Array[Switch] = []
	for stretch in _due:
		all.append_array(_due[stretch])
	_due.clear()
	for switch in all + _movers:
		if not _is_alive(switch):
			continue
		switch.at = _centre(switch.near[0])
		var beyond := switch.at.distance_to(_eye) >= switch.distance
		if beyond != switch.is_far:
			switch.is_far = beyond
			_settle(switch)
	for switch in all:
		_put_off(switch)


func _settle_all() -> void:
	_look_at_all()
	for stretch in _due:
		for switch: Switch in _due[stretch]:
			_settle(switch)
	for switch in _movers:
		if _is_alive(switch):
			_settle(switch)


## Leaves the choice to the engine, a little past the border on the side where the camera is.
func _settle(switch: Switch) -> void:
	var border := switch.distance
	if enabled:
		border = _leaves_at(switch) + SLACK
		if switch.is_far:
			border = maxf(switch.distance - SLACK, 0.05)
	_part(switch, border, border)


## The last distance of the near levels and the first of the far ones (0: no limit).
func _part(switch: Switch, near_end: float, far_begin: float) -> void:
	for node in switch.near:
		var begin: float = node.get_meta(&"blend_begin", node.visibility_range_begin)
		node.set_meta(&"blend_end", near_end)
		_set_range(node, begin, near_end)
	for node in switch.far:
		var end: float = node.get_meta(&"blend_end", node.visibility_range_end)
		node.set_meta(&"blend_begin", far_begin)
		_set_range(node, far_begin, end)


## Told to the renderer only: the node keeps the numbers of its data.
func _set_range(node: GeometryInstance3D, begin: float, end: float) -> void:
	RenderingServer.instance_geometry_set_visibility_range(
		node.get_instance(), begin, end, 0.0, 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED
	)


func _begin(switch: Switch) -> void:
	for other in _changing.duplicate():
		if _share_a_level(other, switch):
			_end(other)
	changes += 1
	switch.done = 0.0
	_changing.append(switch)
	_part(switch, 0.0, 0.0)
	for node in switch.near + switch.far:
		_dress(node, true)
	_show_share(switch)
	_shade_once(switch)


## A heavy model throws the shadow of the next one: in their change the same shadow would be drawn
## twice, half of its dots each. The near level keeps it whole, and the far one throws none.
func _shade_once(switch: Switch) -> void:
	for far in switch.far:
		if far.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_ON:
			continue
		for near in switch.near:
			if near.visible and _throws_the_same(near, far):
				_cast(far, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
				_dress(near, false)
				switch.shaded.append(far)
				break


static func _throws_the_same(near: GeometryInstance3D, far: GeometryInstance3D) -> bool:
	return (
		near is MeshInstance3D
		and far is MeshInstance3D
		and _is_shadow(near)
		and mesh_of(near) == mesh_of(far)
		and near.layers == far.layers
		and near.global_transform.is_equal_approx(far.global_transform)
	)


func _cast(node: GeometryInstance3D, how: GeometryInstance3D.ShadowCastingSetting) -> void:
	RenderingServer.instance_geometry_set_cast_shadows_setting(
		node.get_instance(), how as RenderingServer.ShadowCastingSetting
	)


func _share_a_level(a: Switch, b: Switch) -> bool:
	for node in a.near + a.far:
		if node in b.near or node in b.far:
			return true
	return false


func _go_on(delta: float) -> void:
	for i in range(_changing.size() - 1, -1, -1):
		var switch := _changing[i]
		switch.done += delta / switch.seconds
		if switch.done >= 1.0 or not _is_alive(switch):
			_end(switch)
		else:
			_show_share(switch)


func _show_share(switch: Switch) -> void:
	var share := clampf(switch.done, 0.001, 0.999)
	for node in switch.near:
		_set_phase(node, -share if switch.is_far else share)
	for node in switch.far:
		_set_phase(node, share if switch.is_far else -share)


func _set_phase(node: GeometryInstance3D, phase: float) -> void:
	RenderingServer.instance_geometry_set_shader_parameter(
		node.get_instance(), TwinCode.PHASE, phase
	)


func _end(switch: Switch) -> void:
	_changing.erase(switch)
	switch.done = -1.0
	for node: Variant in switch.near + switch.far:
		if is_instance_valid(node):
			_set_phase(node, 0.0)
			_dress(node, false)
			if node in switch.shaded:
				_cast(node, node.cast_shadow)
	switch.shaded.clear()
	if _is_alive(switch):
		_settle(switch)


## Puts the twins on a node, or gives it back its own paints. Like the ranges, only the renderer
## knows. The surfaces of a MultiMesh have no paint of their own: the shared mesh wears the
## twins, which look the same on the groups that are not changing.
func _dress(node: GeometryInstance3D, on: bool) -> void:
	if _is_bare_shadow(node):
		var paint := TwinCode.shade().get_rid() if on else RID()
		RenderingServer.instance_geometry_set_material_override(node.get_instance(), paint)
		return
	if node.material_override != null:
		RenderingServer.instance_geometry_set_material_override(
			node.get_instance(), _paint(node.material_override, on)
		)
		return
	if node is MeshInstance3D:
		var single := node as MeshInstance3D
		for i in single.mesh.get_surface_count() if single.mesh != null else 0:
			var own := single.get_surface_override_material(i)
			var paint := _paint(single.get_active_material(i), true) if on else RID()
			if not on and own != null:
				paint = own.get_rid()
			RenderingServer.instance_set_surface_override_material(node.get_instance(), i, paint)
	elif node is MultiMeshInstance3D:
		var mesh := (node as MultiMeshInstance3D).multimesh.mesh
		var worn: int = _dressed.get(mesh, 0) + (1 if on else -1)
		_dressed[mesh] = worn
		if worn == (1 if on else 0):
			for i in mesh.get_surface_count():
				var paint := _paint(mesh.surface_get_material(i), on)
				RenderingServer.mesh_surface_set_material(mesh.get_rid(), i, paint)
		if worn == 0:
			_dressed.erase(mesh)


static func _is_shadow(node: GeometryInstance3D) -> bool:
	return node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY


## True for what only casts a shadow and has no paint that shapes it: it wears TwinCode.shade().
static func _is_bare_shadow(node: GeometryInstance3D) -> bool:
	return _is_shadow(node) and node.material_override == null and _is_solid(node)


## True for a mesh whose shadow does not depend on its paints.
static func _is_solid(node: GeometryInstance3D) -> bool:
	var mesh := mesh_of(node)
	for i in mesh.get_surface_count() if mesh != null else 0:
		if mesh.surface_get_material(i) != null:
			return false
	return true


func _paint(material: Material, on: bool) -> RID:
	if material == null:
		return RID()
	return twin_of(material).get_rid() if on else material.get_rid()


## The paint that looks like `material` and leaves out the pixels of `swap_phase`; the paint
## itself when its look cannot be written again.
func twin_of(material: Material) -> Material:
	if not TwinCode.can_write(material):
		return material
	var twin: ShaderMaterial = _twins.get(material)
	# The needles of the pines change shader with the way the picture is rebuilt.
	var code_of := (material as ShaderMaterial).shader if material is ShaderMaterial else null
	if twin != null and code_of != null and twin.get_meta(CODE_OF, code_of) != code_of:
		twin.shader = _shader_of(material)
		twin.set_meta(CODE_OF, code_of)
	if twin == null:
		twin = ShaderMaterial.new()
		twin.shader = _shader_of(material)
		_twins[material] = twin
		if code_of != null:
			twin.set_meta(CODE_OF, code_of)
		twin.render_priority = material.render_priority
		if material.next_pass != null:
			twin.next_pass = twin_of(material.next_pass)
	elif material.next_pass != null:
		twin_of(material.next_pass)
	# At every change: the rain, the hour or a script may have touched the real one.
	if material is BaseMaterial3D:
		var values := TwinCode.values_of(material as BaseMaterial3D)
		for key in values:
			twin.set_shader_parameter(key, values[key])
		return twin
	var painted := material as ShaderMaterial
	for uniform: Dictionary in painted.shader.get_shader_uniform_list():
		var key: String = uniform["name"]
		var value: Variant = painted.get_shader_parameter(key)
		twin.set_shader_parameter(key, value)
		if value == null:
			# A picture lent by its number (the ground array on the ice of the Floe) is known to
			# the renderer alone.
			value = RenderingServer.material_get_param(painted.get_rid(), key)
			if value is RID:
				RenderingServer.material_set_param(twin.get_rid(), key, value)
	return twin


## Paints that share a code share the shader too: each one is compiled once.
func _shader_of(material: Material) -> Shader:
	var painted := material as ShaderMaterial
	var code := (
		painted.shader.code if painted != null else TwinCode.of_plain(material as BaseMaterial3D)
	)
	if not _shaders.has(code):
		var shader := Shader.new()
		shader.code = TwinCode.with_phase(code)
		_shaders[code] = shader
	return _shaders[code]
