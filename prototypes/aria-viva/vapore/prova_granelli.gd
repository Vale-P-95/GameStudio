# PROTOTYPE - NOT FOR PRODUCTION
## Do the motes shine only in the sun, and do they send as much light when they are smaller than a
## point of the screen? Measured on drawn pictures, linear light. Exits 1 on failure.
## ./scatto.sh vapore/prova_granelli.gd
extends SceneTree

const Motes := preload("res://vapore/motes.gd")

var _failed := 0


func _initialize() -> void:
	root.use_hdr_2d = true
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color.BLACK
	var world := WorldEnvironment.new()
	world.environment = environment
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 60.0
	root.add_child(sun)
	sun.basis = Basis.looking_at(Vector3(0.05, -1.0, 0.0), Vector3.FORWARD)
	var camera := Camera3D.new()
	camera.fov = 40.0
	root.add_child(camera)
	camera.make_current()
	var motes := Motes.new()
	motes.fill(AABB(Vector3(-1.5, -1.0, -1.5), Vector3(3, 2, 3)), 3000)
	root.add_child(motes)
	motes.seconds = 5.0
	# A roof out of the picture; the sun leans by 0.05, so its shadow starts at x = 0.
	var roof := MeshInstance3D.new()
	var slab := BoxMesh.new()
	slab.size = Vector3(6, 0.2, 8)
	roof.mesh = slab
	roof.position = Vector3(2.55, 9.0, 0)
	roof.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	root.add_child(roof)
	roof.hide()

	camera.position = Vector3(0, 0, 7)
	var free := await _light()
	roof.show()
	var under := await _light()
	print("    left / right half: %s in the open, %s with the roof" % [free, under])
	_check("motes seen in the open (1 = none)", float(free.x + free.y < 1.0), 0)
	_check("light left under the roof, share", under.y / free.y, 0.05)
	_check("light lost outside its shadow, share", 1.0 - under.x / free.x, 0.08)
	roof.hide()
	var near := 0.0
	var worst := 0.0
	for away: float in [7.0, 14.0, 28.0]:
		camera.position.z = away
		var got := await _light()
		var sent := (got.x + got.y) * away * away
		near = sent if near == 0.0 else near
		worst = maxf(worst, absf(sent / near - 1.0))
		print("    %.0f m: light times distance squared %.1f" % [away, sent])
	_check("light kept from 7 to 28 m, worst relative", worst, 0.15)
	print("FAILED %d" % _failed if _failed > 0 else "ALL PASSED")
	quit(1 if _failed > 0 else 0)


## Sum of the linear green of the left and of the right half of the picture.
func _light() -> Vector2:
	for i in 4:
		await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	image.convert(Image.FORMAT_RGBAF)
	var v := image.get_data().to_float32_array()
	var out := Vector2.ZERO
	var wide := image.get_width()
	for i in v.size() / 4:
		if i % wide < wide / 2:
			out.x += v[i * 4 + 1]
		else:
			out.y += v[i * 4 + 1]
	return out


func _check(what: String, value: float, limit: float) -> void:
	var ok := value <= limit and not is_nan(value)
	if not ok:
		_failed += 1
	print("%s  %s: %.4f (limit %.4f)" % ["ok  " if ok else "FAIL", what, value, limit])
