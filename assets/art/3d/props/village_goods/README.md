# Merci e postazioni dei paesani

34 oggetti modellati da codice, senza crediti: 20 merci che i paesani portano e 14 postazioni dove
lavorano. In tutto 84118 triangoli, da 738 a 6174 per oggetto. Una superficie e un materiale ciascuno.

**Assi del glb:** metri, X destra, Y alto, +Z fronte. Le misure sono larghezza × altezza × profondità.

- Merci: l'origine è il punto d'appoggio. Al ventre è il centro del fondo; sulla spalla è il punto che
  tocca la spalla, con il lato lungo su Z; appese in mano è il fondo, con il manico in alto.
- Postazioni: origine a terra, al centro. Chi lavora sta dal lato +Z.

I dati stanno in `goods.json`: `triangles`, `size`, `bottom` (il punto più basso), poi `hold` e `grip`
per le merci, `work_height` per le postazioni. Il gioco non legge
questo file: presa e modo di portare si riscrivono nei JSON dei paesani (`src/gameplay/villagers/village_item.gd`).

## Merci

`Presa`: mezza distanza fra le mani / altezza delle mani sull'origine.

| Nome | Cosa | Triangoli | Misure (m) | Come si porta | Presa (m) |
| --- | --- | ---: | --- | --- | --- |
| `crate_fish` | cassa di pesce fresco | 2902 | 0,47 × 0,17 × 0,32 | davanti al ventre | 0,20 / 0,03 |
| `crate_roots` | cassa di rape e carote | 2986 | 0,46 × 0,32 × 0,33 | davanti al ventre | 0,19 / 0,04 |
| `basket_laundry` | cesta di panni | 2012 | 0,52 × 0,30 × 0,39 | davanti al ventre | 0,18 / 0,04 |
| `basket_bread` | cesta di pane nel telo | 2232 | 0,49 × 0,23 × 0,37 | davanti al ventre | 0,17 / 0,03 |
| `firewood_armful` | bracciata di legna legata | 1208 | 0,49 × 0,30 × 0,34 | davanti al ventre | 0,17 / 0,02 |
| `paper_stack` | pila di fogli legati | 1156 | 0,41 × 0,25 × 0,31 | davanti al ventre | 0,16 / 0,02 |
| `book_stack` | libri legati con la corda | 2260 | 0,39 × 0,28 × 0,32 | davanti al ventre | 0,16 / 0,02 |
| `ice_block` | blocco di ghiaccio nella stuoia | 906 | 0,43 × 0,27 × 0,32 | davanti al ventre | 0,17 / 0,02 |
| `clay_jar` | giara di terracotta col coperchio di tela | 1778 | 0,41 × 0,43 × 0,36 | davanti al ventre | 0,13 / 0,08 |
| `cheese_wheels` | forme di formaggio sull'asse | 1698 | 0,43 × 0,27 × 0,36 | davanti al ventre | 0,19 / 0,02 |
| `tray_dumplings` | vassoio di ravioli | 2884 | 0,53 × 0,09 × 0,34 | davanti al ventre | 0,20 / 0,02 |
| `sack_grain` | sacco di grano | 940 | 0,26 × 0,37 × 0,97 | spalla destra | 0,00 / 0,20 |
| `plank_pair` | due assi legate | 836 | 0,24 × 0,12 × 1,81 | spalla destra | 0,00 / 0,09 |
| `net_roll` | rete arrotolata coi sugheri | 2050 | 0,24 × 0,34 × 1,07 | spalla destra | 0,00 / 0,19 |
| `hide_roll` | pelli arrotolate | 2240 | 0,24 × 0,25 × 0,92 | spalla destra | 0,00 / 0,22 |
| `reed_bundle` | fascio di canne | 2358 | 0,45 × 0,42 × 1,79 | spalla destra | 0,00 / 0,21 |
| `log_short` | tronco corto | 738 | 0,24 × 0,22 × 1,11 | spalla destra | 0,00 / 0,21 |
| `eel_trap` | nassa per anguille | 2280 | 0,26 × 0,67 × 0,24 | appeso alla mano | 0,00 / 0,66 |
| `lantern_unlit` | lanterna spenta | 1056 | 0,17 × 0,38 × 0,17 | appeso alla mano | 0,00 / 0,37 |
| `basket_small` | cestino di uova | 1910 | 0,28 × 0,36 × 0,23 | appeso alla mano | 0,00 / 0,35 |

