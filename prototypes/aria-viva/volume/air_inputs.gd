## PROTOTYPE - NOT FOR PRODUCTION
## What fills the air: three blocks of GLSL and the list of resources they declare in set 1.
##
## heavy must define `float heavy_sigma(vec3 p)` (1/m), sun `float sun_through(vec3 p)` (0..1),
## local `vec4 local_air(vec3 p)` (rgb tint, a = 1/m). World space. They are pasted in this order
## and may read the global `float air_cell`: size (m) of the cell being asked about, to drop
## details that would only flicker. Each block writes its own `layout(set = 1, binding = n)`.
class_name AirInputs
extends RefCounted

## GLSL with heavy_sigma.
var heavy := ""
## GLSL with sun_through.
var sun := ""
## GLSL with local_air.
var local := ""
## Resources of set 1 (may be empty).
var uniforms: Array[RDUniform] = []
## Called on the render thread before the air is computed: func(rd: RenderingDevice).
var update := Callable()
