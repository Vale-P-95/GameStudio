## PROTOTYPE - NOT FOR PRODUCTION
## Turns the shader of an object into one that draws its refined surface. The code of the object
## stays as it is and still works in object space; what changes comes before it: VERTEX, NORMAL,
## UV... are those of the refined vertex, and the matrices those of the object and not of the
## MultiMesh. Works on the code of StandardMaterial3D and ORMMaterial3D too, which the engine gives.
class_name RefinedShader
extends RefCounted

const VERTEX_PART := "res://refine_vertex.gdshaderinc"
## Built-ins that make no sense here: the vertices are not those of the mesh.
const FORBIDDEN := [
	"VERTEX_ID", "INSTANCE_ID", "INSTANCE_CUSTOM", "CUSTOM0", "CUSTOM1", "CUSTOM2", "CUSTOM3",
	"BONE_INDICES", "BONE_WEIGHTS"
]
## What the engine says of the MultiMesh, and what the object needs in its place. `M` stands for
## the matrix of the object, by another name in each function.
const SWAPS := {
	"MODEL_NORMAL_MATRIX": "rf_normal_model(M)",
	"MODEL_MATRIX": "M",
	"NODE_POSITION_WORLD": "M[3].xyz",
	"NODE_POSITION_VIEW": "(VIEW_MATRIX * M[3]).xyz"
}

## The new code, empty when it cannot be done.
var code := ""
## Why it cannot be done.
var refusal := ""
## Both sides, or the inside, can be seen.
var shows_back := false
var uses_colour := false
var uses_second_uv := false


## `source`: shader code as the engine keeps it (no #include left). `height`: path of the file with
## surface_height. `defines`: for tests.
static func from(source: String, height: String, defines := PackedStringArray()) -> RefinedShader:
	var one := RefinedShader.new()
	one._build(_plain(source), height, defines)
	return one


static func _plain(source: String) -> String:
	var remarks := RegEx.create_from_string("(?s)/\\*.*?\\*/|//[^\\n]*")
	return remarks.sub(source, "", true)


func _build(source: String, height: String, defines: PackedStringArray) -> void:
	if not _has(source, "shader_type\\s+spatial"):
		refusal = "non e' uno shader spaziale"
		return
	for word: String in FORBIDDEN:
		if _has(source, "\\b%s\\b" % word):
			refusal = "lo shader legge %s" % word
			return
	if _has(source, "\\b(MODELVIEW_MATRIX|MODELVIEW_NORMAL_MATRIX|POSITION)\\s*(\\[[^\\]]*\\]\\s*)?="):
		refusal = "lo shader decide da se' dove va il vertice (cartelli girevoli, POSITION)"
		return
	if (
		_has(source, "\\bALPHA\\s*[*+-]?=")
		and not _has(source, "\\b(ALPHA_SCISSOR_THRESHOLD|ALPHA_HASH_SCALE)\\s*=")
	):
		refusal = "trasparenza sfumata: l'ordine dei triangoli cambia da un fotogramma all'altro"
		return
	shows_back = not _has(source, "\\bcull_back\\b") and _has(source, "\\bcull_(front|disabled)\\b")
	uses_colour = _has(source, "\\bCOLOR\\b")
	uses_second_uv = _has(source, "\\bUV2\\b")
	# Per-object values become plain ones: the refiner gives a material to every set of values.
	source = RegEx.create_from_string("\\binstance\\s+uniform\\b").sub(source, "uniform", true)
	source = RegEx.create_from_string(",?\\s*\\binstance_index\\s*\\(\\s*\\d+\\s*\\)").sub(source, "", true)
	source = RegEx.create_from_string(":\\s*(=|;)").sub(source, "$1", true)
	if not _has(source, "\\bvoid\\s+vertex\\s*\\("):
		source += "\nvoid vertex() {\n}\n"
	var needs_model := false
	for name: String in ["fragment", "light"]:
		var body := _body(source, name)
		var changed := _swapped(source.substr(body.x, body.y), "rf_object_model(rf_object)")
		if body.y > 0 and changed != source.substr(body.x, body.y):
			needs_model = true
			source = source.substr(0, body.x) + changed + source.substr(body.x + body.y)
	var world := _has(source, "\\bworld_vertex_coords\\b")
	var tangents := _has(source, "\\b(TANGENT|BINORMAL|NORMAL_MAP|ANISOTROPY)\\b")
	var inside := _body(source, "vertex")
	# The new varying has to come before the first function that reads it.
	var start := RegEx.create_from_string("\\bvoid\\s+(vertex|fragment|light)\\s*\\(").search(source).get_start()
	var head := ""
	for word in defines:
		head += "#define %s\n" % word
	head += '#include "%s"\n#include "%s"\n' % [height, VERTEX_PART]
	if needs_model:
		head += "varying flat int rf_object;\n"
	code = (
		source.substr(0, start) + head + source.substr(start, inside.x - start)
		+ _opening(world, tangents, needs_model)
		+ _swapped(source.substr(inside.x), "rf_model", inside.y)
	)


