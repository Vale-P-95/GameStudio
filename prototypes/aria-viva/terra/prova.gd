## Numbers only, no picture and no game: a made-up gorge with a brook, a bridge, a house, a barrel,
## trees and a pool, whose answers are known; then the air hour by hour; then the moving window.
## Usage: godot --headless --path prototypes/aria-viva -s terra/prova.gd   (exit code 1 = wrong)
extends SceneTree

const Job := preload("ground_job.gd")
const Ground := preload("ground_top.gd")
const Settings := preload("air_settings.gd")
const Living := preload("attach.gd")
const SIDE := 256
const RIM := 20.0

var _wrong := 0


func _initialize() -> void:
	_check_ground()
	_check_window()
	for land: String in ["cedar_deep", "eight_vales"]:
		_check_hours(land)
	_check(Settings.for_land("nowhere") == null, "a land without a file has no air")
	var bare := Node3D.new()
	_check(Living.apply(bare) == null, "no air on a land that cannot have it")
	_check(bare.get_child_count() == 0, "and nothing is left behind")
	Living.remove(bare)
	bare.free()
	print("prova terra: %s" % ("tutto giusto" if _wrong == 0 else "%d errori" % _wrong))
	quit(1 if _wrong > 0 else 0)


## A test that breaks half way must not stay there for ever.
func _process(_delta: float) -> bool:
	return true


## A gorge 24 m wide along z, its floor at 0 and its rims at RIM, centred on x = 0.
func _land() -> Job:
	var job := Job.new()
	var folder := (get_script() as Script).resource_path.get_base_dir()
	job.rules = JSON.parse_string(FileAccess.get_file_as_string(folder + "/data/ground.json"))
	job.columns = SIDE
	job.corner = Vector2.ONE * SIDE * -0.5
	for j in SIDE:
		for i in SIDE:
			job.heights.append(0.0 if absf(job.corner.x + i) < 12.0 else RIM)
	job.heights[0] = NAN
	var brook := PackedVector2Array([Vector2(0.0, -100.0), Vector2(0.0, -40.0)])
	job.streams.append({"points": brook, "width": 4.0, "depth": 0.3})
	job.pools.append({"centre": Vector2(0.0, 60.0), "half": Vector2(9.0, 9.0), "level": 2.0})
	_box(job, Vector3(0.0, RIM + 0.5, 0.0), Vector3(30.0, 1.0, 3.0))  # bridge from rim to rim
	_box(job, Vector3(60.0, RIM + 6.0, 0.0), Vector3(14.0, 0.6, 14.0))  # roof of a house
	for side: float in [-1.0, 1.0]:
		_box(job, Vector3(60.0 + side * 6.5, RIM + 3.0, 0.0), Vector3(1.0, 6.0, 14.0))
		_box(job, Vector3(60.0, RIM + 3.0, side * 6.5), Vector3(14.0, 6.0, 1.0))
	_box(job, Vector3(-60.0, RIM + 0.3, 0.0), Vector3(5.0, 0.6, 5.0))  # a low step
	job.trunks.append(Vector4(-80.5, 40.5, 0.5, RIM + 11.0))
	job.trunks.append(Vector4(-80.5, 60.5, 0.5, RIM - 50.0))  # under the land
	return job


func _box(job: Job, at: Vector3, size: Vector3) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	job.solids.append([mesh.get_faces(), Transform3D(Basis.IDENTITY, at), true])


