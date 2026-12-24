## Does the playtester see what it must see? Puts known defects in a land (an unseen wall across
## a path, a closed pen, a chest without a collider next to a solid one), sends Wren there and
## looks for them in the book. The same path without them, and there and back, must be clean.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")
const Track := preload("res://tools/godot/playtester/track.gd")
const HeroDriver := preload("res://tools/godot/playtester/hero_driver.gd")
const LandSurvey := preload("res://tools/godot/playtester/land_survey.gd")

const WALL := Vector3(40.0, 24.0, 0.4)
const CHEST := Vector3(1.6, 1.4, 1.0)
const CHEST_NAME := "CassaDiProva"
## The same chest inside a shell of triangles, as the kits have: it does stop her.
const SHELL_NAME := "CassaConGuscio"
const SHELL := Vector3(0.24, 0.24, 0.24)

var _world: StillmereWorld


func _init(world: StillmereWorld) -> void:
	_world = world


## Names of the checks that failed: empty when the playtester can be trusted. `way` is a stretch
## of path with nothing in the way.
func run(way: PackedVector2Array, height: Callable) -> PackedStringArray:
	var failed := PackedStringArray()
	var track := Track.new(way)
	var middle := track.at(track.length * 0.5)
	var ahead := middle.direction_to(track.at(track.length * 0.5 + 1.0))
	var skip: Array[Node] = [_world.player, _world.terrain]
	var clean := FindingBook.new()
	var index := VisualIndex.new()
	index.build(_world, skip)
	await HeroDriver.new(_world, clean, index).follow("prova pulita", way, height)
	# There and back in one line, as the paths to a dead end are drawn.
	var bend := way.duplicate()
	bend.reverse()
	bend = way + bend
	await HeroDriver.new(_world, clean, index).follow("prova avanti e indietro", bend, height)
	if not clean.findings.is_empty():
		failed.append("strada libera: segnalati %d difetti" % clean.findings.size())

	var book := FindingBook.new()
	var wall := _block(WALL, middle, atan2(ahead.x, ahead.y))
	var chest := _chest(CHEST_NAME, track.at(3.0) + ahead.orthogonal() * 4.0)
	var solid := _chest(SHELL_NAME, track.at(3.0) - ahead.orthogonal() * 4.0)
	_add_shell(solid)
	await _world.get_tree().physics_frame
	await _world.get_tree().physics_frame
	index = VisualIndex.new()
	index.build(_world, skip)
	LandSurvey.new(_world, book, index, [track]).run()
	var driver := HeroDriver.new(_world, book, index)
	await driver.follow("prova con muro", way, height)
	wall.free()
	var pen: Array[Node] = []
	for i in 4:
		var side := Vector2.RIGHT.rotated(TAU * i / 4.0)
		pen.append(_block(Vector3(3.2, 12.0, 0.4), middle + side * 1.4, atan2(side.x, side.y)))
	await driver.wander(PackedVector2Array([middle, middle + ahead * 30.0]))
	for side in pen:
		side.free()
	chest.free()
	solid.free()
	if book.findings.any(
		func(f: Dictionary) -> bool:
			return f["kind"] == "senza collisione" and f["subject"] == SHELL_NAME
	):
		failed.append("cassa solida segnalata come vuota")
	for wanted: Array in [
		["muro invisibile", "prova con muro"],
		["trappola", "fuori strada"],
		["senza collisione", CHEST_NAME],
	]:
		if not book.findings.any(
			func(f: Dictionary) -> bool: return f["kind"] == wanted[0] and f["subject"] == wanted[1]
		):
			failed.append("%s: non vista" % wanted[0])
	if not failed.is_empty():
		for finding in clean.findings + book.findings:
			print("seen: %s, %s, %s" % [finding["kind"], finding["at"], finding["text"]])
	return failed


func _block(size: Vector3, at: Vector2, yaw: float) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "BloccoDiProva"
	body.collision_layer = StillmereWorld.LAYER_WORLD
	var box := BoxShape3D.new()
	box.size = size
	var shape := CollisionShape3D.new()
	shape.shape = box
	body.add_child(shape)
	body.position = Vector3(at.x, _world.height_at(at.x, at.y), at.y)
	body.rotation.y = yaw
	_world.add_child(body)
	return body


func _chest(chest_name: String, at: Vector2) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = CHEST
	var chest := MeshInstance3D.new()
	chest.name = chest_name
	chest.mesh = mesh
	chest.position = Vector3(at.x, _world.height_at(at.x, at.y) + CHEST.y * 0.5, at.y)
	_world.add_child(chest)
	return chest


func _add_shell(chest: MeshInstance3D) -> void:
	var skin := BoxMesh.new()
	skin.size = CHEST + SHELL
	var shape := CollisionShape3D.new()
	shape.shape = skin.create_trimesh_shape()
	var body := StaticBody3D.new()
	body.collision_layer = StillmereWorld.LAYER_WORLD
	body.add_child(shape)
	chest.add_child(body)
