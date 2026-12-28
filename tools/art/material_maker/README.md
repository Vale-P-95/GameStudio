# Material Maker: materiali tileable dei terreni

Material Maker 1.x (MIT) genera i materiali procedurali ripetibili del mondo. Ogni materiale è una
**ricetta Python** che scrive un grafo `.ptex`: il grafo si apre e si ritocca nella GUI di
Material Maker sul PC, e si esporta da riga di comando anche in cloud.

| File | Cosa fa |
| --- | --- |
| `ptex.py` | Costruttore di grafi (nodi della libreria base, porte numerate come nel modello del nodo) |
| `painted_terrain.py` | **Texture in uso.** Quindici terreni dai dipinti di Muse (Higgsfield): `make_tileable`, ripetizione 2×2, altezza dalla luminanza, normali. In uso nei livelli: marsh, hill, mud, humus, needles, cedar; pronti per i livelli: gravel, woods, silt (Stillmere), roots, ridge (Cedar Deep), straw, dirt (Hollow Plains), terrace, slate (Eight Vales) |
| `terrain_materials.py` | Versione procedurale dei sei terreni (`marsh`, `hill`, `mud`, `humus`, `needles`, `cedar`), di riserva |
| `pack_terrain.py` | Impacchetta l'export per Terrain3D: albedo RGB + altezza in A, normali RGB + rugosità in A; `--flatten` attenua le macchie grandi che si ripetono |
| `surface_materials.py` | Dieci materiali di edifici e prop dai dipinti di Muse (legno, corteccia, paglia del tetto, pietra, tela, ferro), 4096 px in `assets/art/environments/materials/surfaces/`; misura reale di un tile in `SIZES` |
| `shared_paintings.py` | Rende senza giunture i dipinti delle superfici condivise (catalogo in `assets/art/environments/materials/surfaces/README.md`) |
| `quality_options.gd/.tscn` | Confronto delle strade per la qualità del terreno dalla stessa inquadratura (4K, 8K, dettaglio da vicino, anti-ripetizione, fusione tra strati, nebbia ridotta); non cambia i livelli |
| `ground_shots.gd/.tscn` | Screenshot dei terreni nei livelli veri, dall'altezza della telecamera, con i preset di luce |

I grafi generati stanno in `assets/art/environments/materials/`, le texture in `assets/art/environments/terrain/`
(4096 px = 20 m di terreno, perché `uv_scale` è 0,05: ogni dipinto copre 10 m, circa 200 px per metro).
Import: VRAM compresso con mipmap. I dipinti sorgente stanno in `assets/art/environments/materials/painted/`,
i prompt in `assets/ai-generated/prompts/terrain-muse-2026-12-21.md`.

## Rigenerare

```bash
# texture in uso (dai dipinti di Muse); il .ptex punta ai dipinti con un percorso assoluto, quindi si rigenera sul posto
python tools/art/material_maker/painted_terrain.py /tmp/mm/painted
godot --path <material-maker> --export-material -t "Godot/Godot 4 Standard" -o /tmp/mm/painted/out --size 4096 /tmp/mm/painted/terrain_*_painted.ptex
python tools/art/material_maker/pack_terrain.py /tmp/mm/painted/out assets/art/environments/terrain 1.0 --flatten 0.75

# versione procedurale di riserva
python tools/art/material_maker/terrain_materials.py assets/art/environments/materials
# export (Godot 4.7 + sorgenti di Material Maker; in cloud con xvfb e lavapipe, sul PC con l'eseguibile):
godot --path <material-maker> --export-material -t "Godot/Godot 4 Standard" -o /tmp/mm --size 2048 assets/art/environments/materials/terrain_*.ptex
python tools/art/material_maker/pack_terrain.py /tmp/mm assets/art/environments/terrain
```