func _check_ground() -> void:
	var job := _land()
	job.run()
	_near(_top(job, 0.5, 0.5), 0.0, 0.01, "air runs under the bridge")
	_near(_ground(job, 0.5, 30.5), 0.0, 0.01, "floor of the gorge")
	_near(_ground(job, 30.5, 30.5), RIM, 0.01, "rim of the gorge")
	_near(_top(job, 60.5, 0.5), RIM + 6.3, 0.05, "the inside of a house is full")
	_near(_top(job, 53.5, 0.5), RIM + 6.3, 0.05, "so are its walls")
	_near(_top(job, 75.5, 0.5), RIM, 0.01, "beside the house there is nothing")
	_near(_top(job, -60.5, 0.5), RIM, 0.01, "a low step does not stop the wind")
	_near(_ground(job, 0.5, 60.5), 2.0, 0.01, "air rests on the pool")
	_near(_ground(job, 0.5, -60.5), 0.3, 0.01, "and on the brook")
	_near(_top(job, -80.5, 40.5), RIM, 0.01, "a tree is not a wall")
	_near(job.rough_at(job.cell_of(-80.5, 40.5)), 0.25, 0.001, "a tree slows the air")
	_near(job.rough_at(job.cell_of(-80.5, 60.5)), 0.0, 0.001, "a buried one does not")
	_check(is_finite(job.ground[0]), "a hole in the terrain leaves no hole in the air")
	_check(job.open_cells > 0 and job.closed_cells > 0, "both a bridge and a roof were seen")
	_check(job.near_heights.get_width() == SIDE / 2 + 256, "half a window more on each side")
	print("conto della terra finta: %d ms" % job.done_ms)


func _check_window() -> void:
	var ground := Ground.new()
	var job := _land()
	job.run()
	ground.job = job
	ground.set("_rules", job.rules)
	ground.follow(Vector3.ZERO)
	var first := ground.window(false)
	_check(absf(first.x + 256.0) < 9.0 and first.z == 512.0, "the window is centred")
	var texture := ground.near_heights
	_check(not ground.follow(Vector3(9.0, 0.0, 9.0)), "a small step moves nothing")
	var steps: Array[Vector2i] = []
	ground.moved.connect(func(_far: bool, cells: Vector2i) -> void: steps.append(cells))
	_check(ground.follow(Vector3(40.0, 0.0, 0.0)), "a long one does")
	_check(steps == [Vector2i(16, 0)] or steps == [Vector2i(24, 0)], "by whole steps")
	_check(ground.near_heights == texture, "the texture stays the same object")
	_near(ground.heights_at(60.5, 0.5).y, RIM + 6.3, 0.05, "and heights stay in their place")
	ground.follow(Vector3(9000.0, 0.0, 9000.0))
	_check(ground.near_heights.get_width() == 256, "far out of the land the window holds")
	ground.free()


func _check_hours(land: String) -> void:
	var settings: Settings = Settings.for_land(land)
	_check(settings != null, "%s has its file" % land)
	var before := settings.sample(23.99)
	for quarter in 96:
		var hour := quarter * 0.25
		var air := settings.sample(hour)
		_check(air["sigma"] > 0.0 and air["sigma"] < 0.05, "%s sane at %.2f" % [land, hour])
		var jump := absf(air["mist"]["amount"] - before["mist"]["amount"])
		_check(jump < 0.2, "%s mist jumps by %.2f at %.2f" % [land, jump, hour])
		before = air
	var night: Dictionary = settings.mist(4.0)
	var noon: Dictionary = settings.mist(13.0)
	_check(night["amount"] > 0.85 and night["birth"] > 0.0, "%s: mist at night" % land)
	var sparse: bool = noon["amount"] < night["amount"] * 0.75
	_check(sparse and noon["death"] > 0.0, "%s: thinner at noon" % land)
	var wet := settings.sample(12.0, 1.0)
	_check(wet["sigma"] > settings.sample(12.0)["sigma"], "%s: rain thickens the air" % land)
	var floor_of_rain: float = settings.data["rain"]["mist_floor"]
	_check(wet["mist"]["amount"] >= floor_of_rain, "%s: rain leaves mist" % land)


func _ground(job: Job, x: float, z: float) -> float:
	return job.ground[job.cell_of(x, z)]


func _top(job: Job, x: float, z: float) -> float:
	return job.top[job.cell_of(x, z)]


func _near(found: float, wanted: float, slack: float, what: String) -> void:
	_check(absf(found - wanted) <= slack, "%s (%.3f, not %.3f)" % [what, found, wanted])


func _check(right: bool, what: String) -> void:
	if not right:
		_wrong += 1
		printerr("SBAGLIATO: ", what)
