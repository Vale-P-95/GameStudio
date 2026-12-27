"""Write the materials of the modular weapon parts and link the imported GLBs to them.

Usage: python link_weapon_materials.py   (from the repository root, after Godot has imported the
GLBs once; import again afterwards)

Every `M_<name>` slot of the GLBs in parts/, regional/ and props/binder_kit/ and props/containers/ becomes
src/resources/weapons/surfaces/<name>.tres, a ShaderMaterial over weapon_part.gdshader and the
shared surfaces. Colours here are sRGB, as a painter picks them. Edit this table, not the .tres."""

import glob
import json
import os
import re
import struct

SURFACES = "assets/art/3d/weapons/surfaces/srf_%s_%s.webp"
MATERIALS = "src/resources/weapons/surfaces"
SHADER = "assets/art/shaders/weapon_part.gdshader"
PARTS = ("assets/art/3d/weapons/parts/*.glb", "assets/art/3d/weapons/regional/*.glb", "assets/art/3d/props/binder_kit/*.glb", "assets/art/3d/props/containers/*.glb")

# name: (surface, tiles per metre (across, along), colour, light, dark, roughness, metallic, extras)
STEEL = {"wear": 0.55, "worn_colour": "f0f1ef", "worn_roughness": 0.22, "grime": 0.5, "contrast": 1.3}
IRON = {"wear": 0.9, "worn_colour": "dcdad6", "worn_roughness": 0.3, "grime": 0.7, "grime_colour": "2a211c", "contrast": 1.3}
WOOD = {"wear": 0.45, "worn_roughness": 0.42, "grime": 0.75, "contrast": 1.25, "relief": 1.2}
HIDE = {"wear": 0.65, "worn_roughness": 0.45, "grime": 0.7, "contrast": 1.2, "relief": 0.9}
CORD = {"wear": 0.35, "worn_roughness": 0.8, "grime": 0.9, "grime_colour": "3a2a1a", "contrast": 1.0, "relief": 0.9}
BRASS = {"wear": 0.8, "worn_colour": "f0cf83", "worn_roughness": 0.2, "grime": 0.9, "grime_colour": "3c3a20", "contrast": 0.9}
TABLE = {
    "steel": ("steel", (2.5, 2.5), "a3a5a6", "cbccca", "787a7c", 0.36, 0.55, STEEL),
    "serpent": ("steel", (2.0, 2.0), "86aaa8", "bcd8d1", "557673", 0.32, 0.5, {**STEEL, "ground_colour": "cfe3e0"}),
    "iron": ("iron", (2.5, 2.5), "7c7a79", "a19e9b", "504d4c", 0.48, 0.45, IRON),
    "lead": ("iron", (4.5, 4.5), "8b8d92", "aeb0b4", "63656b", 0.55, 0.45, {**IRON, "wear": 0.5}),
    "brass": ("iron", (4.0, 4.0), "b88a3e", "d9ae5f", "7d5a26", 0.34, 0.6, BRASS),
    "gold": ("bone", (4.0, 4.0), "d9a93c", "f0cd6a", "a87a22", 0.30, 0.85, {**BRASS, "grime": 0.3}),
    "copper": ("steel", (4.0, 4.0), "b8683f", "dd9468", "7c4129", 0.30, 0.6, {**BRASS, "worn_colour": "f2b48c", "grime_colour": "3f5a4c"}),
    "ash": ("wood", (3.0, 1.1), "a67a4d", "c79c6a", "74502f", 0.60, 0.0, {**WOOD, "worn_colour": "c9a273"}),
    "oak": ("wood", (3.0, 1.1), "835632", "a4744a", "54341d", 0.60, 0.0, {**WOOD, "worn_colour": "b08457"}),
    "linden": ("wood", (3.0, 1.1), "b98e5c", "d6b07d", "8a643c", 0.60, 0.0, {**WOOD, "worn_colour": "dcb98a"}),
    "redwood": ("wood", (3.0, 1.1), "86382c", "a65645", "551f19", 0.55, 0.0, {**WOOD, "worn_colour": "b98a63"}),
    "reed": ("bone", (3.5, 1.25), "b99c5c", "d8c184", "85703c", 0.55, 0.0, {**WOOD, "worn_colour": "dcc890", "contrast": 2.4}),
    "bark": ("wood", (4.5, 2.0), "5d4430", "7d6046", "38281c", 0.90, 0.0, {**WOOD, "worn_colour": "86694c", "contrast": 1.6}),
    "leather": ("leather", (3.0, 3.0), "6b4028", "8d5b3b", "3f2517", 0.60, 0.0, {**HIDE, "worn_colour": "a87a52"}),
    "oxblood": ("leather", (3.0, 3.0), "74261f", "97403a", "451410", 0.55, 0.0, {**HIDE, "worn_colour": "ad6350"}),
    "hide": ("leather", (5.0, 5.0), "4f4632", "706547", "2e291d", 0.75, 0.0, {**HIDE, "worn_colour": "7c7050"}),
    "cord": ("fibre", (15.0, 6.0), "cdb88b", "e8d8b3", "8f7a52", 0.85, 0.0, CORD),
    "waxed": ("fibre", (15.0, 6.0), "a9702f", "cf9a55", "6b431a", 0.48, 0.0, CORD),
    "hemp": ("fibre", (12.0, 5.0), "a98d5d", "cbb184", "715b38", 0.90, 0.0, CORD),
    "tarred": ("fibre", (12.0, 5.0), "2f2722", "4d4139", "17120f", 0.40, 0.0, {**CORD, "worn_colour": "6a594b", "grime_colour": "0d0a08"}),
    "sinew": ("fibre", (15.0, 6.0), "c79f6d", "e6c89c", "8a6640", 0.42, 0.0, CORD),
    "silk": ("fibre", (20.0, 6.0), "b56a22", "dd9a48", "733c10", 0.45, 0.0, {**CORD, "grime": 0.6}),
    "bone": ("bone", (3.5, 2.0), "ddcfaf", "f0e6cd", "b39d74", 0.50, 0.0, {**WOOD, "worn_colour": "f4ecd8", "grime": 0.85, "grime_colour": "5a4426"}),
    "tooth": ("bone", (6.0, 4.0), "e6dcc2", "f6f0de", "bba982", 0.28, 0.0, {**WOOD, "worn_colour": "fbf7ea", "grime": 0.9, "grime_colour": "5c4024"}),
    "horn": ("bone", (4.0, 2.5), "5b4632", "8d7350", "2f231a", 0.32, 0.0, {**WOOD, "worn_colour": "b89a6c", "contrast": 2.0}),
    "spine": ("bone", (5.0, 3.0), "8c8a56", "c2bd84", "4d4f2e", 0.38, 0.0, {**WOOD, "worn_colour": "ded7a6", "contrast": 2.0}),
    "scale": ("bone", (4.5, 3.0), "3f6f68", "77aa99", "1f403f", 0.22, 0.25, {**WOOD, "worn_colour": "a9cfb8", "contrast": 2.0}),
    "stone": ("stone", (4.5, 4.5), "7f7c76", "a5a29b", "545250", 0.75, 0.0, {"wear": 0.35, "worn_colour": "aaa79f", "grime": 0.6, "contrast": 1.4}),
    "slate": ("stone", (6.0, 6.0), "4b5058", "6d737c", "2d3036", 0.62, 0.0, {"wear": 0.7, "worn_colour": "8c929b", "grime": 0.6, "contrast": 1.2}),
    "clay": ("stone", (5.5, 5.5), "a75f41", "c98260", "713a27", 0.82, 0.0, {"wear": 0.4, "worn_colour": "d69876", "grime": 0.75, "contrast": 1.1}),
    "celadon": ("stone", (4.0, 4.0), "7fa58f", "a7c6b0", "55796a", 0.16, 0.0, {"wear": 0.6, "worn_colour": "c3a27c", "worn_roughness": 0.6, "grime": 0.5, "contrast": 0.5, "relief": 0.1}),
    "water": ("bone", (3.0, 3.0), "2f5d63", "5e979a", "173a40", 0.06, 0.0, {"wear": 0.0, "grime": 0.1, "contrast": 0.4, "relief": 0.15}),
    "feather": ("bone", (15.0, 15.0), "e4e0d6", "f6f3ec", "b9b2a4", 0.80, 0.0, {"wear": 0.0, "grime": 0.45, "contrast": 1.4, "relief": 0.6}),
    "greyfeather": ("bone", (15.0, 15.0), "7d8794", "a3adb8", "4c5562", 0.75, 0.0, {"wear": 0.0, "grime": 0.45, "contrast": 1.6, "relief": 0.6}),
    "glue": ("bone", (3.0, 1.5), "6b431c", "94632c", "42270c", 0.16, 0.0, {"wear": 0.3, "worn_colour": "d8a862", "grime": 0.6, "relief": 0.3, "inner_colour": "7a3d0c", "inner_energy": 0.10}),
    "wax": ("bone", (4.5, 4.5), "d9a441", "f1cd7c", "a87423", 0.36, 0.0, {"wear": 0.4, "worn_colour": "f6dc9c", "grime": 0.6, "relief": 0.4, "inner_colour": "a8640f", "inner_energy": 0.14}),
    "resin": ("bone", (3.5, 3.5), "b8611a", "e39a3c", "6e3208", 0.10, 0.0, {"wear": 0.3, "worn_colour": "f3b75c", "grime": 0.4, "relief": 0.2, "inner_colour": "c4560a", "inner_energy": 0.35}),
    "pitch": ("stone", (3.0, 3.0), "1b1815", "2f2a26", "0c0a09", 0.16, 0.0, {"wear": 0.3, "worn_colour": "4b433b", "grime": 0.3, "contrast": 0.6, "relief": 0.2, "grime_colour": "060505"}),
    "trace_cedar": ("bone", (10.0, 10.0), "6fae5c", "a5dc8b", "3f7434", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "5fae48", "inner_energy": 0.9}),
    "trace_plains": ("bone", (10.0, 10.0), "e0b64a", "f7dc8e", "a87c22", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "d99a22", "inner_energy": 0.9}),
    "trace_vales": ("bone", (10.0, 10.0), "c86a4a", "eb9b7c", "8a3b24", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "c84a22", "inner_energy": 0.9}),
    "trace_narrows": ("bone", (10.0, 10.0), "8f6fc4", "bba0e8", "583f86", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "7345c0", "inner_energy": 0.9}),
    "trace_floe": ("bone", (10.0, 10.0), "7cc4dc", "b8e6f4", "3f8aa6", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "3aa6cc", "inner_energy": 0.9}),
    # Plates 49-81: the finishes of three lands, over the Material Maker surfaces.
    "tarwood": ("driftwood", (2.0, 0.8), "3b2c22", "5e4735", "1a120d", 0.62, 0.0, {**WOOD, "worn_colour": "7a5f45", "grime_colour": "0f0a07"}),
    "valewood": ("wood", (3.0, 1.1), "5a3a26", "7d5538", "331f14", 0.50, 0.0, {**WOOD, "worn_colour": "9a7450"}),
    "driftwood": ("driftwood", (2.0, 0.8), "8f8b84", "bdb8ae", "575350", 0.80, 0.0, {**WOOD, "worn_colour": "cfcabf", "contrast": 1.5}),
    "palewood": ("driftwood", (2.0, 0.8), "b9ad97", "dbd2bf", "7f7462", 0.75, 0.0, {**WOOD, "worn_colour": "e2dac8"}),
    "marshiron": ("rust", (3.0, 3.0), "5c4a3f", "8d5f42", "2c2522", 0.68, 0.35, {**IRON, "worn_colour": "a39b92", "wear": 0.7, "relief": 1.1}),
    "marshsteel": ("rust", (2.0, 2.0), "72706a", "96897a", "42382f", 0.46, 0.5, {**STEEL, "worn_colour": "d9d8d2", "relief": 0.45, "grime_colour": "33251a"}),
    "slatesteel": ("steel", (2.5, 2.5), "7d8b98", "aebac4", "4d5965", 0.32, 0.6, {**STEEL, "worn_colour": "e8eef2"}),
    "bronze": ("bronze", (3.5, 3.5), "a5763a", "d6a45c", "5f4322", 0.36, 0.65, {**BRASS, "grime_colour": "2f4a40"}),
    "floeiron": ("iron", (2.5, 2.5), "56626e", "8292a0", "2f3841", 0.44, 0.5, {**IRON, "worn_colour": "cfdde6", "grime_colour": "1c242c"}),
    "floesteel": ("steel", (2.0, 2.0), "7f9cb0", "b9d2e0", "4c6679", 0.28, 0.6, {**STEEL, "worn_colour": "eef7fb", "grime_colour": "263846"}),
    "ochrecord": ("fibre", (15.0, 6.0), "a98440", "cfab66", "6a4f22", 0.70, 0.0, CORD),
    "barkcord": ("fibre", (12.0, 5.0), "4a3626", "6e5239", "271b12", 0.75, 0.0, {**CORD, "worn_colour": "836549", "grime_colour": "140d08"}),
    "hidecord": ("leather", (8.0, 8.0), "5e3f2a", "855d40", "36231a", 0.62, 0.0, {**HIDE, "worn_colour": "a07a56"}),
    "palerope": ("fibre", (12.0, 5.0), "b8ad96", "d8d0bd", "7d7460", 0.88, 0.0, CORD),
    "reedcloth": ("cloth", (7.0, 7.0), "7d7a3f", "a5a05c", "4b4a24", 0.88, 0.0, {**CORD, "worn_colour": "b8b27a"}),
    "mossrag": ("cloth", (7.0, 7.0), "5b6134", "858a55", "33381f", 0.90, 0.0, {**CORD, "worn_colour": "94a066"}),
    "navycloth": ("cloth", (7.0, 7.0), "2b3b57", "4d6080", "172135", 0.85, 0.0, {**CORD, "worn_colour": "6d809c", "grime_colour": "0d1420"}),
    "jadecloth": ("cloth", (7.0, 7.0), "2f6b5c", "559482", "193f36", 0.80, 0.0, {**CORD, "worn_colour": "7db3a2", "grime_colour": "0e241f"}),
    "tealrag": ("cloth", (7.0, 7.0), "2f6671", "5c96a0", "1a3e47", 0.88, 0.0, {**CORD, "worn_colour": "82b0b8", "grime_colour": "10242a"}),
    "jadesilk": ("fibre", (20.0, 6.0), "2e8069", "5cb398", "184b3d", 0.42, 0.0, {**CORD, "grime": 0.6, "grime_colour": "0e2c24"}),
    "redsilk": ("fibre", (20.0, 6.0), "a92a1f", "d85a46", "661410", 0.42, 0.0, {**CORD, "grime": 0.6, "grime_colour": "3a0b08"}),
    "vermilion": ("lacquer", (3.0, 3.0), "a5281c", "c9452f", "6b1510", 0.24, 0.0, {"wear": 0.7, "worn_colour": "4a2a1c", "worn_roughness": 0.6, "grime": 0.6, "grime_colour": "2e0a07", "contrast": 1.0, "relief": 0.7}),
    "marshscale": ("slate", (5.0, 5.0), "4b5634", "76804f", "272e1b", 0.36, 0.1, {**WOOD, "worn_colour": "a3a878"}),
    "mudscale": ("slate", (5.0, 5.0), "6b5330", "987a4a", "3a2c19", 0.40, 0.1, {**WOOD, "worn_colour": "b99a68"}),
    "navyscale": ("slate", (5.0, 5.0), "2a4163", "4f6d94", "15233a", 0.28, 0.2, {**WOOD, "worn_colour": "8aa3c0", "grime_colour": "0c1422"}),
    "jadescale": ("slate", (5.0, 5.0), "2f7565", "5fae98", "184338", 0.26, 0.2, {**WOOD, "worn_colour": "9ad0be", "grime_colour": "0c2620"}),
    "icescale": ("slate", (5.0, 5.0), "7aa9c0", "b5d9e6", "456f87", 0.20, 0.25, {**WOOD, "worn_colour": "e4f4fa", "grime_colour": "1f3a4a"}),
    "auroscale": ("slate", (5.0, 5.0), "8a86bd", "bcb9e2", "545088", 0.20, 0.25, {**WOOD, "worn_colour": "e2e0f6", "grime_colour": "26244a"}),
    "oldbone": ("bone", (3.5, 2.0), "c4b9a2", "e2dac7", "8d8069", 0.58, 0.0, {**WOOD, "worn_colour": "eee7d7", "grime": 0.95, "grime_colour": "43382a"}),
    "greyfur": ("fur", (8.0, 8.0), "8b8d90", "c5c7c8", "4b4d51", 0.92, 0.0, {"wear": 0.0, "grime": 0.7, "grime_colour": "2c2e32", "contrast": 1.4, "relief": 0.8}),
    "navyfur": ("fur", (8.0, 8.0), "39465c", "68778f", "1c2433", 0.92, 0.0, {"wear": 0.0, "grime": 0.7, "grime_colour": "111723", "contrast": 1.4, "relief": 0.8}),
    "ice": ("ice", (8.0, 8.0), "6fb6d8", "c4e9f6", "3479a2", 0.08, 0.0, {"wear": 0.5, "worn_colour": "f0fbff", "worn_roughness": 0.15, "grime": 0.3, "grime_colour": "1d5478", "contrast": 1.1, "relief": 0.5, "inner_colour": "2f8fc0", "inner_energy": 0.25}),
    "icestone": ("ice", (5.0, 5.0), "5f7f96", "9dbccd", "34495c", 0.30, 0.0, {"wear": 0.6, "worn_colour": "d8edf6", "grime": 0.5, "grime_colour": "1c2c3a", "contrast": 1.3, "relief": 0.9}),
    "rustcap": ("rust", (3.0, 3.0), "7a4630", "a8683f", "3e241a", 0.72, 0.25, {**IRON, "worn_colour": "b8927a", "wear": 0.6}),
    "marshbronze": ("bronze", (3.5, 3.5), "6f6438", "9d8d52", "3b3820", 0.46, 0.55, {**BRASS, "worn_colour": "cdb878", "grime_colour": "2c3a24"}),
    "blackwood": ("lacquer", (3.0, 1.2), "26211f", "473d38", "100d0c", 0.34, 0.0, {**WOOD, "worn_colour": "6e5545", "grime_colour": "0b0908"}),
    "navyhide": ("leather", (5.0, 5.0), "34435c", "586a86", "1b2436", 0.70, 0.0, {**HIDE, "worn_colour": "8391a6", "grime_colour": "10161f"}),
    "shell": ("bone", (8.0, 8.0), "d9b99a", "f3e2cc", "a87a5c", 0.34, 0.0, {**WOOD, "worn_colour": "fbf3e6", "grime_colour": "6b4632"}),
    "redfeather": ("bone", (15.0, 15.0), "a8362a", "d3604c", "66190f", 0.78, 0.0, {"wear": 0.0, "grime": 0.45, "contrast": 1.4, "relief": 0.6}),
    # Plates 80-81: the two one-off weapons.
    "sailteal": ("cloth", (7.0, 7.0), "1f7f80", "4fb0aa", "0f4a4f", 0.85, 0.0, {**CORD, "worn_colour": "86cfc4"}),
    "coral": ("bone", (9.0, 9.0), "e06a4a", "f59a78", "a33f28", 0.55, 0.0, {"wear": 0.5, "worn_colour": "ffc4a8", "grime": 0.4, "grime_colour": "7a2c1c"}),
    "coralcloth": ("cloth", (8.0, 8.0), "dd6348", "f3937a", "9a3826", 0.88, 0.0, {**CORD, "worn_colour": "ffb9a4"}),
    "barnacle": ("stone", (12.0, 12.0), "cfc8b4", "efeada", "8d8874", 0.85, 0.0, {"wear": 0.5, "worn_colour": "fbf7ea", "grime": 0.8, "grime_colour": "5f6b5a"}),
    "wardsteel": ("steel", (2.2, 2.2), "2c3b34", "566a5e", "141d19", 0.34, 0.45, {**STEEL, "worn_colour": "c2a254", "ground_colour": "61776b", "ground_roughness": 0.3}),
    "wardscale": ("slate", (4.0, 4.0), "26352f", "4a6056", "111a16", 0.40, 0.25, {**WOOD, "worn_colour": "a98f4c", "grime_colour": "0b110e"}),
    "wardbone": ("bone", (6.0, 4.0), "2b3a31", "566b58", "121a15", 0.42, 0.1, {**WOOD, "worn_colour": "9f9556", "grime_colour": "0b110d"}),
    "wardstone": ("slate", (3.0, 3.0), "2f3b35", "586a60", "161d19", 0.55, 0.0, {**WOOD, "worn_colour": "a99a62", "grime_colour": "0d130f"}),
    "greenhide": ("leather", (5.0, 5.0), "303a2a", "505f45", "171d14", 0.65, 0.0, {**HIDE, "worn_colour": "6f7d5c", "grime_colour": "0c100a"}),
    "redcord": ("fibre", (15.0, 6.0), "9c3f22", "cf6c42", "5c1f10", 0.55, 0.0, CORD),
    "greenfeather": ("bone", (15.0, 15.0), "36493a", "5d7a58", "1a251c", 0.60, 0.0, {"wear": 0.0, "grime": 0.35, "contrast": 1.5, "relief": 0.6}),
    "gilttip": ("bone", (15.0, 15.0), "b08a35", "ddb95f", "6f5218", 0.65, 0.0, {"wear": 0.0, "grime": 0.4, "contrast": 1.4, "relief": 0.6}),
    # The prizes of the four caches (land_uniques.py): cedar, plough iron, boat timber, brass.
    "cedarburl": ("wood", (3.0, 1.1), "74301c", "a4502f", "3a130b", 0.55, 0.0, {**WOOD, "worn_colour": "b0643f", "grime_colour": "1e0a06", "contrast": 1.5, "wear": 0.3}),
    "cedarhaft": ("wood", (3.0, 1.1), "713d22", "935934", "44210f", 0.50, 0.0, {**WOOD, "worn_colour": "a87048", "grime_colour": "2a130a"}),
    "mosscord": ("fibre", (12.0, 5.0), "263a28", "42583c", "121f16", 0.72, 0.0, {**CORD, "worn_colour": "4a5d42", "grime_colour": "0b120c"}),
    "thornwood": ("driftwood", (2.0, 0.8), "85755f", "a8987f", "4c4032", 0.80, 0.0, {**WOOD, "worn_colour": "b5a68c", "contrast": 1.4}),
    "campiron": ("iron", (3.0, 3.0), "4f4a45", "7a746d", "2b2725", 0.50, 0.40, {**IRON, "worn_colour": "948e86", "contrast": 0.55, "ground_colour": "99958d"}),
    "fieldiron": ("rust", (3.0, 3.0), "4a3a30", "7a4f30", "261d19", 0.66, 0.35, {**IRON, "worn_colour": "97806a", "wear": 0.6, "grime_colour": "80512a", "relief": 1.3, "contrast": 1.2}),
    "patina": ("bronze", (4.0, 4.0), "37705d", "588f79", "1f463b", 0.62, 0.25, {**BRASS, "worn_colour": "b87448", "wear": 0.55, "grime_colour": "17352c"}),
    "greenbronze": ("bronze", (3.5, 3.5), "585f47", "8a8259", "333f31", 0.46, 0.45, {**BRASS, "worn_colour": "a97a45", "wear": 0.5, "grime_colour": "1f4438", "contrast": 1.3}),
    "saltoak": ("driftwood", (2.0, 0.8), "71604f", "a09280", "42342a", 0.74, 0.0, {**WOOD, "worn_colour": "b9ab96", "contrast": 1.5, "grime_colour": "20170f"}),
    "oarpaint": ("lacquer", (3.0, 1.2), "2a6f6c", "468a82", "184a4a", 0.52, 0.0, {"wear": 0.5, "worn_colour": "8a7f6d", "worn_roughness": 0.75, "grime": 0.6, "grime_colour": "0f3536", "contrast": 0.6, "relief": 0.6}),
    "oarstripe": ("lacquer", (3.0, 1.2), "8fc0b0", "aed3c4", "639589", 0.52, 0.0, {"wear": 0.5, "worn_colour": "8a7f6d", "worn_roughness": 0.75, "grime": 0.6, "grime_colour": "3b6660", "contrast": 0.5, "relief": 0.6}),
    "sailcloth": ("cloth", (7.0, 7.0), "b3a486", "d0c3a6", "7d7058", 0.90, 0.0, {**CORD, "worn_colour": "ddd2b8"}),
    "coralcord": ("fibre", (15.0, 6.0), "d6533a", "ee8063", "962f20", 0.70, 0.0, {**CORD, "worn_colour": "f6a58c", "grime_colour": "5a1a10"}),
    "moonfloat": ("bone", (3.5, 2.0), "d6e0dc", "f2f7f4", "a3b3b0", 0.40, 0.0, {**WOOD, "worn_colour": "ffffff", "grime": 0.5, "inner_colour": "a9c8d6", "inner_energy": 0.18}),
    "nightleather": ("leather", (4.0, 4.0), "1d2649", "323f6b", "0f152e", 0.55, 0.0, {**HIDE, "worn_colour": "4f5c88", "grime_colour": "0a0e22"}),
    "whetted": ("steel", (2.0, 5.0), "a9a7a1", "d6d3cb", "77736c", 0.28, 0.6, {**STEEL, "wear": 0.3, "contrast": 1.6, "relief": 0.6}),
    "strawcord": ("fibre", (12.0, 5.0), "a97e38", "cda458", "6e4f20", 0.85, 0.0, {**CORD, "worn_colour": "d6b26a"}),
    "rein": ("leather", (4.0, 4.0), "70401f", "935c31", "452510", 0.55, 0.0, {**HIDE, "worn_colour": "a8713f", "grime_colour": "2a1509"}),
    "oldbrass": ("iron", (4.0, 4.0), "94682f", "b88a48", "61431d", 0.42, 0.55, {**BRASS, "wear": 0.55, "worn_colour": "d3a860", "grime_colour": "33291a"}),
    # Plates 76-79: field kit and workshop.
    "greenwood": ("lacquer", (3.0, 1.2), "2f3a2a", "4e5c42", "171d14", 0.55, 0.0, {**WOOD, "worn_colour": "6b5a40", "grime_colour": "0e120c"}),
    "saddle": ("leather", (4.0, 4.0), "9a5a2c", "c27f47", "633415", 0.52, 0.0, {**HIDE, "worn_colour": "d39a62", "grime_colour": "3a1e0c"}),
    "canvas": ("cloth", (7.0, 7.0), "8e8458", "b3a97c", "5d5638", 0.90, 0.0, {**CORD, "worn_colour": "c4bb92"}),
    "linen": ("cloth", (9.0, 9.0), "d8c8a0", "efe3c4", "a5926a", 0.90, 0.0, {**CORD, "worn_colour": "f4ead0"}),
    "plumcloth": ("cloth", (9.0, 9.0), "6d4a4a", "916a67", "452c2e", 0.88, 0.0, {**CORD, "worn_colour": "a98581"}),
    "parchment": ("bone", (5.0, 5.0), "d9c08d", "efdcb2", "a8895a", 0.85, 0.0, {"wear": 0.3, "worn_colour": "f3e5c3", "grime": 0.6, "grime_colour": "6b4c28", "relief": 0.5}),
    "greenreed": ("bone", (3.5, 1.25), "6d8a45", "9db56a", "42582a", 0.60, 0.0, {**WOOD, "worn_colour": "b4c786", "contrast": 2.0}),
