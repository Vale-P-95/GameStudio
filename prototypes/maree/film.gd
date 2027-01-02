## Films the tide over the harbour in grey. Heights and shapes are those of the game: the greybox of
## the plan, the finished beach, reef, wreck, boat, crane and raft without their paint, the bed of
## the sea. It reads the repository and changes nothing in it. See README.md.
extends Node3D

const DATA := "src/levels/narrows_porto/data/"
const MODELS := "assets/art/environments/"
const SIDE := 256
const CORNER := Vector2(-150.0, -150.0)
## Seconds of a film, and the shots: eye, target, first hour, hours shown, title.
const LENGTH := 12.0
const SHOTS: Dictionary[String, Array] = {
	"porto": [Vector3(-78, 48, 74), Vector3(-10, 0, -4), 6.4, 24.0, "Il porto, un giorno intero"],
	"gru": [Vector3(21, 4.6, 15.5), Vector3(6.5, 1.5, 0.5), 6.4, 12.35, "La barca sotto la gru"],
	"nave": [Vector3(-66, 11, 22), Vector3(-40, 1.5, -10), 6.4, 12.35, "La nave sulla secca"],
	"guado": [Vector3(-3, 6.5, 20), Vector3(-19, -0.5, 3), 6.4, 12.35, "Il guado e la zattera"],
}
## Heights of the boat (m): how much lower than today she sits, and the sea that lifts her then.
const BOAT_LOWER := 0.3
const BOAT_FLOATS := 0.46
## The deck of the raft over the still sea, and where it lies aground.
const RAFT_DECK := 0.6
const RAFT_GROUNDED := 0.15
const RAFT_WAY := Vector2(-22.4, -10.95)
## Who stands in the picture for scale, 1.7 m tall.
const PEOPLE: Array[Vector3] = [
	Vector3(13, 0.06, 6), Vector3(-12, -0.85, 9), Vector3(-36.5, 0.55, -9), Vector3(4, 3.5, -5)
]
const TINTS: Dictionary[String, Color] = {
	"sand": Color(0.72, 0.69, 0.62),
	"rock": Color(0.52, 0.52, 0.53),
	"wood": Color(0.5, 0.46, 0.42),
	"ship": Color(0.3, 0.3, 0.32),
	"boat": Color(0.78, 0.5, 0.3),
	"wren": Color(0.8, 0.25, 0.2),
	"wall": Color(0.76, 0.76, 0.76)
}

var shot := "porto"
var day := 0
var still := -1.0
var time := 0.0

var _root := ProjectSettings.globalize_path("res://").path_join("../../")
var _paints: Array[ShaderMaterial] = []
var _boat := Node3D.new()
var _raft := Node3D.new()
var _water: MeshInstance3D
var _sun := DirectionalLight3D.new()
var _sky := Environment.new()
var _words := Label.new()
var _gauge := Control.new()
var _level := 0.0


func _ready() -> void:
	for said in OS.get_cmdline_user_args():
		var pair := said.trim_prefix("--").split("=")
		match pair[0]:
			"shot":
				shot = pair[1]
			"day":
				day = int(pair[1])
			"still":
				still = float(pair[1])
	_lay_bed()
	_build_plan()
	_take("narrows_riva/riva_porto.glb", ["spiaggia"], "sand", self)
	_take("narrows_porto/secca_terra.glb", ["secca_", "spiaggia_"], "rock", self)
	_take("narrows_porto/secca.glb", ["Lontano_"], "wood", self)
	_take("narrows_porto/pontile.glb", ["Lontano_"], "wood", self)
	_take("narrows_porto/relitto.glb", ["Lontano_"], "ship", self, ["Lontano_CimaAlzata"])
	add_child(_boat)
	_take("narrows_porto/barche.glb", ["BarcaVela"], "boat", _boat)
	_take("narrows_porto/barche.glb", ["BarcaRemi"], "wood", self)
	add_child(_raft)
	_raft.position = Vector3(RAFT_WAY.y, 0.0, 6.0)
	_take("narrows_porto/zattera.glb", ["Lontano_"], "boat", _raft)
	_stand_crane()
	for at in PEOPLE:
		var body := MeshInstance3D.new()
		var shape := CapsuleMesh.new()
		shape.radius = 0.22
		shape.height = 1.7
		body.mesh = shape
		body.material_override = _paint("wren")
		body.position = at + Vector3.UP * 0.85
		add_child(body)
	_light()
	_say()


