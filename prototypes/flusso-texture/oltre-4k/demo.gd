# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## 30 cm view, grazing light, base texture vs synthesised pages. Writes confronto.jpg.
## The frame is the middle 960x540 of a QHD screen with a 38 degree lens, pixel for pixel.
## Args: [--amount=1.0] [--mat=stone|bark|cloth] [--free-relief] [--out=path]

const VIEW := Vector2i(960, 540)
const SIDE := 2048          # 256 base texels x 8

var rd: RenderingDevice
var synth: PageSynth
var material: ShaderMaterial


func _ready() -> void:
	rd = RenderingServer.get_rendering_device()
	synth = SampleLibrary.synth(rd)
	var out := ProjectSettings.globalize_path("res://confronto.jpg")
	var only := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--amount="):
			synth.detail_amount = arg.get_slice("=", 1).to_float()
		if arg == "--free-relief":
			synth.lock_relief = false
		if arg.begins_with("--mat="):
			only = arg.get_slice("=", 1)
		if arg.begins_with("--out="):
			out = arg.get_slice("=", 1)
	_build_scene()
	var sheet := Image.create_empty(VIEW.x * 2, VIEW.y * 3, false, Image.FORMAT_RGB8)
	for row in SampleLibrary.NAMES.size():
		if not only.is_empty() and SampleLibrary.NAMES[row] != only:
			continue
		var mat := SampleLibrary.NAMES[row]
		var src := SampleLibrary.source(rd, mat)
		var before := synth.make_target(256, 7)
		SampleLibrary.write_base(synth, mat, before, 0)
		var after := synth.make_target(SIDE, 10)
		var t0 := Time.get_ticks_msec()
		for level in [-3, -2, -1]:
			var pages: int = (SIDE >> (level + 3)) / PageSynth.PAGE
			var skip := pages / 4 if level == -3 else 0  # the camera sees only the middle of the finest level
			for py in range(skip, pages - skip):
				for px in range(skip, pages - skip):
					synth.fill_page(src, level, px, py, after,
							Vector2i(px, py) * PageSynth.PAGE, level + 3)
				rd.texture_get_data(synth._out[0], 0)  # keep each batch short for lavapipe
			print(mat, " level ", level, " pages ", pages * pages, " ", synth.stats)
		SampleLibrary.write_base(synth, mat, after, 3, SampleLibrary.wide_roughness(rd, synth, mat))
		print(mat, " synthesis (CPU Vulkan) ms ", Time.get_ticks_msec() - t0)
		for col in 2:
			_bind(before if col == 0 else after)
			for i in 4:
				await RenderingServer.frame_post_draw
			var shot := get_viewport().get_texture().get_image()
			shot.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(shot, Rect2i(Vector2i.ZERO, VIEW), Vector2i(col, row) * VIEW)
	sheet.save_jpg(out, 0.85)
	print("saved ", out)
	get_tree().quit()


func _bind(t: PageSynth.Target) -> void:
	for pair: Array in [["albedo_tex", t.albedo], ["normal_tex", t.normal], ["surface_tex", t.surface]]:
		var tex := Texture2DRD.new()
		tex.texture_rd_rid = pair[1]
		material.set_shader_parameter(pair[0], tex)


func _build_scene() -> void:
	material = ShaderMaterial.new()
	material.shader = load("res://sample.gdshader")
	var side := 256 * 1.667 / 1000.0  # metres covered by the sample
	var plane := PlaneMesh.new()
	plane.size = Vector2(side, side)
	plane.subdivide_width = 63
	plane.subdivide_depth = 63
	var st := SurfaceTool.new()
	st.create_from(plane, 0)
	var arrays := st.commit_to_arrays()
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	for i in verts.size():  # gentle cylinder, like a log or a sleeve
		verts[i].y = -verts[i].x * verts[i].x * 0.9
	arrays[Mesh.ARRAY_VERTEX] = verts
	var bent := ArrayMesh.new()
	bent.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	st.create_from(bent, 0)
	st.generate_normals()
	st.generate_tangents()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = material
	add_child(mi)

	var cam := Camera3D.new()
	cam.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(19.0)) * 540.0 / 1440.0))
	cam.near = 0.01
	add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 0.26, 0.15), Vector3.ZERO)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.5
	sun.light_color = Color(1.0, 0.93, 0.82)
	add_child(sun)
	# grazing: 17 degrees above the surface, from the upper left
	sun.look_at_from_position(Vector3(-1.0, 0.34, -0.5), Vector3.ZERO)

	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.08, 0.09, 0.11)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.55, 0.65, 0.85)
	env.ambient_light_energy = 0.4
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
