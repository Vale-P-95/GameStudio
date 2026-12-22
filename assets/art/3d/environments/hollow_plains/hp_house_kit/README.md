# Kit delle case di Hollow Plains (Blender, zero crediti)

Sei edifici costruiti in Blender secondo la decisione D-055, dal concept
`assets/art/concept/environments/hollow-plains-emptied-village-concept.jpg`. Sono montati con moduli su griglia di 2 m
(muri, tetti, porte, camini, panche, vasi, legnaie) e nascono da semi fissi: lo script rifà file identici.

| Edificio | Larghezza x profondità x altezza (m) | LOD0 | LOD1 | LOD2 |
|---|---|---|---|---|
| `house_a/` casa con tettoia, intonaco e panca | 7,8 x 6,2 x 5,0 | 93.159 | 41.784 | 15.723 |
| `house_b/` casa in pietra con tettoia | 7,6 x 6,2 x 4,7 | 90.419 | 40.760 | 15.789 |
| `house_long/` casa lunga, due finestre | 9,7 x 6,2 x 5,0 | 104.757 | 47.524 | 18.068 |
| `house_thatch/` casa col tetto ripido di paglia | 7,5 x 6,1 x 5,7 | 77.311 | 37.982 | 14.046 |
| `barn/` fienile di assi | 9,7 x 5,6 x 4,1 | 50.314 | 30.370 | 9.750 |
| `house_ruin/` rudere | 7,7 x 5,7 x 2,9 | 62.068 | 29.756 | 13.014 |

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

## Come rifarli o aggiungerne

```
python tools/blender/hollow_plains_house_atlas.py <cartella superfici> <cartella atlante>
python tools/blender/hollow_plains_house_kit.py <cartella atlante> <cartella uscita>
```

Le superfici sono le `surface_hp_*` di Material Maker (PR 323) più `stone_wall`, `iron` e `wood_cut`. L'atlante richiede circa
25 secondi e i sei edifici circa 8. Un edificio nuovo è una riga in `HOUSES`. Il file `.blend` lo scrive lo script e non è nel repo.

## Verifiche

- Geometria: nessun bordo con più di due facce, nessuna faccia di area zero, nessun UV fuori dall'atlante. Restano da 6 a 12
  spigoli con normale incoerente in quattro mesh (fienile LOD0; house_a, house_long e house_thatch LOD1), non visibili negli scatti.
- Godot 4.7.2 Forward+ con renderer software: import e scatti corretti. I fotogrammi al secondo sul PC di Valerio non sono misurati.
- Confronto con il concept: `production/qa/evidence/environments/hollow-plains-case-blender-2026-12-22.jpg`.