func _process(delta: float) -> void:
	var part := still if still >= 0.0 else clampf(time / LENGTH, 0.0, 1.0)
	_show(day * 24.0 + SHOTS[shot][2] + SHOTS[shot][3] * part)
	time += delta
	if still < 0.0 and time > LENGTH:
		get_tree().quit()


func _show(hours: float) -> void:
	_level = Tide.level(hours)
	_water.position.y = _level
	for paint in _paints:
		paint.set_shader_parameter(&"sea_level", _level)
	_boat.position.y = maxf(_level - BOAT_FLOATS, 0.0) - BOAT_LOWER
	# She crosses while there is water, and lies where the ebb leaves her.
	_raft.position.y = maxf(_level + RAFT_DECK, RAFT_GROUNDED)
	if _level + RAFT_DECK > RAFT_GROUNDED:
		_raft.position.x = lerpf(RAFT_WAY.y, RAFT_WAY.x, 0.5 - 0.5 * cos((hours - 6.4) * TAU / 2.6))
	var hour := fposmod(hours, 24.0)
	var up := sin((hour - 6.0) / 13.0 * PI) if hour > 6.0 and hour < 19.0 else 0.0
	_sun.rotation = Vector3(
		-lerpf(0.25, 1.0, up), lerpf(-1.9, 1.3, clampf((hour - 6.0) / 13.0, 0.0, 1.0)), 0.0
	)
	_sun.light_energy = lerpf(0.25, 1.15, smoothstep(0.0, 0.35, up))
	_sky.ambient_light_energy = lerpf(0.45, 0.75, smoothstep(0.0, 0.35, up))
	_sky.background_color = Color(0.16, 0.19, 0.25).lerp(
		Color(0.78, 0.82, 0.86), smoothstep(0.0, 0.3, up)
	)
	var way := "sale" if Tide.rising(hours) else "scende"
	var clock := [int(hour), int(fposmod(hour, 1.0) * 60.0), _level, way]
	_words.text = SHOTS[shot][4] + "\nore %02d:%02d   mare %+.2f m   %s" % clock
	_gauge.queue_redraw()


func _paint(kind: String) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = preload("ground.gdshader")
	paint.set_shader_parameter(&"tint", TINTS[kind])
	_paints.append(paint)
	return paint


## The meshes of a model whose name begins with one of `starts`, without their paint.
func _take(
	path: String, starts: Array, kind: String, under: Node3D, never: Array = []
) -> Dictionary[String, MeshInstance3D]:
	var file := GLTFDocument.new()
	var state := GLTFState.new()
	state.handle_binary_image_mode = GLTFState.HANDLE_BINARY_IMAGE_MODE_DISCARD_TEXTURES
	var found: Dictionary[String, MeshInstance3D] = {}
	if file.append_from_file(_root + MODELS + path, state) != OK:
		push_error("Model not here: " + path)
		return found
	var scene := file.generate_scene(state)
	var paint := _paint(kind)
	for drawn: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var title := String(drawn.name)
		if never.has(title) or not starts.any(func(s: String) -> bool: return title.begins_with(s)):
			continue
		var mine := MeshInstance3D.new()
		mine.mesh = drawn.mesh
		mine.material_override = paint
		under.add_child(mine)
		found[title] = mine
	scene.free()
	return found


## The crane with its boom over the boat, as HarbourCrane puts it together.
func _stand_crane() -> void:
	var crane := Node3D.new()
	crane.position = Vector3(7.75, 4.9, -3.4)
	add_child(crane)
	var parts := _take("narrows_porto/gru_ruota.glb", ["Lontano_"], "wood", crane)
	var at: Dictionary[String, Vector3] = {
		"Lontano_GruRuota": Vector3(-0.53, 2.5, 0.0),
		"Lontano_GruPuleggia": Vector3(0.35, 5.46, 6.5),
		"Lontano_GruManovella": Vector3(-1.2, 1.0, 0.261),
		"Lontano_GruNottolino": Vector3(-1.365, 1.215, 0.056),
		"Lontano_GruCarico": Vector3(0.35, -0.9, 6.67)
	}
	for title in at:
		if parts.has(title):
			parts[title].position = at[title]
	var rope := MeshInstance3D.new()
	var line := CylinderMesh.new()
	line.top_radius = 0.03
	line.bottom_radius = 0.03
	line.height = 6.3
	rope.mesh = line
	rope.position = Vector3(0.35, 2.3, 6.67)
	rope.material_override = _paint("ship")
	crane.add_child(rope)