Nota: lo scena di avvio di Material Maker (`start.tscn`) passa la misura sbagliata all'export, ed è
probabilmente il crash visto sul PC nel test Bonnacon. L'export funziona se la scena principale è
`parse_args.tscn` (quella predefinita del progetto): lanciare Godot **senza** `--` prima degli argomenti.

## Palette dai concept

Colori base dalla bibbia visiva (`design/art/stillmere-bibbia-visiva.md` §4), variazioni campionate dove il
terreno è visibile nei concept approvati: The Landing (erba d'isola `#5D614C`-`#707258`, erba secca
`#8F8362`-`#A59D73`, fango del falò `#7C5E46`, riva `#6B5A49`) e Timber Yard (sentiero `#93592B`
con chiari `#BC783D`, suolo in ombra `#4A3021`, segatura `#A45227`-`#CC6F39`). I concept sono illuminati
e annebbiati, quindi l'albedo resta sui valori della bibbia e il confronto vero va fatto in gioco.
Tavola: `production/qa/evidence/material-maker-terrain/confronto-concept-materiali.jpg`.

## Qualità del terreno: strada scelta da Valerio (21 dicembre)

Confronto in `production/qa/evidence/material-maker-terrain/opzioni-qualita-*.jpg` (`quality_options.gd`).
Scelta: **4K + texture di dettaglio da vicino + anti-ripetizione** (niente 8K: si vede solo entro pochi
metri e porta la memoria video di un livello da circa 134 a 537 MB). Da applicare in `src/levels/*_world.gd`
(file della sessione dei livelli), con i valori provati:

- **Anti-ripetizione**, per ogni `Terrain3DTextureAsset`: `detiling_rotation = 0.25`, `detiling_shift = 0.25`.
  Sul materiale: `macro_variation_enabled = true`, `macro_variation1 = Color(0.93, 0.96, 0.9)`,
  `macro_variation2 = Color(1.0, 0.95, 0.88)`; `dual_scaling_enabled = true` con `dual_scale_texture` = strato
  piano, `dual_scale_reduction = 0.25`, `dual_scale_near = 30`, `dual_scale_far = 90`. Costo in memoria nullo.
- **Dettaglio da vicino**: `shader_override_enabled = true`, poi nel codice del materiale una uniform
  `detail_tex` e, dopo `ALBEDO = mat.albedo_height.rgb * color_map.rgb;`, la moltiplicazione per
  `mix(vec3(1.0), texture(detail_tex, v_vertex.xz / 2.5).rgb * 2.0, 0.55 * (1.0 - smoothstep(4.0, 22.0, length(VERTEX))))`
  (codice completo in `quality_options.gd`, funzione `_detail`). Texture in `assets/art/environments/terrain/detail/`
  (una per strato, generate da `detail_textures.py`; per un livello basta quella dello strato piano: marsh a
  Stillmere, humus a Cedar Deep). Circa 6 MB di memoria.
