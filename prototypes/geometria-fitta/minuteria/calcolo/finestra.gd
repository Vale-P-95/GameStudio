# PROTOTYPE - NOT FOR PRODUCTION
## The maps of a square of land, all on the graphics card. Minuteria keeps one in front; another may
## be filled a little at a time behind it and then put in its place in a single frame.
## Make, fill and free it from the render thread; read the plain numbers from anywhere.
class_name FinestraMinuta
extends RefCounted

## x, z of texel 0, metres of a texel, texels of a side.
var angolo := Vector2.ZERO
var passo := 0.125
var lato := 0
## Lowest and highest ground (m).
var basso := 0.0
var alto := 0.0
## R32F height, R32F bed on which leaves and grit settle, RGBA8 mask, RGBA8 leaves and grit settled.
var altezza: RID
var letto: RID
var maschera: RID
var deposito: RID
## RGBA8: heaps and beds, for the rules of a land that has them (gioco/letti_piane.glsl).
var mucchi: RID
## RGBA8 with mipmaps: colour of the ground, for a land that has it.
var colore: RID
## The same for materials.
var vista_altezza := Texture2DRD.new()
var vista_mucchi := Texture2DRD.new()
var vista_colore := Texture2DRD.new()
var vista_deposito := Texture2DRD.new()


## Makes the textures. `texel_colore` 0: no colour.
func crea(rd: RenderingDevice, side: int, texel_colore: int, livelli: int) -> void:
	lato = side
	altezza = texture(rd, RenderingDevice.DATA_FORMAT_R32_SFLOAT, side)
	letto = texture(rd, RenderingDevice.DATA_FORMAT_R32_SFLOAT, side)
	maschera = texture(rd, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, side)
	deposito = texture(rd, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, side)
	mucchi = texture(rd, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, side)
	rd.texture_clear(mucchi, Color(0, 0, 0, 0), 0, 1, 0, 1)
	if texel_colore > 0:
		colore = texture(rd, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, texel_colore, livelli)


## Main thread, after `crea`: lets the materials see the textures.
func mostra() -> void:
	vista_altezza.texture_rd_rid = altezza
	vista_mucchi.texture_rd_rid = mucchi
	vista_deposito.texture_rd_rid = deposito
	if colore.is_valid():
		vista_colore.texture_rd_rid = colore


## Main thread: gives everything back.
func libera(rd: RenderingDevice) -> void:
	for one: Texture2DRD in [vista_altezza, vista_mucchi, vista_colore, vista_deposito]:
		one.texture_rd_rid = RID()
	var all: Array[RID] = [altezza, letto, maschera, deposito, mucchi, colore]
	RenderingServer.call_on_render_thread(butta.bind(rd, all))
	altezza = RID()


## Bytes on the card.
func bytes() -> int:
	var sum := lato * lato * 20
	if colore.is_valid():
		var form := RenderingServer.get_rendering_device().texture_get_format(colore)
		sum += int(form.width * form.height * 4 * 1.33)
	return sum


## Frees what is valid. Render thread.
static func butta(rd: RenderingDevice, all: Array[RID]) -> void:
	for rid in all:
		if rid.is_valid():
			rd.free_rid(rid)


## A square texture that shaders may read and write. RGBA8 may also be seen as sRGB: a material that
## asks for `source_color` needs that, and not every driver forgives a format that was not declared.
static func texture(
	rd: RenderingDevice, format: RenderingDevice.DataFormat, side: int, mips := 1, data: Array = []
) -> RID:
	var form := RDTextureFormat.new()
	form.format = format
	form.width = side
	form.height = side
	form.mipmaps = mips
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	)
	if format == RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM:
		form.add_shareable_format(RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM)
		form.add_shareable_format(RenderingDevice.DATA_FORMAT_R8G8B8A8_SRGB)
	return rd.texture_create(form, RDTextureView.new(), data)