func _lay_bed() -> void:
	var bytes := FileAccess.get_file_as_bytes(_root + DATA + "zone_mare.bin")
	var map := Image.create_from_data(SIDE, SIDE, false, Image.FORMAT_RGBAH, bytes)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in SIDE:
		for i in SIDE:
			var high := map.get_pixel(i, j).a - 0.03
			tool.add_vertex(Vector3(CORNER.x + i + 0.5, high, CORNER.y + j + 0.5))
	for j in SIDE - 1:
		for i in SIDE - 1:
			var a := j * SIDE + i
			for k: int in [a, a + 1, a + SIDE, a + 1, a + SIDE + 1, a + SIDE]:
				tool.add_index(k)
	tool.generate_normals()
	var bed := MeshInstance3D.new()
	bed.mesh = tool.commit()
	bed.material_override = _paint("sand")
	add_child(bed)
	_water = MeshInstance3D.new()
	var sheet := PlaneMesh.new()
	sheet.size = Vector2(900, 900)
	_water.mesh = sheet
	var paint := ShaderMaterial.new()
	paint.shader = preload("water.gdshader")
	_water.material_override = paint
	add_child(_water)


## Houses, quay and cliffs of the plan. Beach, boats and wreck come from their models.
func _build_plan() -> void:
	var data: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(_root + DATA + "zone_grigio.json")
	)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	for piece: Dictionary in data["pezzi"]:
		var title: String = piece["nome"]
		if not piece.has("materiale") or title in ["spiaggia", "puntello", "albero", "rullo"]:
			continue
		if title.begins_with("barca a") or title.begins_with("Ceste"):
			continue
		var faces := _faces_of(piece)
		var centre := Vector3.ZERO
		for at in faces:
			centre += at / faces.size()
		# The reef and the wreck.
		if Rect2(-62.0, -38.0, 37.0, 56.0).has_point(Vector2(centre.x, centre.z)):
			continue
		for at in faces:
			tool.add_vertex(at)
	tool.generate_normals()
	var drawn := MeshInstance3D.new()
	drawn.mesh = tool.commit()
	drawn.material_override = _paint("wall")
	add_child(drawn)


static func _faces_of(piece: Dictionary) -> PackedVector3Array:
	if piece.has("scatola"):
		var n: Array = piece["scatola"]
		var box := BoxMesh.new()
		box.size = Vector3(n[3] - n[0], n[4] - n[1], n[5] - n[2])
		var middle := Vector3(n[0], n[1], n[2]) + box.size * 0.5
		return Transform3D(Basis.IDENTITY, middle) * box.get_faces()
	var faces := PackedVector3Array()
	var c: Array = piece["vertici"]
	for i: int in piece["facce"]:
		faces.append(Vector3(c[i * 3], c[i * 3 + 1], c[i * 3 + 2]))
	return faces


func _light() -> void:
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 190.0
	add_child(_sun)
	_sky.background_mode = Environment.BG_COLOR
	_sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_sky.ambient_light_color = Color(0.85, 0.9, 1.0)
	var world := WorldEnvironment.new()
	world.environment = _sky
	add_child(world)
	var camera := Camera3D.new()
	camera.fov = 50.0
	add_child(camera)
	camera.look_at_from_position(SHOTS[shot][0], SHOTS[shot][1])


func _say() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	_gauge.draw.connect(_draw_gauge)
	layer.add_child(_gauge)
	_words.position = Vector2(28, 20)
	_words.add_theme_font_size_override(&"font_size", 28)
	_words.add_theme_constant_override(&"outline_size", 10)
	_words.add_theme_color_override(&"font_outline_color", Color(0.05, 0.08, 0.12))
	layer.add_child(_words)


## A staff on the right with the heights that matter, and the sea beside it.
func _draw_gauge() -> void:
	var font := ThemeDB.fallback_font
	_gauge.draw_rect(Rect2(1030, 405, 240, 295), Color(0.05, 0.08, 0.12, 0.7))
	var top := remap(_level, -1.5, 1.0, 680.0, 420.0)
	_gauge.draw_rect(Rect2(1046, top, 22, 690 - top), Color(0.45, 0.68, 0.95))
	var marks: Dictionary[String, float] = {
		"soglia della cantina": 0.8,
		"roccia della nave": 0.5,
		"spiaggia": 0.05,
		"mare di oggi": -0.3
	}
	for title in marks:
		var y := remap(marks[title], -1.5, 1.0, 680.0, 420.0)
		_gauge.draw_line(Vector2(1042, y), Vector2(1080, y), Color.WHITE, 2.0)
		_gauge.draw_string(font, Vector2(1088, y + 6), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 17)
