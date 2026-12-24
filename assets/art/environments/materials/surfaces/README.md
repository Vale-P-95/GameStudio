# Superfici condivise (4K) per tutte le terre

Materiali ripetibili per oggetti, strutture e pietre. **Prima di dipingere un materiale nuovo, cercalo qui.**
File: `surface_<nome>_albedo.png` e `surface_<nome>_normal.png` (+Y, stile Blender). Le varianti di
colore sono `surface_<nome>_<variante>_albedo.jpg` e usano la stessa normale.
"Misura" è quanti metri copre un tile: usala per la scala UV.

## Dalle tavole 49-207 (23 dicembre)

| Nome | Misura | Varianti | Rugosità | Metallico | Per |
| --- | --- | --- | --- | --- | --- |
| `wood_salt` | 4 m | `argento`, `scuro`, `muschio` | 1,0 | 0 | assi e travi consumate, porti, palafitte |
| `rope` | 1 m | `catrame`, `palude` | 1,0 | 0 | legature, impugnature, funi |
| `leather` | 1 m | `scuro`, `blu`, `verde` | 0,85 | 0 | zaini, cinghie, impugnature, selle |
| `iron_worn` | 0,5 m | `ruggine`, `nero` | 0,7 | 1 | armi, attrezzi, cerchi, ancore |
| `bronze` | 1 m | `verderame`, `scuro` | 0,65 | 1 | gong, campane, lanterne, borchie |
| `paint_peeled` | 2 m | `acqua`, `rosso`, `blu` (base crema) | 0,95 | 0 | legno dipinto scrostato |
| `canvas_patched` | 2 m | `acqua`, `corallo`, `blu`, `verde`, `ruggine` | 1,0 | 0 | tende, sacchi, vele |
| `rush_weave` | 1,2 m | `secco`, `scuro` | 1,0 | 0 | ceste, stuoie, zaini |
| `rock_sea` | 2 m | | 0,85 | 0 | scogli dei Narrows |
| `rock_mountain` | 6 m | `neve`, `calda` | 1,0 | 0 | rocce di montagna |
| `rock_sandstone` | 6 m | `chiara` | 1,0 | 0 | rocce delle pianure |
| `stone_city` | 6 m | `caldo`, `muschio` | 1,0 | 0 | muri della città |
| `ice_glacier` | 3 m | `neve`, `profondo` | 0,35 | 0 | ghiaccio di Floe |
| `bone` | 1 m | `scuro` | 0,8 | 0 | ossa e zanne usate come legno |

Sono 4096 px, tranne `iron_worn`, `rock_sea`, `ice_glacier` e `bone` (2048 px: il dipinto si ripete
già al suo interno, a 4096 non ci sarebbe più dettaglio). Ogni UV oltre la misura si ripete: su pezzi
grandi alterna due varianti o sposta le UV.

## Già presenti (21-22 dicembre)

Legno: `wood_wet`, `wood_cut`, `wood_cedar`, `hp_planks`, `hp_timber`, `hp_wood_light`, `hp_wood_dark`.
Corteccia: `bark_alder`, `bark_cedar`. Tetti: `thatch`, `hp_thatch`, `hp_turfroof`, `hp_shingles`,
`hp_slate`. Pietra: `stone_wall`, `stone_cedar`, `hp_fieldstone`, `hp_ashlar`, `hp_castle`,
`hp_paving`, `hp_flagstones`. Altro: `canvas`, `hp_linen`, `hp_rug`, `iron`, `hp_iron`,
`hp_painted`, `hp_plaster`, `hp_terracotta`, `hp_wicker`.

## Rigenerare

`shared_paintings.py` (rende i dipinti senza giunture), `surface_materials.py` (ricette Material Maker),
poi `grade.py variants <cartella> <nomi>`; tutto in `tools/art/material_maker/`.
Prompt: `assets/ai-generated/prompts/surfaces-shared-muse-2026-12-23.md`.

## Edifici di una terra

`surface_atlas.py` compone da queste superfici l'atlante degli edifici di una terra, con la stessa
disposizione di quello del villaggio. Stillmere, Scrivenhold, Floe e Hollow Plains hanno il loro in `assets/art/3d/environments/<terra>/<terra>_kit/`
(ricette: `surface_atlas.py` e `atlas_<terra>.py`).
L'atlante di Eight Vales ora viene da `atlas_eight_vales.py` (non più da `land_atlas.py`), quello del kit
delle case delle Pianure da `atlas_house_kit.py`.

## Pelli, pelo e neve (`floe_cloth.py`)

`hide` (2 m, pelle cucita), `fur` (1 m), `snow` (3 m), 4096 px.

## Superfici da città

Marmo, tegole smaltate, mattoni, ciottoli e dorato: vedi [README-urban.md](README-urban.md).
