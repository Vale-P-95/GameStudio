## A ploughed field with real ridges: a mesh that follows the ground, split in strips. Each
## strip has a near version with rounded, crumbled ridges and a far one that keeps their rhythm.
class_name FieldRows
extends Node3D

const SHADER := preload("res://assets/art/shaders/storybook_soil.gdshader")
## Distance between two ridges and their height (m).
const ROW := 0.95
const RIDGE := 0.24
## Side of a strip (m) and distance where the far version takes over (m).
const STRIP := 15.0
const NEAR_TO := 70.0
## Grid of the two versions, across and along the ridges (m).
const NEAR_GRID := Vector2(0.4, ROW / 7.0)
const FAR_GRID := Vector2(3.0, ROW / 2.0)
## The field stands this far above the ground, so that the terrain never shows through (m).
const LIFT := 0.05
## Along the border the ridges flatten into a headland, then the soil slips under the grass (m).
const BORDER := 4.2
const SHORE := 1.3
const SUNK := 0.10

var _size := Vector2.ZERO
var _at := Transform3D.IDENTITY
var _height_source: Callable
var _clods := FastNoiseLite.new()


## `size` is the length of the ridges and the width of the field (m), `at` its centre and yaw,
## `colours` the optional crest, furrow and straw colours. `height_at` is Callable(x, z) -> float.
func build(
	size: Vector2,
	at: Transform3D,
	height_at: Callable,
	colours: Dictionary = {},
	patches: Dictionary = {},
	visible_to: float = 900.0
) -> void:
	_size = size
	_at = at.orthonormalized()
	_height_source = height_at
	_clods.seed = hash(at.origin.round())
	_clods.frequency = 0.9
	transform = _at
	var paint := ShaderMaterial.new()
	paint.shader = SHADER
	for key: String in colours:
		paint.set_shader_parameter("%s_color" % key, Color(colours[key]))
	GroundPatches.apply(paint, patches)
	var strips := Vector2i((size / STRIP).ceil())
	for i in strips.x:
		for j in strips.y:
			var share := size / Vector2(strips)
			var box := Rect2(Vector2(i, j) * share - size * 0.5, share)
			_add_strip(box, NEAR_GRID, paint, 0.0, NEAR_TO)
			_add_strip(box, FAR_GRID, paint, NEAR_TO, visible_to)
			LodBounds.share(self, get_children().slice(-2))


## Height of the soil above the ground at a point of the field, and its share of the ridge.
func ridge_at(x: float, z: float) -> Vector2:
	var edge := _edge(x, z)
	var border := smoothstep(SHORE * 0.5, BORDER, edge)
	var wander := _clods.get_noise_2d(x * 0.06, z * 0.02) * 0.22
	var wave := absf(sin((z - _bend(x) + wander) / ROW * PI))
	var share := pow(wave, 0.8)
	var clod := _clods.get_noise_2d(x * 1.6, z * 1.6) * 0.075
	var ridge := (RIDGE * share + clod * (0.4 + share)) * border
	var soil := lerpf(-SUNK, LIFT, smoothstep(0.0, SHORE, edge)) + ridge
	return Vector2(soil, lerpf(0.62, share, border))


## Distance from the ragged border of the field (m), 0 at the border.
func _edge(x: float, z: float) -> float:
	return _inside(x, z) - (_clods.get_noise_2d(x * 0.55, z * 0.55) * 0.5 + 0.5) * 1.3


## Distance from the drawn outline of the field (m), positive inside. A rectangle here.
func _inside(x: float, z: float) -> float:
	return minf(_size.x * 0.5 - absf(x), _size.y * 0.5 - absf(z))


## How far a ridge leaves the straight line at `x` (m).
func _bend(_x: float) -> float:
	return 0.0


func _add_strip(box: Rect2, grid: Vector2, paint: ShaderMaterial, near: float, far: float) -> void:
	var middle := box.get_center()
	var count := Vector2i((box.size / grid).ceil())
	var verts := PackedVector3Array()
	var colors := PackedColorArray()
	var index := PackedInt32Array()
	var center := _ground(middle.x, middle.y)
	for j in count.y + 1:
		for i in count.x + 1:
			var x := box.position.x + box.size.x * i / count.x
			var z := box.position.y + box.size.y * j / count.y
			var soil := ridge_at(x, z)
			var height := _ground(x, z) + soil.x - center
			verts.append(Vector3(x - middle.x, height, z - middle.y))
			var clod := _clods.get_noise_2d(x, z) * 0.5 + 0.5
			colors.append(Color(soil.y, clod, clampf(_edge(x, z) / SHORE, 0.0, 1.0)))
	for j in count.y:
		for i in count.x:
			var a := j * (count.x + 1) + i
			var b := a + count.x + 1
			index.append_array([a, a + 1, b, a + 1, b + 1, b])
	var normals := _normals(verts, count)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, paint)
	var strip := MeshInstance3D.new()
	strip.mesh = mesh
	strip.position = Vector3(middle.x, center - _at.origin.y, middle.y)
	strip.visibility_range_begin = near
	strip.visibility_range_end = far
	strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(strip)


func _ground(x: float, z: float) -> float:
	var spot := _at * Vector3(x, 0.0, z)
	return _height_source.call(spot.x, spot.z)


func _normals(verts: PackedVector3Array, count: Vector2i) -> PackedVector3Array:
	var normals := PackedVector3Array()
	var row := count.x + 1
	for j in count.y + 1:
		for i in row:
			var along := verts[j * row + mini(i + 1, count.x)] - verts[j * row + maxi(i - 1, 0)]
			var across := verts[mini(j + 1, count.y) * row + i] - verts[maxi(j - 1, 0) * row + i]
			normals.append(across.cross(along).normalized())
	return normals
