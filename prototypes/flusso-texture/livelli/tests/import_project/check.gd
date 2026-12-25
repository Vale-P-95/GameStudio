# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## With `--make`: writes the PNG files, their import settings and the scene.

const IMPORT := """[remap]
importer="texture"
type="CompressedTexture2D"
[deps]
source_file="res://%s"
[params]
compress/mode=%d
compress/high_quality=%s
compress/normal_map=%d
mipmaps/generate=true
detect_3d/compress_to=0
"""
const SCENE := """[gd_scene load_steps=8 format=3]
[ext_resource type="Script" path="res://run_check.gd" id="1"]
[ext_resource type="Script" path="res://holder.gd" id="2"]
[ext_resource type="Texture2D" path="res://colour.png" id="3"]
[ext_resource type="Texture2D" path="res://bump.png" id="4"]
[sub_resource type="QuadMesh" id="5"]
size = Vector2(2, 2)
[sub_resource type="StandardMaterial3D" id="6"]
albedo_texture = ExtResource("3")
normal_enabled = true
normal_texture = ExtResource("4")
[node name="Check" type="Node3D"]
script = ExtResource("1")
[node name="Quad" type="MeshInstance3D" parent="."]
mesh = SubResource("5")
material_override = SubResource("6")
script = ExtResource("2")
strict = ExtResource("3")
[node name="Camera" type="Camera3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1)
[node name="Light" type="DirectionalLight3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 0.5, 0.86, 0, -0.86, 0.5, 0, 0, 0)
"""


func _init() -> void:
	var noise := FastNoiseLite.new()
	noise.frequency = 0.05
	var height := noise.get_seamless_image(1024, 512)
	height.convert(Image.FORMAT_RGB8)
	_save(height, "colour.png", 2, true, 2)
	_save(height, "excluded.png", 2, true, 2)
	_save(height, "lossless.png", 0, false, 2)
	_save(noise.get_seamless_image(600, 300), "odd.png", 2, false, 2)
	height.convert(Image.FORMAT_RGBA8)
	height.bump_map_to_normal_map(4.0)
	_save(height, "bump.png", 2, false, 1)
	# For headless_check.gd.
	height.convert(Image.FORMAT_RGB8)
	DirAccess.make_dir_absolute("res://terrain")
	DirAccess.make_dir_absolute("res://inc")
	for name_of: String in ["decal", "seen", "hidden", "late", "damaged", "terrain/grass"]:
		_save(height, name_of + ".png", 2, false, 2)
	for i: int in 16:
		_save(height, "many%d.png" % i, 2, false, 2)
	_text("inc/outer.gdshaderinc", "#include \"deep/inner.gdshaderinc\"\n")
	DirAccess.make_dir_absolute("res://inc/deep")
	_text("inc/deep/inner.gdshaderinc", "vec4 pick(sampler2D m, vec2 uv) { return texture(m, uv * vec2(textureSize(m, 0)) / 512.0); }\n")
	_text("inc/relative.gdshader", "shader_type spatial;\n#include \"outer.gdshaderinc\"\nuniform sampler2D map;\nvoid fragment() { ALBEDO = pick(map, UV).rgb; }\n")
	var file := FileAccess.open("res://check.tscn", FileAccess.WRITE)
	file.store_string(SCENE)
	quit()


func _text(file_name: String, text: String) -> void:
	FileAccess.open("res://" + file_name, FileAccess.WRITE).store_string(text)


func _save(image: Image, file_name: String, mode: int, high_quality: bool, normal: int) -> void:
	image.save_png("res://" + file_name)
	var file := FileAccess.open("res://%s.import" % file_name, FileAccess.WRITE)
	file.store_string(IMPORT % [file_name, mode, str(high_quality).to_lower(), normal])
