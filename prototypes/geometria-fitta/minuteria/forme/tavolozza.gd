# PROTOTYPE - NOT FOR PRODUCTION
## Colours that the small things share with the ground they lie on. Give the ground material the
## same resource (`applica`) or set here the mean colours of the ground textures of the game.
class_name TavolozzaSuolo
extends Resource

@export var terra := Color(0.52, 0.42, 0.33)
@export var sentiero := Color(0.63, 0.53, 0.43)
@export var sasso_caldo := Color(0.62, 0.54, 0.45)
@export var sasso_freddo := Color(0.58, 0.56, 0.52)
@export var lichene := Color(0.68, 0.70, 0.55)
@export var foglia_ruggine := Color(0.66, 0.43, 0.27)
@export var foglia_ocra := Color(0.78, 0.63, 0.40)
@export var foglia_bruna := Color(0.50, 0.38, 0.29)
@export var foglia_oliva := Color(0.60, 0.59, 0.38)
@export var corteccia_scura := Color(0.44, 0.35, 0.28)
@export var corteccia_chiara := Color(0.70, 0.60, 0.50)
@export var trifoglio := Color(0.36, 0.52, 0.27)
@export var filo := Color(0.52, 0.57, 0.28)


## Sets every colour as a shader parameter with the same name.
func applica(material: ShaderMaterial) -> void:
	for one in get_property_list():
		if one.type == TYPE_COLOR:
			material.set_shader_parameter(StringName(one.name), get(one.name))
