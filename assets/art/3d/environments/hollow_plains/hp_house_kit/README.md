# Kit delle case di Hollow Plains (Blender, zero crediti)

Sei edifici costruiti in Blender secondo la decisione D-055, dal concept
`assets/art/concept/environments/hollow-plains-emptied-village-concept.jpg`. Sono montati con moduli su griglia di 2 m
(muri, tetti, porte, camini, panche, vasi, legnaie) e nascono da semi fissi: lo script rifà file identici.

| Edificio | Larghezza x profondità x altezza (m) | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `house_a/` casa con tettoia, intonaco e panca | 7,8 x 6,1 x 5,0 | 59.264 | 23.094 | 10.658 |
| `house_b/` casa in pietra con tettoia | 7,7 x 6,2 x 4,7 | 55.197 | 21.230 | 10.110 |
| `house_long/` casa lunga, due finestre | 9,7 x 6,2 x 5,0 | 68.404 | 25.599 | 12.059 |
| `house_thatch/` casa col tetto ripido di paglia | 7,5 x 6,1 x 5,8 | 49.263 | 22.345 | 10.449 |
| `barn/` fienile di assi | 9,6 x 5,7 x 4,1 | 42.635 | 16.102 | 8.384 |
| `house_ruin/` rudere | 8,3 x 6,0 x 2,9 | 27.614 | 15.380 | 8.294 |

I sei edifici nel repo li costruisce ora `tools/blender/village_kit/base.py` (muri tutti diversi, usura, oggetti; atlante di `hp_village_kit`). `hollow_plains_house_kit.py` resta la fonte dei moduli e dei pezzi per esterni: la sua versione delle case è quella pulita, non va copiata qui.

## Pezzi per esterni

Stesso atlante e stesse regole, triangoli e misure in `stats.json` (`esterni`): `fence_a`, `fence_b`, `fence_broken`, `fence_post`, `fence_gate`, `drystone_a`, `drystone_b`, `drystone_broken`, `drystone_end`, `boundary_stone`, `standing_stone`, `field_rocks`, `sheaf`, `haystack`, `scarecrow`, `trough`, `signpost`, `log_steps`, `boardwalk`, `watchtower`. Staccionate e muretti hanno modulo di 3 m.
Anteprima: `production/qa/evidence/environments/hollow-plains-esterni-blender-2026-12-22.jpg`.

## Come usarli

- Origine al centro a terra, facciata verso +Z in Godot, fondazioni fino a -0,8 m per i terreni in pendenza, vano porta
  libero di 1,2 m, interno vuoto e percorribile.
- Ogni file ha una sola `MeshInstance3D`. LOD1 e LOD2 sono file separati; nella prova passano a 22 m e a 45 m.
- La collisione sta in `<nome>/<nome>_collision.glb`: scatole semplici, porta aperta, gradini come rampa.
- Superficie 0 `M_HP_HouseGrass` (fili d'erba, due facce), superficie 1 `M_HP_HouseKit` (tutto il resto). Le linee scure tra
  le pietre sono nei colori dei vertici. Il contorno `assets/art/shaders/ink_outline.gdshader` non è nel GLB: va messo
  come `next_pass` della sola superficie 1.
- L'ordine delle superfici non va invertito: nelle prove l'import di Godot 4.7.2 non attivava i colori dei vertici sulla prima.
- Tutti gli edifici leggono lo stesso atlante (`hp_house_kit_albedo.png` 4K, `hp_house_kit_normal.png` 2K). I due file `.import`
  sono nel repo apposta: senza mipmap e compressione le pietre lontane sfarfallano.

## Peso di un villaggio

Scena di prova con 22 edifici, Godot 4.7.2 Forward+, triangoli per fotogramma nel punto più pesante delle tre inquadrature
(contorno compreso):

| Versione | Visibili | Ombre | Totale |
|---|---|---|---|
| Prima versione, ogni LOD proietta la propria ombra | 0,81 M | 2,96 M | 3,74 M |
| Versione attuale, ombra dal solo LOD2 | 0,48 M | 0,34 M | 0,80 M |

Le ombre pesano più delle case. Nel livello quindi: `cast_shadow` spento su tutti i LOD e una copia di `_LOD2` con
`SHADOW_CASTING_SETTING_SHADOWS_ONLY`. Il tetto del catalogo è 1,5 milioni di triangoli visibili: il villaggio ci sta. I massimi
delle colonne vengono da inquadrature diverse, quindi la somma può non coincidere. Il tempo di fotogramma sulla GTX 1660 Super
resta da misurare nel livello.

## Come rifarli o aggiungerne

```
python tools/blender/hollow_plains_house_atlas.py <cartella superfici> <cartella atlante>
python tools/blender/hollow_plains_house_kit.py <cartella atlante> <cartella uscita>
```

Le superfici sono le `surface_hp_*` di Material Maker (PR 323) più `stone_wall`, `iron` e `wood_cut`. L'atlante richiede circa
25 secondi e i sei edifici circa 8. Un edificio nuovo è una riga in `HOUSES`. Il file `.blend` lo scrive lo script e non è nel repo.

## Verifiche

- Geometria: nessun bordo con più di due facce, nessuna faccia di area zero, nessun UV fuori dall'atlante. Restano 9 spigoli con
  normale incoerente nel fienile LOD0, non visibili negli scatti.
- Godot 4.7.2 Forward+ con renderer software: import e scatti corretti. I fotogrammi al secondo sul PC di Valerio non sono misurati.
- Confronto con il concept: `production/qa/evidence/environments/hollow-plains-case-blender-2026-12-22.jpg`.
