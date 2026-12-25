## An asset packed by `costruttore/costruisci`: the hierarchy of clusters in storage buffers for the
## compute pass, vertices and triangles in textures for the engine's own materials. One copy of it
## serves any number of placed copies. Loading reads the whole file: do it behind a loading screen.
##
## [codeblock]
## var asset := ClusterAsset.open("res://data/arch.grap")
## if asset != null:
##     geometry.show_asset(asset, places)
## [/codeblock]
class_name ClusterAsset
extends RefCounted

const MAGIC := 0x50415247
const VERSION := 1
const HEAD_BYTES := 80
const NODE_BYTES := 32
const CLUSTER_BYTES := 48
## Texels in a row of the textures; the same number is in cluster_fetch.gdshaderinc.
const ROW := 4096

var node_count := 0
var cluster_count := 0
var vertex_count := 0
var triangle_count := 0
var roots := 0
var depth := 0
var source_triangles := 0
var step := 0.0
var origin := Vector3.ZERO
var size := Vector3.ZERO

## For the compute pass. Read them from the render thread.
var nodes: RID
var clusters: RID
## For the materials.
var places := Texture2DRD.new()
var frames := Texture2DRD.new()
var corners := Texture2DRD.new()

var _textures: Array[RID] = []


## Reads a packed asset; null, with an error in the log, when the file is not one.
static func open(path: String) -> ClusterAsset:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		push_error("ClusterAsset: cannot open %s" % path)
		return null
	var head := file.get_buffer(HEAD_BYTES)
	if (
		head.size() < HEAD_BYTES
		or head.decode_u32(0) != MAGIC
		or head.decode_u32(4) != VERSION
	):
		push_error("ClusterAsset: %s is not a packed asset of version %d" % [path, VERSION])
		return null
	var asset := ClusterAsset.new()
	asset.node_count = head.decode_u32(8)
	asset.cluster_count = head.decode_u32(12)
	asset.vertex_count = head.decode_u32(16)
	asset.triangle_count = head.decode_u32(20)
	asset.roots = head.decode_u32(24)
	asset.depth = head.decode_u32(28)
	asset.source_triangles = head.decode_u32(32)
	asset.step = head.decode_float(40)
	asset.origin = Vector3(head.decode_float(44), head.decode_float(48), head.decode_float(52))
	asset.size = Vector3(head.decode_float(56), head.decode_float(60), head.decode_float(64))
	if file.get_length() != asset.bytes_on_disk():
		push_error("ClusterAsset: %s is cut short" % path)
		return null
	var node_bytes := file.get_buffer(asset.node_count * NODE_BYTES)
	var cluster_bytes := file.get_buffer(asset.cluster_count * CLUSTER_BYTES)
	var place_bytes := _whole_rows(file.get_buffer(asset.vertex_count * 8), 8)
	var frame_bytes := _whole_rows(file.get_buffer(asset.vertex_count * 8), 8)
	var corner_bytes := _whole_rows(file.get_buffer(asset.triangle_count * 4), 4)
	RenderingServer.call_on_render_thread(
		asset._send.bind(node_bytes, cluster_bytes, place_bytes, frame_bytes, corner_bytes)
	)
	RenderingServer.force_sync()
	return asset


## Size of the packed file.
func bytes_on_disk() -> int:
	return (
		HEAD_BYTES
		+ node_count * NODE_BYTES
		+ cluster_count * CLUSTER_BYTES
		+ vertex_count * 16
		+ triangle_count * 4
	)


## Box of the asset in its own space.
func box() -> AABB:
	return AABB(origin, size)


## Hands the textures and the numbers to a material that includes cluster_fetch.gdshaderinc.
func dress(material: ShaderMaterial) -> void:
	material.set_shader_parameter(&"cluster_places", places)
	material.set_shader_parameter(&"cluster_frames", frames)
	material.set_shader_parameter(&"cluster_corners", corners)
	material.set_shader_parameter(&"cluster_origin", origin)
	material.set_shader_parameter(&"cluster_step", step)


func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE:
		return
	var rd := RenderingServer.get_rendering_device()
	if rd == null:
		return
	for texture: Texture2DRD in [places, frames, corners]:
		texture.texture_rd_rid = RID()
	for rid: RID in _textures + [nodes, clusters]:
		if rid.is_valid():
			rd.free_rid(rid)


static func _whole_rows(bytes: PackedByteArray, texel: int) -> PackedByteArray:
	var row := ROW * texel
	bytes.resize(ceili(float(bytes.size()) / row) * row)
	return bytes


func _send(
	node_bytes: PackedByteArray,
	cluster_bytes: PackedByteArray,
	place_bytes: PackedByteArray,
	frame_bytes: PackedByteArray,
	corner_bytes: PackedByteArray
) -> void:
	var rd := RenderingServer.get_rendering_device()
	nodes = rd.storage_buffer_create(node_bytes.size(), node_bytes)
	clusters = rd.storage_buffer_create(cluster_bytes.size(), cluster_bytes)
	places.texture_rd_rid = _texture(rd, place_bytes, RenderingDevice.DATA_FORMAT_R16G16B16A16_UINT, 8)
	frames.texture_rd_rid = _texture(rd, frame_bytes, RenderingDevice.DATA_FORMAT_R16G16B16A16_UINT, 8)
	corners.texture_rd_rid = _texture(rd, corner_bytes, RenderingDevice.DATA_FORMAT_R16G16_UINT, 4)


func _texture(
	rd: RenderingDevice, bytes: PackedByteArray, format: RenderingDevice.DataFormat, texel: int
) -> RID:
	var form := RDTextureFormat.new()
	form.format = format
	form.width = ROW
	form.height = bytes.size() / (ROW * texel)
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	)
	var texture := rd.texture_create(form, RDTextureView.new(), [bytes])
	_textures.append(texture)
	return texture
