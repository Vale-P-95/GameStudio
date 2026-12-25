# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## CPU time for 2000 objects, and what looking ahead is worth.
## Run: godot --headless --path . -s bench.gd

const Shapes := preload("shapes.gd")
const TestScene := preload("test_scene.gd")
const OBJECTS := 2000
const TEXTURES := 200
const LEAD := 0.5

var _world := Node3D.new()
var _camera := Camera3D.new()


func _initialize() -> void:
	# The tree is not running yet: without this the nodes have no global transform.
	await process_frame
	root.add_child(_world)
	root.add_child(_camera)
	_camera.fov = 70.0
	var dice := RandomNumberGenerator.new()
	dice.seed = 9
	var materials: Array[Material] = []
	for i in TEXTURES:
		var made := StandardMaterial3D.new()
		made.albedo_texture = TestScene.texture("res://t%d.png" % i, 4096)
		made.normal_enabled = true
		made.normal_texture = TestScene.texture("res://n%d.png" % i, 4096)
		materials.append(made)
	var meshes: Array[Mesh] = [
		BoxMesh.new(), SphereMesh.new(), TorusMesh.new(), Shapes.rock(1), Shapes.rock(2),
		Shapes.quad(Vector2(12.0, 4.0), Vector2(6.0, 2.0), 6)
	]
	for mesh in meshes:
		var begun := Time.get_ticks_usec()
		var groups := MeshClusters.of(mesh, 0)
		print("clusters of a mesh, once: %5d triangles, %2d groups, %6.2f ms"
			% [groups.triangles[0], groups.count() - 1, (Time.get_ticks_usec() - begun) / 1000.0])
	for i in OBJECTS:
		var body := MeshInstance3D.new()
		body.mesh = meshes[i % meshes.size()]
		body.material_override = materials[dice.randi() % TEXTURES]
		body.position = Vector3(dice.randf_range(-100, 100), 1.0, dice.randf_range(-100, 100))
		body.rotation.y = dice.randf_range(0, TAU)
		body.scale = Vector3.ONE * dice.randf_range(0.5, 3.0)
		_world.add_child(body)
	var need := SceneNeed.new()
	need.height = 1440.0
	var begun := Time.get_ticks_usec()
	need.refresh(_world)
	print("refresh of %d objects: %.1f ms" % [OBJECTS, (Time.get_ticks_usec() - begun) / 1000.0])
	_time(need, "now", 0.0, 0.0)
	_time(need, "now + 0.25 s + 0.5 s", LEAD, 0.0)
	_time(need, "now + guard 30 degrees", 0.0, 0.52)
	_spread_over_frames(need)
	_one_by_one(need)
	_worth(need, dice)
	_crowd(need, dice)
	quit()


func _time(
	need: SceneNeed, what: String, lead: float, turn: float, objects := OBJECTS
) -> void:
	var times: Array[float] = []
	var opened := 0
	for i in 15:
		_camera.position = Vector3(i * 9.0 - 60.0, 1.7, 5.0)
		_camera.rotation.y = i * 1.3
		var poses := need.poses(_camera, Vector3(6, 0, 0), Vector3(0, 1, 0), lead, turn)
		var begun := Time.get_ticks_usec()
		need.begin(poses)
		need.step(0)
		times.append((Time.get_ticks_usec() - begun) / 1000.0)
		for pose in poses:
			opened += pose.looked_at
	times.sort()
	print("%-24s median %6.2f ms, worst %6.2f ms, %5.2f us per object, %d groups looked at"
		% [what, times[7], times[14], times[7] * 1000.0 / objects, opened / 15.0])


## Rounds spread over frames of 1/60 s, with the sums on another thread and without.
func _spread_over_frames(need: SceneNeed) -> void:
	for threaded: bool in [false, true]:
		need.threaded = threaded
		var rounds := 9 if threaded else 3
		for budget: int in [300, 500, 1000]:
			var frames: Array[int] = []
			var spent: Array[float] = []
			var longest := 0
			var whole: Array[float] = []
			for turn in rounds:
				var round_begun := Time.get_ticks_usec()
				need.begin(need.poses(_camera, Vector3(6, 0, 0), Vector3(0, 1, 0), LEAD))
				var busy := Time.get_ticks_usec() - round_begun
				var count := 0
				var done := false
				while not done:
					var begun := Time.get_ticks_usec()
					done = need.step(budget)
					var used := Time.get_ticks_usec() - begun
					longest = maxi(longest, used)
					busy += used
					count += 1
					OS.delay_usec(maxi(16667 - used, 0) if not done else 0)
				frames.append(count)
				spent.append(busy / 1000.0)
				whole.append((Time.get_ticks_usec() - round_begun) / 1000.0)
			frames.sort()
			spent.sort()
			whole.sort()
			print("%s, budget %4d us: complete in %3d frames (worst %3d), %6.1f ms; main thread %5.2f ms in all, longest step %d us"
				% ["thread   " if threaded else "no thread", budget, frames[rounds / 2], frames[-1], whole[rounds / 2], spent[rounds / 2], longest])