- **Quadratini da vicino**: vengono dalla fusione tra strati dell'auto shader, che lavora a celle di 1 m;
  `blend_sharpness` basso non basta. Strade possibili: dipingere la mappa di controllo con pennellate più morbide,
  o aumentare l'influenza dell'altezza nella fusione (canale alfa dell'albedo). Da decidere con i livelli.

## Villaggio di Hollow Plains (22 dicembre)

File `surface_hp_<nome>_{albedo,normal}.png` in `assets/art/environments/materials/surfaces/`. La scala è il lato coperto da una texture intera: UV = metri / scala.

| Nome | Lato (m) | Pixel | Uso |
| --- | --- | --- | --- |
| `hp_fieldstone` | 4 | 2048 | muri, basi, camini |
| `hp_plaster` | 4 | 4096 | intonaco a calce |
| `hp_planks` | 4 | 4096 | imposte, steccati, carri (assi verticali) |
| `hp_timber` | 2 | 4096 | travi e pali (vena orizzontale: ruotare le UV sui pali) |
| `hp_turfroof` | 4 | 4096 | falde del tetto |
| `hp_thatch` | 2 | 4096 | colmo e covoni |
| `hp_door` | 1 | 2048 | una porta intera, non si ripete |
| `hp_trim` | 2 (in orizzontale) | 2048 | trim sheet |
| `hp_ruts` | 8 | 4096 | strada dei carri (solchi lungo V) |
| `hp_flagstones` | 6 | 4096 | lastre di passaggio |
| `hp_terracotta` | 2 | 4096 | vasi |
| `hp_wicker` | 1 | 4096 | ceste |
| `hp_linen` | 2 | 4096 | panni, sacchi |
| `hp_ashlar` | 6 | 4096 | sala dei capifamiglia, casa-torre |
| `hp_paving` | 6 | 4096 | pavimento e piazzale della sala |
| `hp_shingles` | 4 | 4096 | tetto a scandole |

Il campo arato è uno strato di Terrain3D: `assets/art/environments/terrain/terrain_furrows_{albedo,normal}.png` (solchi lungo V, 5 m per dipinto).

Il trim sheet ha sei fasce alte uguali, dall'alto: bordo di zolle, trave, conci d'angolo, architrave, colmo di paglia, davanzale. Ogni fascia si ripete in orizzontale (V della fascia `i`, da 0: da `1-(i+1)/6` a `1-i/6`).

### Varianti e correzioni dopo la prova in Blender

Travi meno rosse e tetto più dorato (`grade.py base`, da lanciare una volta dopo l'export). La pietra di campo è un dipinto unico da 4 m reso ripetibile tagliando lungo le fughe (`grade.py seam`): niente ripetizione ogni 2 m.

Varianti (`grade.py variants`), solo albedo, con la normale del materiale base: `surface_<nome>_<variante>_albedo.png` (`.jpg` per i materiali condivisi).

| Materiale | Varianti |
| --- | --- |
| `hp_fieldstone` | grigio, muschio, sporco |
| `hp_plaster` | bianco, ocra, fumo |
| `hp_timber` | affumicato, argento |
| `hp_planks` | argento, scuro, muschio |
| `hp_turfroof` | secco, verde, terra |

### Interni, mobili, castello (ondata 4)

| Nome | Lato (m) | Pixel | Varianti |
| --- | --- | --- | --- |
| `hp_castle` | 4 | 2048 | caldo, muschio |
| `hp_slate` | 4 | 4096 | bruno, muschio |
| `hp_wood_light`, `hp_wood_dark` | 2 | 4096 | |
| `hp_iron` | 1 | 4096 | |
| `hp_rug` | 2 | 4096 | |
| `hp_painted` | 2 | 4096 | rosso, ocra, crema |
| `hp_floor` | 6 | 4096 | |
| `hp_linen` | 2 | 4096 | rosso, ocra, azzurro |

Palette comune del villaggio: rosso robbia #9C4A34, ocra #C9973E, verde acqua #5E8288, crema #E2D4B2. Ogni edificio prende due o tre colori, mai due edifici vicini uguali.

### Terreni di Hollow Plains

`terrain_{straw,drygrass,dirt,furrows,gravel,paving,cobble}`: albedo con altezza in alpha, normale con rugosità in alpha, 20 m per tile. Dopo `pack_terrain.py` i colori medi si portano a: paglia 178/158/104, erba oliva 140/136/90, strada 118/95/77, campo 124/88/66, ghiaia 138/127/108, lastricato 163/146/124, acciottolato 140/127/108.


## Shared building atlas: ORM, clean relief and grain

`atlas_orm.py <hp_house_kit_albedo.png> <out_dir>` writes, for every model that already uses the
atlas (no UV or mesh change):

| File | Use in `StandardMaterial3D` |
|---|---|
| `hp_house_kit_orm.png` | R ambient occlusion (`ao_light_affect` 0.6), G roughness (`roughness` 1), B metallic (`metallic` 1, iron only) |
| `hp_house_kit_relief.png` | normal map, `normal_scale` 1; replaces `hp_house_kit_normal.png`, whose height followed brush strokes |
| `hp_grain_albedo.png`, `hp_grain_normal.png` | detail layer: blend `Mul`, UV2 triplanar, `uv2_scale` 1.6 (the albedo alpha 0.3 keeps the relief below) |

`metallic_specular` 0.5. Cost: four compressed textures, about 12 MB of video memory in total.

## Cedar Deep: gorge rock and thick moss

`gorge_materials.py <out_dir>` (numpy recipes, no paid generation). Files in
`assets/art/environments/materials/gorge/`, packed like the terrain layers (WebP):

| Name | Tile | `_albedo_height` | `_normal_rough` |
|---|---|---|---|
| `gorge_rock` | 3 m, projected on three world axes, V vertical | RGB colour, A height | RGB normal (OpenGL), A roughness |
| `cedar_moss` | 1.5 m | RGB colour, A height | RGB normal (OpenGL), A roughness |
| `wet_mud` | 2 m, Stillmere ground near water, glossy puddles | RGB colour, A height | same |
| `wet_stone` | 2 m, damp stones with moss in the joints | RGB colour, A height | same |
| `cedar_bark` | 2 m, V along the trunk | RGB colour, A height | same |
| `bank_earth` | 2 m, embankments: earth, stones, roots, V up the slope | RGB colour, A height | same |

Close-up grain to lay over the shared building atlas (triplanar, on top of its relief, per land):
`*_detail_albedo.webp` (grey multiply, alpha = weight) and `*_detail_normal_rough.webp`.

| Name | Suggested scale (repeats per metre) | For |
|---|---|---|
| `bark_grain` | 0.7 | lying logs (grain along the horizontal axis) |
| `wet_wood` | 0.8 | stilts and soaked posts (vertical grain, glossy streaks) |
| `reed` | 1.0 | reed roofs |

Thick moss roofs can use `cedar_moss` as their detail or surface.

`gorge_materials.py <out_dir> terrain` writes `terrain_bank` and `terrain_wetmud` at 4096 px
(about 7 m, PNG, height and roughness in alpha) for Terrain3D, where all layers of a land need
the same size.

## Streets and village walls seen up close (23 December)

`street_materials.py <out_dir>` writes the Terrain3D layers `hp_paving`, `cobble`, `dirt` and
`gravel` (4096 px, tileable): cream flagstones with mossy joints, rounded granite setts, packed
earth with pebbles and straw, loose gravel. Copy the pairs over `assets/art/environments/terrain/`.
`cobble` no longer paints cart ruts: the terrain shader draws them from the road map.

`village_surfaces.py <dir>` finishes the village atlas used by Hollow Plains and Scrivenhold
(wood, stone, plaster zones; same layout). It rewrites the files in place, so run it once, after
`village_kit/atlas.py`, `relief.py` and `light.py`.

`house_stone_relief.py <dir>` rebuilds the relief of the sixteen stone squares of the house atlas
(dry walls, field rocks, boundary stones of Hollow Plains). The old normal was steep noise that
read as leopard or zebra skin. Run it once, after `hollow_plains_house_atlas.py`.

## Land variants of the village atlas (23 December)

`land_atlas.py <village atlas dir> <out_dir> <eight_vales|cedar_deep|narrows>` writes
`assets/art/3d/environments/<land>/<land>_kit/<land>_kit_{albedo,relief}.png`, same layout as the
village atlas. `KitLibrary.ATLAS_LANDS` gives them to the `mountain_*` and `forest_*` pieces, so no
model or UV changes. `kit_surface.gdshader` also starts each building from a different stone square
of its row.

`narrows` (concept 09) is worn by the whole harbour: `NarrowsWorld.kit_atlas` calls
`KitSurface.set_place_atlas`, so `coast_*`, `marsh_*` and `mountain_*` pieces share one atlas
there and the video memory is the same as with the Eight Vales one the gorge rocks loaded before.

**Sawmill (board 36).** The two cut-end cells of `cedar_deep` carry growth rings, medullary rays,
saw arcs and a mossy bark rim. `KitLibrary.SOAKED` makes the timber of `forest_waterwheel` and
`forest_log_flume` wet (dark glossy streaks and weed) with no extra texture: `kit_surface.gdshader`
`soaked` touches only the wood strips and the cut ends, not the water sheets.

**Weather of a place (no texture).** Scrivenhold and Floe wear the village atlas, and a second
one would cost about 28 MB of video memory, so `KitSurface.set_weather(grime, frost)` paints them
in `kit_surface.gdshader`: warmer and cooler stones, rain streaks and splash (`kit_grime`);
frozen grass, snow on what faces up and rime from the foot (`kit_frost`).

## Weapon surfaces (23 December)

`weapon_materials.py <out_dir>` writes the graphs of eight tileable 4096 px surfaces for the weapons
(lacquer, driftwood, ice, cloth, fur, rust, bronze, slate); `pack_weapon_surfaces.py` turns the
Material Maker exports into the `detail` and `normal` pairs of
`assets/art/3d/weapons/surfaces/`. The graphs are kept in `surfaces/graphs/`. Colours are not in
the textures: they live in the table of `link_weapon_materials.py`.

## Narrows and Cedar Deep atlases and surfaces (24 December)

`surface_atlas_narrows.py` and `surface_atlas_cedar.py` now build the two land atlases from the shared
painted surfaces and replace the `narrows` and `cedar_deep` branches of `land_atlas.py`: do not run
those two branches again, they would bring the old atlases back. `narrows_materials.py` and
`cedar_materials.py` make the new surfaces; `surface_library.py` turns any surface into a Blender material.

## Libreria di materiali 3D

`lib3d/` contiene le ricette, l'esportazione e le mappe di orizzonte della libreria: istruzioni in
`assets/art/environments/library3d/README.md`.

## Interni realistici del porto (28 dicembre, prova)

`interior_surfaces.py` crea quindici superfici (legni, intonaco, pietre, vernice scrostata, tessuto, ferro, terracotta, corda, vimini, corteccia, testa di ceppo, maschere di fuliggine usura e bagnato;
misure in `SPECS`) come grafi con un solo nodo
shader (grafi in `assets/art/environments/materials/interiors/`). L'export di Material Maker scrive la
profondità al posto dell'altezza: lo script la inverte prima di calcolare l'occlusione. Il canale B dell'ORM
è la maschera della vernice (`porto_flaking_paint`) o il metallo (`porto_wrought_iron`).

### Dalle scansioni (terza passata)

`photo_surfaces.py <cartella> --made <cartella di interior_surfaces.py>` rifà le superfici partendo da scansioni CC0 di
Poly Haven (scaricate, mai nel repo), con gli stessi nomi e formato. Il legno si ritaglia dentro le singole assi, così
non ha giunti dipinti. Restano di Material Maker le maschere, la testa del ceppo e i rilievi a mano (spatola, martello,
tornio). Fonti: `docs/ricerche/superfici-interni/README.md`.

## Vestiti di Wren (28 dicembre, prova)

`garment_surfaces.py <cartella>` crea otto tasselli di dettaglio (normali, e moltiplicatore/rugosità/occlusione) da
scansioni CC0; con `--godot` e `--mm` rifà prima cordino e filo in Material Maker. `wren_wear_masks.py` dipinge le maschere
di usura dalla geometria sulle UV del modello (serve scipy).

## Sabbia della spiaggia (28 dicembre, prova)

`sand_surfaces.py` crea cinque sabbie da 1,9 m e le orme asciutte e bagnate; `sand_beach/` è la scena di prova.
