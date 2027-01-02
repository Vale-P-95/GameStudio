@tool
## Import script for the plants on top of the cliff: besides the cut of leaf_import.gd, their fescue
## is made lighter.
extends "res://src/levels/narrows_porto/riva/leaf_import.gd"

const FescueBlades := preload("res://src/levels/narrows_porto/riva/fescue_blades.gd")


func _prepare(mesh: ArrayMesh, title: String) -> ArrayMesh:
	return FescueBlades.lighten(mesh, title)
