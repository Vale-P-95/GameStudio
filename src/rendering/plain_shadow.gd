## Lets a mesh be seen in full and throw the shadow of its simplest version.
##
## Every light with a shadow draws all the triangles of a mesh again, a lamp six times over: the
## clothes of Wren are 390 thousand, and by the fire of a room, two lanterns, the sun and the open
## sky they became ten million. On the edge of a soft shadow none of those folds is seen.
## The simplest version is one the engine made on import (generate_lods): nothing new to model.
class_name PlainShadow
extends RefCounted

const TWIN := &"PlainShadow"
## How soon the twin falls back on its simpler versions: 1.0 is what the eye would ask for.
const COARSE := 0.04


## Gives `drawn` its twin, once; what is too light to matter keeps throwing its own shadow.
## Returns the mesh that throws the shadow, on `layer` too.
static func give(drawn: MeshInstance3D, layer := 0, worth := 2000) -> MeshInstance3D:
	if drawn.has_node(NodePath(TWIN)):
		return drawn.get_node(NodePath(TWIN))
	if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
		return null
	# A body modelled for the shadow alone is already light: switched off, it would be seen.
	var plain := drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	if plain or drawn.mesh == null or triangles_of(drawn.mesh) < worth:
		drawn.layers |= layer
		return drawn
	var twin := MeshInstance3D.new()
	twin.name = TWIN
	twin.mesh = drawn.mesh
	twin.material_override = drawn.material_override
	for i in drawn.get_surface_override_material_count():
		twin.set_surface_override_material(i, drawn.get_surface_override_material(i))
	twin.layers = drawn.layers | layer
	twin.lod_bias = COARSE
	twin.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	twin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	drawn.add_child(twin)
	var bones := drawn.get_node_or_null(drawn.skeleton)
	if bones is Skeleton3D:
		twin.skin = drawn.skin
		twin.skeleton = twin.get_path_to(bones)
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return twin


static func triangles_of(mesh: Mesh) -> int:
	if not mesh is ArrayMesh:
		return 0
	var points := 0
	for i in mesh.get_surface_count():
		points += maxi(mesh.surface_get_array_index_len(i), 0)
	return points / 3