## Postazioni

| Nome | Cosa | Triangoli | Misure (m) | Altezza di lavoro (m) |
| --- | --- | ---: | --- | ---: |
| `cutting_block` | ceppo con tagliere | 1572 | 0,59 × 0,91 × 0,54 | 0,85 |
| `wash_tub` | tino del bucato | 2636 | 0,74 × 0,98 × 0,68 | 0,80 |
| `hide_beam` | cavalletto del conciatore | 2088 | 0,66 × 1,13 × 1,20 | 1,10 |
| `clothes_line` | filo del bucato | 5008 | 4,04 × 1,93 × 0,48 | 1,65 |
| `fish_rack_low` | rastrelliera del pesce | 6174 | 1,98 × 1,66 × 0,91 | 1,47 |
| `work_trestle` | cavalletti con trave da squadrare | 2322 | 2,10 × 0,58 × 0,81 | 0,55 |
| `stone_block` | fonte di pietra in lavorazione | 2792 | 1,07 × 0,96 × 0,88 | 0,95 |
| `writing_stand` | leggio dello scrivano | 2220 | 0,64 × 1,21 × 0,42 | 0,95 |
| `brazier` | braciere | 2874 | 0,58 × 0,58 × 0,58 | 0,50 |
| `loom_frame` | telaio verticale coi pesi | 4592 | 1,44 × 1,61 × 0,68 | 0,98 |
| `rope_post` | palo con la fune | 2492 | 0,61 × 1,28 × 0,46 | 1,00 |
| `stool_low` | sgabello a tre gambe, sedile consumato e gamba fasciata | 1936 | 0,34 × 0,35 × 0,34 | 0,34 |
| `kneading_table` | tavolo del fornaio: pasta, farina, mattarello; sotto madia e sacco | 4810 | 1,30 × 0,89 × 0,65 | 0,78 |
| `scale_table` | banco del mercante: bilancia d'ottone, pesi di pietra, cassetto | 6172 | 0,95 × 1,33 × 0,60 | 0,80 |

- `stool_low`: `work_height` è l'altezza della seduta. Le tre traverse sono ad altezze diverse, così gli
  incastri non si incontrano nelle gambe.
- `scale_table`: il giogo poggia col coltello nella forcella della colonna, a 1,225 m. Pende di 3,2° verso
  il peso di pietra; il suo posto nel vassoio è vuoto. È tutto un pezzo solo: la bilancia non si muove.

## Texture e memoria

Tutti leggono lo stesso atlante, esterno ai glb. Le tessere sono elencate in `scripts/atlas.py` (`CELLS`).

| File | Lato | Compressione | Memoria video con mipmap |
| --- | ---: | --- | ---: |
| `village_goods_color.png` | 4096 | BC7 | 21,3 MiB |
| `village_goods_normal.png` (+Y) | 2048 | 1 byte per pixel | 5,3 MiB |
| **Totale, una volta sola per tutti** | | | **26,7 MiB** |

I colori dei vertici tingono le tessere e aggiungono ombre, sporco e usura. Rugosità 0,92, nessun metallo.
`village_goods.tres` è lo stesso materiale per Godot, con il contorno seppia (`ink_outline.gdshader`).

Non ci sono file per la distanza: Godot semplifica da solo i modelli quando li importa.

## Rifare

```bash
cd scripts
python3 build.py .. stool_low scale_table      # solo i nomi scritti; senza nomi, tutti
python3 preview.py /tmp/tavola.png 3 1.25 24 22 ../stool_low/stool_low.glb ../scale_table/scale_table.glb
python3 atlas.py /percorso/del/repo ..         # solo se cambia una tessera
```

`preview.py` vuole colonne, distanza in metri, altezza e giro della camera in gradi. Servono `bpy` 5.3,
`numpy` e `pillow`.

Le forme sono in `carried.py` (merci) e `stations.py` (postazioni), i mattoni in `shapes.py`. Il caso
dipende solo dal nome dell'oggetto: rifare un oggetto dà lo stesso file e non cambia gli altri. Vale finché
non si toccano `shapes.py` e le funzioni condivise.
