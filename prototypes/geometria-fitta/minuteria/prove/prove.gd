## Makes the evidence: `-- prove=foto|cammino|conti|stesso cartella=<dir>`. Tools only.
extends Node

const VISTE: PackedStringArray = ["occhi", "basso", "terza"]

var what := ""
var main: Node3D
var folder := "/home/user/tools/data/minuteria"


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("cartella="):
			folder = argument.get_slice("=", 1)
	DirAccess.make_dir_recursive_absolute(folder)
	await _wait(3)
	await call(what)
	get_tree().quit()


func _wait(frames: int) -> void:
	for i in frames:
		await RenderingServer.frame_post_draw


func _shoot(file: String) -> Image:
	await _wait(3)
	var image := get_viewport().get_texture().get_image()
	if file != "":
		image.save_png(folder.path_join(file + ".png"))
	return image


## Before, after for the three views.
func foto() -> void:
	for which in VISTE:
		main.vista(which)
		main.accendi(false)
		await _shoot(which + "_prima")
		main.accendi(true)
		await _shoot(which + "_dopo")
		print(which, " ", _totals())


func _totals() -> Dictionary:
	var counts: Array[PackedInt32Array] = main.minuteria.conta()
	var seen := 0
	var shadow := 0
	var many := 0
	for family in counts.size():
		var form: FormeMinute = main.minuteria.forme[family]
		for level in form.triangles.size():
			seen += counts[family][level] * form.triangles[level]
			many += counts[family][level]
		shadow += counts[family][4] * form.triangles[GeneriMinuti.OMBRA[family]]
	return {liste = counts, istanze = many, triangoli = seen, triangoli_ombra = shadow}


## Every shape at each mesh, from near: to judge the modelling.
func catalogo() -> void:
	main.luogo.visible = false
	main.minuteria.visible = false
	var floor_mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(40, 40)
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.34, 0.25, 0.17)
	plane.material = paint
	floor_mesh.mesh = plane
	add_child(floor_mesh)
	for family in FormeMinute.Famiglia.size():
		prints("scala", main.minuteria.forme[family].swells, main.minuteria.forme[family].triangles)
		var form: FormeMinute = main.minuteria.forme[family]
		var rows := form.shapes.get_height()
		var holder := Node3D.new()
		add_child(holder)
		for level in form.meshes.size():
			var many := MultiMesh.new()
			many.transform_format = MultiMesh.TRANSFORM_3D
			many.use_custom_data = true
			many.mesh = form.meshes[level]
			many.instance_count = rows
			for row in rows:
				var column := row % 11
				var line := level * 2 + row / 11
				many.set_instance_transform(row, Transform3D(Basis(Vector3.UP, 0.6), Vector3((column - 5) * 1.15, 0, (line - 3) * 1.1)))
				many.set_instance_custom_data(row, Color(row, 0, fmod(row * 0.37 + 0.1, 1.0), 0))
			var node := MultiMeshInstance3D.new()
			node.multimesh = many
			node.material_override = main.minuteria.materiale(family, level)
			node.custom_aabb = AABB(Vector3(-20, -5, -20), Vector3(40, 10, 40))
			holder.add_child(node)
		main.camera.position = Vector3(0, 6.2, 5.6)
		main.camera.look_at(Vector3(0, 0, 0.15))
		await _shoot("catalogo_%d" % family)
		holder.queue_free()


## How many things and triangles with each saving off, view by view.
func conti() -> void:
	var small: Minuteria = main.minuteria
	for which in VISTE:
		main.vista(which)
		await _wait(3)
		prints(which, "normale", _totals())
		small.usa_profondita = false
		await _wait(2)
		prints(which, "senza_profondita", _totals())
		small.usa_profondita = true
