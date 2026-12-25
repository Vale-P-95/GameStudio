# PROTOTYPE - NOT FOR PRODUCTION
## The models of the prototype and what their coat is made of. Lengths in metres, hairs per metre:
## the same numbers go to the bake and to the shader.
class_name CoatModels

const LIST := {
	"basajaun":
	{
		"file": "basajaun_LOD1.glb",
		"mesh": 0,
		"hairs": 150.0,
		"reach": 0.45,
		"views": {"full": [Vector3(0, 1.75, 0), 8.0, 35.0, 0.1], "near": [Vector3(0.15, 2.7, 0), 3.6, 60.0, 0.1]},
		"coat": {"height_mean": 0.53},
	},
	"volpe":
	{
		"file": "volpe_nove_code_LOD1.glb",
		"mesh": 0,
		"hairs": 300.0,
		"reach": 0.25,
		"views": {"full": [Vector3(0, 0.75, 0), 3.5, 40.0, 0.15], "near": [Vector3(0, 0.75, 0), 2.6, 130.0, 0.12]},
		"coat": {"height_mean": 0.65},
	},
	"bonnacon":
	{
		"file": "Bonnacon_B.glb",
		"mesh": 0,
		"hairs": 300.0,
		"reach": 0.3,
		"views": {"full": [Vector3(0, 0.95, 0), 5.5, 50.0, 0.12], "near": [Vector3(0, 1.2, 0.8), 2.4, 70.0, 0.12]},
		"coat": {"height_mean": 0.65, "hairs_deep": 3.5},
	},
	"wren":
	{
		"file": "wren_outfit_default.glb",
		"mesh": 0,
		"surface": "M_WrenDefault_Locks_Hair",
		"hairs": 900.0,
		"reach": 0.12,
		"views": {"full": [Vector3(0, 1.35, 0), 1.9, 25.0, 0.05], "near": [Vector3(0, 1.54, 0), 0.75, 130.0, 0.15]},
		"coat": {"height_mean": 0.65, "strands": 0.2, "strand_shift": 0.06, "shine_width": 0.17},
	},
	"ala":
	{
		"file": "",
		"mesh": 0,
		"feathers": true,
		"hairs": 1.0,
		"reach": 0.3,
		"views": {"full": [Vector3(0.36, 1.0, 0), 1.75, 0.0, -0.1]},
		"coat": {"vane": 0.8},
	},
	"tarabuso":
	{
		"file": "marsh_bird.glb",
		"mesh": -2,
		"feathers": true,
		"hairs": 1.0,
		"reach": 0.3,
		"views": {"full": [Vector3(0, 0.0, 0.05), 1.5, 25.0, -0.75]},
		"coat": {"shaft": 0.0},
	},
}


## Vertex arrays of one surface, with tangents, exactly as the demo will draw them.
static func surfaces(file: String) -> Array[Dictionary]:
	if file.is_empty():
		return [TestWing.surface()]
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	state.handle_binary_image_mode = GLTFState.HANDLE_BINARY_IMAGE_MODE_EMBED_AS_UNCOMPRESSED
	var path := ProjectSettings.globalize_path("res://tmp_assets/" + file)
	if document.append_from_file(path, state) != OK:
		push_error("Cannot read " + path)
		return []
	var out: Array[Dictionary] = []
	for node: GLTFNode in state.get_nodes():
		if node.mesh < 0:
			continue
		var mesh: ImporterMesh = (state.get_meshes()[node.mesh] as GLTFMesh).mesh
		for i in mesh.get_surface_count():
			var arrays := mesh.get_surface_arrays(i)
			if arrays[Mesh.ARRAY_TEX_UV] == null:
				# Painted by vertex: any frame will do, but the bake and the shader must share it.
				var flat := PackedVector2Array()
				for point: Vector3 in arrays[Mesh.ARRAY_VERTEX]:
					flat.append(Vector2(point.x, point.z))
				arrays[Mesh.ARRAY_TEX_UV] = flat
			if arrays[Mesh.ARRAY_TANGENT] == null:
				var tool := SurfaceTool.new()
				tool.create_from_arrays(arrays)
				tool.generate_tangents()
				arrays = tool.commit_to_arrays()
			out.append(
				{
					"arrays": arrays,
					"material": mesh.get_surface_material(i),
					"name": mesh.get_surface_material(i).resource_name if mesh.get_surface_material(i) else "",
					"place": node.xform if node.skin < 0 else Transform3D.IDENTITY,
				}
			)
	return out


## The surfaces that carry a coat, by model.
static func has_coat(model: String, surface: Dictionary, index: int) -> bool:
	var spec: Dictionary = LIST[model]
	if int(spec["mesh"]) == -2:
		return true
	if spec.has("surface"):
		return surface["name"] == spec["surface"]
	return index == int(spec["mesh"])
