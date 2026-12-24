# Cedar Deep: props rifiniti (21/12/2026)

Basi Hunyuan (3.0, bacile 3.1 Pro) dalla tavola `assets/art/concept/environments/cedar-deep-props-sheet.jpg`; il bacile
da una tavola a 4 viste sua (`assets/art/concept/environments/props/bacile-fuoco/`). Pipeline creature con
`height_mode = "length"`, `head_density = 1`, toml in `pipeline/`. Scala reale (1 unita' = 1 m), origine al centro della
base a z = 0, un materiale per prop, texture 4K (BC, N, R, AO). Check export e QA (profilo game) PASS su tutti i LOD.

| Prop | Misure (m) | LOD0 / LOD1 / LOD2 (tris, con le parti) | Parti nel GLB |
|---|---|---|---|
| `cedar_timber_hall/` sala del Timber Yard | 12,0 x 10,4 (tavolo compreso) x 5,3 | 32.000 / 16.000 / 6.396 | sala, `_Tavolo`, `_Porta` |
| `cedar_rope_bridge/` ponte di corda | 6,0 x 1,6 x 1,9 | 14.000 / 7.000 / 2.800 | ponte |
| `cedar_tree_platform/` piattaforma attorno al tronco | 6,0 x 6,0 x 3,3 (+ scala 3,2 sotto lo zero) | 24.384 / 13.384 / 7.164 | piattaforma, `cedar_tree_platform_Scala` |
| `cedar_fire_basin/` bacile del fuoco | 1,2 x 1,2 x 0,66 | 9.000 / 4.500 / 1.800 | bacile (fiamma: VFX in Godot) |

## Passi dopo la pipeline (script in `scripts/`)

1. **Sala:** `sala_tavolo_separato.py` (il tavolo diventa `_Tavolo` e la sala, che restava sospesa di 0,31 m, scende a
   terra), `sala_porta_separata.py` (l'anta aperta, staccata nella base, diventa `_Porta`: si puo' animare),
   `uv_facce_degeneri.py` (2 facce con UV di area zero), `togli_frammenti.py` sul LOD2 (4 facce isolate).
2. **Piattaforma:** `piattaforma_scala_di_corda.py`: la scala del concept, assente nella base: due corde ritorte e 10
   pioli, 3,2 m sotto il bordo, stesso materiale (UV su un texel di corda e uno di legno della texture). Lo zero resta
   alla base del piano: in scena la piattaforma si alza sul tronco e la scala pende. z-fight corretto su LOD1 e LOD2
   (`../landing/scripts/separa_facce_coplanari.py`).
3. **Bacile:** `project_reference.py --elev 25 --power 8` con le quattro viste (camera a 25 gradi come la tavola), poi
   `bacile_brace_tra_i_ciocchi.py`: il fondo tra i ciocchi, grigio chiaro nella base, diventa brace scura.
4. **Colori** (tutti tranne il bacile): `tools/environment/colore_dal_concept.py`, misura sulla sagoma del render.
   ΔE00 prima → dopo: sala 13,3 → 2,1, ponte 6,5 → 3,8, piattaforma 4,9 → 2,8.
5. Roughness con pavimento 0,6; contorno seppia #4A3021 nei render stile C (`render/*_34.jpg`, `*_fronte.jpg`).

Confronti: `production/qa/evidence/environments/landing-cedar-deep/` (concept/Blender per ogni prop, viste del bacile,
stile C).

## Limiti

- **Bacile:** le quattro viste non hanno i ciocchi nella stessa posizione; sui ciocchi restano venature un po' mosse.
- **Sala:** la lanterna del concept e' una piccola sporgenza della parete, non un oggetto (niente emissivo per ora).
- **Piattaforma:** il tronco della base finisce poco sopra il piano (un moncone); il resto dell'albero va in scena.

## Elementi ripetibili dello scatter (21/12/2026, sera)

Dalla tavola `assets/art/concept/environments/cedar-deep-elementi-ripetibili-sheet.jpg`, basi Hunyuan 3.0 già pagate.
Ogni cartella ha il suo README. LOD1 al 30% e LOD2 al 10%, texture 4K / 2K / 1K dentro i GLB, niente .blend.
Il cedro maturo è in `cedar_mature/`.

| Elemento | Misure | LOD0 (tris) | ΔE00 sulla tavola |
|---|---|---|---|
| `cedar_deep_giant_trunk/` base di cedro gigante | alta 12 m | 12.000 | 1,4 |
| `cedar_deep_dead_snag/` tronco morto in piedi | alto 9 m | 8.000 | 1,0 |
| `cedar_deep_fallen_log/` tronco caduto con funghi | 1,4 x 5,7 m | 7.936 | 2,3 |
| `cedar_deep_boulders/` massi muschiosi | alti 1,6 m | 6.000 | 1,4 |

Confronto: `production/qa/evidence/environments/cedar-deep-elementi-2026-12-21.jpg`.

## Radura dei ceppi (23/12/2026)

`forest_notch_stump_big/_a/_b/_c`, `forest_moss_door`, `forest_herb_rack`: pezzi del kit in Blender, senza crediti, dal
concept `assets/art/concept/fiabeschi/213-radura-dei-ceppi.jpg`. Sorgente `tools/blender/village_kit/little_folk.py`.
LOD0 da 1.700 a 9.900 triangoli, tre livelli e collisione, atlante condiviso delle case. Render di confronto in
`production/qa/evidence/environments/radura-ceppi/`.

## Nuclei a ovest: carbonai, resina ed erbolaria

Pezzi `forest_*` dei tre nuclei nascosti (tavole `cedar-deep-estensione-3` e `-4`, dettagli in
`cedar-deep-dettagli`). Si costruiscono con `tools/blender/village_kit/build.py` (moduli `cedar_charcoal.py`,
`cedar_herbalist.py`, `cedar_shop_*.py`, `cedar_corner_*.py`, `cedar_flora_west.py`) e si piazzano con
`design/levels/cedar-deep/gen_outposts_west.py`, che scrive `src/levels/cedar_deep/data/outposts/ovest.json`.

`forest_resin_cedar` è un guscio di corteccia inciso: va sempre nello stesso punto di un cedro
`tree_cedar_column`, che continua il fusto verso l'alto.

Screenshot di controllo: `tools/godot/cedar_outposts_shots.tscn`.
