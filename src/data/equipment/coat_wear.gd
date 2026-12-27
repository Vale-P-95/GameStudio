## The wear one land leaves on Wren's clothes: mud, dust, salt, frost or ink.
##
## Purely cosmetic (armi-oggetti-valuta.md section 13: clothes have no stats
## beyond the coat's grade and variant). Laid over any coat as the body
## material's detail layer, so every coat variant combines with every land.
class_name CoatWear
extends Resource

@export var id: StringName
## Land id as in design/mechanics/data/armi-oggetti.json "lands" (Stillmere...).
@export var land: String
@export var display_name: String
@export_multiline var description: String
## Colour of the wear, in the body's UV layout.
@export var albedo: Texture2D
## How much of the wear covers the coat (white = all), same layout.
@export var mask: Texture2D
## The same wear on the unrolled body (second UV of the clothes: angle around the body, height),
## one picture for every outfit. Colour, and in the alpha how much of it covers the cloth.
@export var unrolled: Texture2D