"liquid": ("bone", (2.0, 2.0), "7d8a2e", "a9b552", "4b5418", 0.25, 0.0, {"wear": 0.0, "grime": 0.0, "contrast": 0.8, "relief": 0.1, "inner_colour": "6f7c1e", "inner_energy": 0.20}),
    "castiron": ("iron", (3.0, 3.0), "4d4c4e", "77767a", "2a292b", 0.50, 0.40, {**IRON, "worn_colour": "8f8e91", "contrast": 0.55, "ground_colour": "96959a"}),
    "limewood": ("wood", (3.0, 1.1), "dcc394", "eedcb6", "b08f5c", 0.62, 0.0, {**WOOD, "worn_colour": "f2e4c4", "grime_colour": "7a5c34"}),
    "goldthread": ("fibre", (20.0, 6.0), "c08a24", "e8bd58", "7d5610", 0.42, 0.0, {**CORD, "grime": 0.5}),
    "heronfeather": ("bone", (15.0, 15.0), "9a9b99", "c6c6c0", "5f6163", 0.75, 0.0, {"wear": 0.0, "grime": 0.35, "contrast": 1.6, "relief": 0.6}),
    "darkfeather": ("bone", (15.0, 15.0), "3b3d42", "5d6067", "1e1f23", 0.70, 0.0, {"wear": 0.0, "grime": 0.4, "contrast": 1.4, "relief": 0.6}),
    "rawclay": ("stone", (7.0, 7.0), "8f6241", "b58560", "5d3b25", 0.92, 0.0, {"wear": 0.4, "worn_colour": "c79a74", "grime": 0.9, "grime_colour": "3c2416", "contrast": 1.3}),
    # The sod round the pit: tuned on the earth and the grass of the plain, as the level lights them.
    "plainsoil": ("stone", (3.0, 3.0), "c67f42", "dd9d5a", "8f5a2c", 0.95, 0.0, {"wear": 0.0, "grime": 0.0, "contrast": 1.0, "relief": 0.8}),
    "plainstraw": ("fibre", (12.0, 5.0), "e8ae4c", "f8d47c", "b27e34", 0.90, 0.0, {**CORD, "worn_colour": "f8d47c", "wear": 0.2, "grime": 0.0}),
    "flame": ("bone", (3.0, 3.0), "ffab3c", "ffd27a", "f27a18", 0.60, 0.0, {"wear": 0.0, "grime": 0.0, "relief": 0.0, "inner_colour": "ff8a1e", "inner_energy": 1.1}),
    "ember": ("stone", (6.0, 6.0), "a83a12", "f08a2c", "4a1608", 0.85, 0.0, {"wear": 0.4, "worn_colour": "ffb04a", "grime": 0.6, "grime_colour": "1a0b06", "contrast": 1.6, "inner_colour": "e0480c", "inner_energy": 1.4}),
    "reddust": ("stone", (9.0, 9.0), "b3261c", "d64a38", "7a130d", 0.95, 0.0, {"wear": 0.0, "grime": 0.4, "grime_colour": "4a0a07"}),
    "golddust": ("stone", (9.0, 9.0), "d19a24", "ecc053", "94680f", 0.95, 0.0, {"wear": 0.0, "grime": 0.4, "grime_colour": "5a3c08"}),
    "jade": ("ice", (6.0, 6.0), "3f8f76", "7cc3aa", "235a49", 0.18, 0.0, {"wear": 0.4, "worn_colour": "b6e2d0", "grime": 0.4, "contrast": 0.7, "relief": 0.3}),
    "mossreed": ("bone", (3.5, 1.25), "75773c", "a3a45e", "474a22", 0.60, 0.0, {**WOOD, "worn_colour": "bcbb80", "contrast": 2.2}),
    "seareed": ("bone", (3.5, 1.25), "9b9a8c", "c6c5b7", "656558", 0.65, 0.0, {**WOOD, "worn_colour": "dddccf", "contrast": 2.2}),
}


