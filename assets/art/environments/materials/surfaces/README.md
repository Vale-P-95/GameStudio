# Superfici condivise (4K) per tutte le terre

> Per una superficie nuova guarda prima la [libreria 3D](../../library3d/README.md): 89 materiali con rilievo
> vero e ombra propria, divisi per terra, con le superfici di qui che possono sostituire.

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

## Narrows e Cedar Deep (24 dicembre)

Senza crediti immagine: dipinte da codice (numpy, o ricombinando dipinti esistenti) con
`narrows_materials.py` e `cedar_materials.py`, in `tools/art/material_maker/`.

| Nome | Misura | Varianti | Rugosità | Metallico | Per |
| --- | --- | --- | --- | --- | --- |
| `coral_plaster` | 4 m | `pesca`, `corallo_scuro` | 1,0 | 0 | intonaco corallo del villaggio dei Narrows |
| `sea_slate` | 4 m | `muschio`, `salso` | 0,95 | 0 | tetti in scaglie di ardesia marina |
| `flag_coast` | 6 m | | 1,0 | 0 | lastricato della costa |
| `salt_crust` | 2 m | | 0,85 | 0 | saline, croste di sale e pozze |
| `copper_dome` | 4 m | | 0,75 | 0,5 | cupole di rame col verderame |
| `fish_net` | 1 m | `verde_acqua` (PNG) | 1,0 | 0 | reti da pesca (alpha a ritaglio, due facce) |
| `wave_frieze` | 2 m | | 1,0 | 0 | fregio a onde; la fascia dipinta sta a v 0,33-0,67 |
| `cedar_shakes` | 2 m | `muschio`, `vecchio` | 1,0 | 0 | tetti e rivestimenti a scandole di cedro |
| `kiln_clay` | 2 m | `affumicato` | 1,0 | 0 | fornaci dei carbonai, muri d'argilla |
| `charcoal` | 1 m | `brace` (con emissione) | 0,95 | 0 | carbone, ciocchi bruciati, braci |
| `resin` | 0,5 m | | 0,3 | 0 | colate e gocce di resina |
| `moss_stone` | 2 m | | 1,0 | 0 | pietre muschiate |
| `herb_bundle` | 0,6 m | `lavanda`, `secco` | 1,0 | 0 | mazzi d'erbe appesi (alpha a ritaglio, due facce) |
| `bark_shred` | 2 m | | 1,0 | 0 | corteccia sfilacciata e segatura |

Le varianti con alpha sono PNG. `charcoal_brace` usa anche `surface_charcoal_brace_emission.png`.
Gli atlanti degli edifici delle due terre sono `surface_atlas_narrows.py` e `surface_atlas_cedar.py`.

Nei modelli Blender usa `tools/art/material_maker/surface_library.py`:
`surface_library.material(nome, variante)` crea il materiale Principled (albedo, normale, ritaglio
alpha, emissione) e `surface_library.tile(nome)` dà i metri per tile con cui calcolare le UV.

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