func _opening(world: bool, tangents: bool, needs_model: bool) -> String:
	var text := """
	mat4 rf_model;
	vec3 rf_bary;
	vec3 rf_at;
	vec3 rf_up;
	vec2 rf_uv;
	int rf_id;
	int rf_number;
	rf_refine(VERTEX, MODEL_MATRIX, rf_model, rf_at, rf_up, rf_bary, rf_uv, rf_id, rf_number);
	mat3 rf_turn = rf_normal_model(rf_model);
	MODELVIEW_MATRIX = VIEW_MATRIX * rf_model;
	MODELVIEW_NORMAL_MATRIX = mat3(VIEW_MATRIX) * rf_turn;
	VERTEX = rf_at;
	NORMAL = rf_up;
	UV = rf_uv;
"""
	if tangents:
		text += """	vec3 rf_side;
	vec3 rf_other;
	rf_tangent(rf_id, rf_bary, rf_side, rf_other);
	TANGENT = rf_side;
	BINORMAL = rf_other;
"""
	if uses_colour:
		text += "	COLOR = rf_extra(refine_tri_colours, rf_id, rf_bary, vec4(1.0));\n"
	if uses_second_uv:
		text += "	UV2 = rf_extra(refine_tri_second_uv, rf_id, rf_bary, vec4(0.0)).xy;\n"
	if world:
		text += """	VERTEX = (rf_model * vec4(VERTEX, 1.0)).xyz;
	NORMAL = rf_turn * NORMAL;
"""
		if tangents:
			text += "	TANGENT = rf_turn * TANGENT;\n	BINORMAL = rf_turn * BINORMAL;\n"
	if needs_model:
		text += "	rf_object = rf_number;\n"
	return text


## The built-ins of the MultiMesh changed in the first `length` characters (-1: in all).
static func _swapped(text: String, model: String, length := -1) -> String:
	var rest := "" if length < 0 else text.substr(length)
	var part := text if length < 0 else text.substr(0, length)
	for word: String in SWAPS:
		var by: String = (SWAPS[word] as String).replace("M[", model + "[").replace("(M)", "(%s)" % model)
		if by == "M":
			by = model
		part = RegEx.create_from_string("\\b%s\\b" % word).sub(part, by, true)
	return part + rest


static func _has(source: String, pattern: String) -> bool:
	return RegEx.create_from_string(pattern).search(source) != null


## Where the inside of a function begins and how long it is; length 0 when there is none.
static func _body(source: String, name: String) -> Vector2i:
	var found := RegEx.create_from_string("\\bvoid\\s+%s\\s*\\([^)]*\\)\\s*\\{" % name).search(source)
	if found == null:
		return Vector2i.ZERO
	var depth := 1
	var at := found.get_end()
	while depth > 0 and at < source.length():
		if source[at] == "{":
			depth += 1
		elif source[at] == "}":
			depth -= 1
		at += 1
	return Vector2i(found.get_end(), at - 1 - found.get_end())