# Slots that need real transparency use a plain material: base colour, alpha, roughness.
CLEAR = {"glass": ("c9d3b0", 0.30, 0.06), "clearice": ("a9d6ee", 0.42, 0.08)}


def colour(text):
    r, g, b = (int(text[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return "Color(%.4f, %.4f, %.4f, 1)" % (r, g, b)


def value(key, v):
    if key.endswith("colour"):
        return colour(v)
    if isinstance(v, tuple):
        return "Vector2(%s, %s)" % v
    return repr(v)


def write_material(name):
    surface, tiles, base, light, dark, rough, metal, extra = TABLE[name]
    params = {
        "tiles": tiles, "colour": base, "light_colour": light, "dark_colour": dark,
        "roughness": rough, "metallic": metal, **extra,
    }
    lines = ['[gd_resource type="ShaderMaterial" format=3]', ""]
    lines.append('[ext_resource type="Shader" path="res://%s" id="1"]' % SHADER)
    for i, kind in ((2, "detail"), (3, "normal")):
        lines.append('[ext_resource type="Texture2D" path="res://%s" id="%d"]' % (SURFACES % (surface, kind), i))
    lines += ["", "[resource]", 'resource_name = "%s"' % name, "render_priority = 0", 'shader = ExtResource("1")']
    lines.append('shader_parameter/detail_map = ExtResource("2")')
    lines.append('shader_parameter/relief_map = ExtResource("3")')
    lines += ["shader_parameter/%s = %s" % (k, value(k, v)) for k, v in sorted(params.items())]
    with open(os.path.join(MATERIALS, name + ".tres"), "w") as f:
        f.write("\n".join(lines) + "\n")


def write_clear(name):
    base, alpha, rough = CLEAR[name]
    lines = ['[gd_resource type="StandardMaterial3D" format=3]', "", "[resource]", 'resource_name = "%s"' % name]
    lines += ["transparency = 1", "albedo_color = %s" % colour(base).replace(", 1)", ", %s)" % alpha)]
    lines += ["metallic_specular = 0.7", "roughness = %s" % rough, "rim_enabled = true", "rim = 0.6", "rim_tint = 0.3"]
    with open(os.path.join(MATERIALS, name + ".tres"), "w") as f:
        f.write("\n".join(lines) + "\n")


def slots(path):
    with open(path, "rb") as f:
        data = f.read()
    size = struct.unpack("<I", data[12:16])[0]
    return [m["name"] for m in json.loads(data[20 : 20 + size]).get("materials", [])]


def link(path):
    """Point each material slot of the import to its .tres."""
    use = {
        slot: {
            "use_external/enabled": True,
            "use_external/fallback_path": "res://%s/%s.tres" % (MATERIALS, slot[2:]),
            "use_external/path": "res://%s/%s.tres" % (MATERIALS, slot[2:]),
        }
        for slot in slots(path)
        if slot[2:] in TABLE or slot[2:] in CLEAR
    }
    with open(path + ".import") as f:
        text = f.read()
    block = "_subresources=" + json.dumps({"materials": use}, indent=0)
    text = re.sub(r"_subresources=\{.*?\n?\}(?=\n[a-z]|\s*$)", lambda _: block, text, count=1, flags=re.S)
    text = text.replace("meshes/ensure_tangents=false", "meshes/ensure_tangents=true")
    with open(path + ".import", "w") as f:
        f.write(text)
    missing = [s for s in slots(path) if s[2:] not in TABLE and s[2:] not in CLEAR]
    if missing:
        print("NO MATERIAL", path, missing)


if __name__ == "__main__":
    os.makedirs(MATERIALS, exist_ok=True)
    for material in TABLE:
        write_material(material)
    for material in CLEAR:
        write_clear(material)
    for glb in sorted(path for folder in PARTS for path in glob.glob(folder)):
        link(glb)
    print("MATERIALS", len(TABLE))