## A run with turns. The request made LEAD seconds ago is compared with what is needed now.
func _worth(need: SceneNeed, dice: RandomNumberGenerator) -> void:
	var late := {"still": 0, "ahead": 0, "guard": 0}
	var asked := {"still": 0.0, "ahead": 0.0, "guard": 0.0}
	var wanted := 0
	var spent := 0.0
	for i in 60:
		var velocity := Vector3(dice.randf_range(-8, 8), 0, dice.randf_range(-8, 8))
		var spin := Vector3(0, dice.randf_range(-2, 2), 0)
		_camera.position = Vector3(dice.randf_range(-60, 60), 1.7, dice.randf_range(-60, 60))
		_camera.rotation = Vector3(0, dice.randf_range(0, TAU), 0)
		var requests := {}
		for how: String in late:
			var lead := LEAD if how != "still" else 0.0
			var turn := 0.35 if how == "guard" else 0.0
			var reach := 1.0 if how == "guard" else 0.0
			need.begin(need.poses(_camera, velocity, spin, lead, turn, reach))
			need.step(0)
			requests[how] = need.levels
			asked[how] += _megabytes(need.levels)
		# The player does not do exactly what was foreseen.
		_camera.position += velocity * LEAD * dice.randf_range(0.6, 1.2)
		_camera.rotation += spin * LEAD * dice.randf_range(0.6, 1.2)
		need.begin(need.poses(_camera))
		need.step(0)
		wanted += need.levels.size()
		spent += _megabytes(need.levels)
		for path in need.levels:
			for how: String in late:
				if floorf(requests[how].get(path, 99.0)) > floorf(need.levels[path]):
					late[how] += 1
	print("needed half a second later: %d textures over 60 runs, %.0f MB (BC7) each time"
		% [wanted, spent / 60.0])
	for how: String in late:
		print("  request %-6s too coarse or missing %5.1f%%, %.0f MB"
			% [how, 100.0 * late[how] / wanted, asked[how] / 60.0])


## BC7 takes a byte per texel, the smaller levels add a third.
static func _megabytes(levels: Dictionary[String, float]) -> float:
	var sum := 0.0
	for level: float in levels.values():
		sum += pow(4.0, -floorf(level)) * 4096.0 * 4096.0 * 4.0 / 3.0 / 1048576.0
	return sum


## Nodes that come and go, their meshes known already.
func _one_by_one(need: SceneNeed) -> void:
	var nodes := _world.get_children()
	var begun := Time.get_ticks_usec()
	for node in nodes:
		need.remove(node)
	var removed := Time.get_ticks_usec()
	for node in nodes:
		need.add(node)
	var added := Time.get_ticks_usec()
	need.step(0)
	var read := Time.get_ticks_usec()
	print("per node: remove() %.1f us, add() %.1f us, reading it later in step() %.1f us" % [
		(removed - begun) / float(OBJECTS), (added - removed) / float(OBJECTS), (read - added) / float(OBJECTS)
	])


## 20,000 instances in one MultiMesh.
func _crowd(need: SceneNeed, dice: RandomNumberGenerator) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = Shapes.rock(4)
	many.instance_count = 20000
	var buffer := PackedFloat32Array()
	for i in 20000:
		var place := Vector3(dice.randf_range(-150, 150), 0, dice.randf_range(-150, 150))
		var size := dice.randf_range(0.3, 1.5)
		buffer.append_array([size, 0, 0, place.x, 0, size, 0, place.y, 0, 0, size, place.z])
	many.buffer = buffer
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = (_world.get_child(0) as MeshInstance3D).material_override
	var alone := Node3D.new()
	root.add_child(alone)
	alone.add_child(node)
	var begun := Time.get_ticks_usec()
	need.refresh(alone)
	print("one MultiMesh of 20000: refresh %.0f ms" % ((Time.get_ticks_usec() - begun) / 1000.0))
	_time(need, "  now", 0.0, 0.0, 20000)
