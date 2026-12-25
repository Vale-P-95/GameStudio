# PROTOTYPE - NOT FOR PRODUCTION
extends "validate.gd"
## Draws confronto.jpg: the level that the card reads, its lowest value on each object, and what
## SceneNeed asks for. Run: SCREEN=960x540 godot_forward.sh --path . picture.tscn -- out=<file>

const PANEL := Vector2(960, 540)
const COLOURS: Array[Color] = [
	Color("d7263d"), Color("f46036"), Color("f9c22e"), Color("8ac926"), Color("1b998b"),
	Color("1982c4"), Color("6a4c93"), Color("3b3355"), Color("222222")
]

var _things: Array[MeshInstance3D] = []


func _validate() -> void:
	_camera.position = Vector3(0.0, 1.7, 0.0)
	_camera.rotation.x = -0.08
	var flat := Basis(Vector3.RIGHT, -PI / 2)
	var aside := Basis(Vector3.UP, PI / 2)
	_put(Shapes.quad(Vector2(80, 80), Vector2(20, 20), 24), Transform3D(flat, Vector3(0, 0, -39)))
	_put(
		Shapes.quad(Vector2(30, 4), Vector2(15, 2), 12), Transform3D(aside, Vector3(-1.6, 2, -15.5))
	)
	_put(BoxMesh.new(), Transform3D(aside.rotated(Vector3.UP, 0.5).scaled(Vector3(2, 3, 2)),
		Vector3(5.2, 1.5, -9)))
	_put(Shapes.rock(7), Transform3D(Basis.from_scale(Vector3.ONE * 1.6), Vector3(0.4, 0.6, -5)))
	_put(SphereMesh.new(), Transform3D(Basis(), Vector3(2.0, 0.7, -4.0)))
	_put(
		TorusMesh.new(),
		Transform3D(Basis(Vector3.RIGHT, 1.1).scaled(Vector3(2, 3, 2)), Vector3(1.5, 3.4, -14))
	)
	_put(SphereMesh.new(), Transform3D(Basis.from_scale(Vector3.ONE * 4), Vector3(8, 2, -28)))
	var need := SceneNeed.new()
	need.needs(_camera, _view)
	var asked: Array[float] = []
	for i in _things.size():
		asked.append(raw(need, "res://thing%d.png" % i))
	var levels := await picture()
	levels.convert(Image.FORMAT_RGBF)
	var truth: Array[float] = []
	for one in _things:
		for other in _things:
			other.visible = other == one
		truth.append(lowest(await picture()).x)
	for one in _things:
		one.visible = true
	var shown := Image.create_empty(SIZE.x, SIZE.y, false, Image.FORMAT_RGB8)
	for y in SIZE.y:
		for x in SIZE.x:
			var value := levels.get_pixel(x, y).r
			shown.set_pixel(x, y, _colour(value - LIFT) if value > 1.0 else Color(0.08, 0.08, 0.08))
	var page := SubViewport.new()
	page.size = Vector2i(int(PANEL.x) * 2, int(PANEL.y) * 2)
	page.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(page)
	_panel(page, 0, shown, "1. Livello letto dalla scheda, pixel per pixel")
	var lines: Array[String] = []
	for i in _things.size():
		lines.append("%+.2f" % truth[i])
	_panel(page, 1, await _painted(truth), "2. Il più fine che serve a ogni oggetto (vero)", lines)
	lines = []
	for i in _things.size():
		lines.append("%+.2f" % asked[i])
	_panel(page, 2, await _painted(asked), "3. Livello chiesto dalla formula", lines)
	_legend(page, truth, asked)
	for i in 3:
		await RenderingServer.frame_post_draw
	var out := "user://confronto.jpg"
	for word in OS.get_cmdline_user_args():
		if word.begins_with("out="):
			out = word.trim_prefix("out=")
	page.get_texture().get_image().save_jpg(out, 0.88)
	print("saved ", out)


func _put(mesh: Mesh, place: Transform3D) -> void:
	var body := MeshInstance3D.new()
	body.mesh = mesh
	body.transform = place
	var material := ShaderMaterial.new()
	material.shader = load("res://true_level.gdshader")
	for slot: String in ["plain_map", "sharp_map"]:
		var map := ImageTexture.create_from_image(
			Image.create_empty(2048, 2048, true, Image.FORMAT_R8)
		)
		map.take_over_path("res://%s%d.png" % [
			"thing" if slot == "plain_map" else "other", _things.size()
		])
		material.set_shader_parameter(slot, map)
	body.material_override = material
	_view.add_child(body)
	_things.append(body)


## The scene with one flat colour for each object.
func _painted(values: Array[float]) -> Image:
	var kept: Array[Material] = []
	for i in _things.size():
		kept.append(_things[i].material_override)
		var paint := StandardMaterial3D.new()
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		paint.albedo_color = _colour(values[i])
		_things[i].material_override = paint
	_view.use_hdr_2d = false
	var image := await picture()
	image.convert(Image.FORMAT_RGB8)
	_view.use_hdr_2d = true
	for i in _things.size():
		_things[i].material_override = kept[i]
	return image


static func _colour(level: float) -> Color:
	var at := clampf(level, 0.0, COLOURS.size() - 1.001)
	return COLOURS[int(at)].lerp(COLOURS[int(at) + 1], at - int(at))


func _panel(page: Node, slot: int, image: Image, title: String, lines: Array[String] = []) -> void:
	@warning_ignore("integer_division")
	var corner := Vector2(slot % 2, slot / 2) * PANEL
	var frame := TextureRect.new()
	frame.texture = ImageTexture.create_from_image(image)
	frame.position = corner
	page.add_child(frame)
	_write(page, corner + Vector2(16, 10), title, 28)
	for i in lines.size():
		var spot := _things[i].global_position
		if i < 2:
			spot = [Vector3(-0.2, 0, -3.4), Vector3(-1.6, 1.9, -3.2)][i]
		_write(page, corner + _camera.unproject_position(spot) - Vector2(30, 16), lines[i], 24)


func _legend(page: Node, truth: Array[float], asked: Array[float]) -> void:
	var corner := PANEL + Vector2(40, 40)
	_write(page, corner, "Livello: 0 = piena risoluzione, +1 = metà lato", 26)
	for i in COLOURS.size() - 1:
		var box := ColorRect.new()
		box.color = COLOURS[i]
		box.position = corner + Vector2(i * 80, 48)
		box.size = Vector2(76, 44)
		page.add_child(box)
		_write(page, box.position + Vector2(28, 4), str(i), 24)
	var names := [
		"terreno", "muro vicino", "cassa", "roccia", "sfera vicina", "anello", "sfera lontana"
	]
	for i in names.size():
		_write(page, corner + Vector2(0, 118 + i * 44), names[i], 24)
		_write(page, corner + Vector2(220, 118 + i * 44), "vero %+.2f   chiesto %+.2f   in più %.2f"
			% [truth[i], asked[i], truth[i] - asked[i]], 24)


func _write(page: Node, at: Vector2, words: String, tall: int) -> void:
	var label := Label.new()
	label.text = words
	label.position = at
	label.add_theme_font_size_override("font_size", tall)
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	label.add_theme_constant_override("outline_size", 8)
	page.add_child(label)
