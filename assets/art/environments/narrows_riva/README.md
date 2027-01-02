# Riva del porto dei Narrows

- `angolo_marea.glb`: l'angolo campione sotto lo scolo della banchina (muro, sette massi, sabbia, banco di roccia, tre pozze, alghe,
  patelle, ciottoli, filo d'acqua). Si mette in scena con `src/levels/narrows_porto/riva/tide_corner.tscn`.
- `piante_muro.glb`: armeria, finocchio marino, felce marina e muschio, tre forme e tre livelli ciascuno (`armeria_a_l0` è la più vicina).
  Dove crescono lo dice `src/levels/narrows_porto/riva/tide_corner_plants.tres`; le mette in scena `shore_plants.gd`.
- `piante_scogliera.glb`: armeria e finocchio marino tondi da ogni lato (`armeria_d..f`, `finocchio_d..f`), per prati e orli, stesso foglio di foglie. Distanze 7, 22 e 120 m.
  Posti in `scogliera_terra.tres`; quelli nelle fughe dei muri, con le forme di `piante_muro.glb`, in `scogliera_fughe.tres`. Li scrive `semina_scogliera.py`.
- `fiori_porto.glb`: silene marina, vulneraria, camomilla di mare, jasione (a terra) e ombelico di Venere (esce dal muro), due forme e tre livelli, da `fiori_porto.py`; stesso foglio di foglie, distanze 7, 22 e 120 m (ombelico 9, 20 e 60). Posti in `fiori_terra.tres` e `fiori_fughe.tres`, scritti da `semina_composta.py`.
- `piante_rupe.glb`: festuca, ginestrone ed erica in tre forme, pino marittimo quasi dritto in quattro (da 5 a 9,6 m), tre livelli.
  I pini vanno in un `ShorePlants` a parte, con distanze 9, 60 e 600 m; le piante basse con 8, 26 e 140.
- `alberi_porto.glb`: corbezzolo (5 m), leccio (7 m) e Hawserwood (8 m), tre livelli. Stanno accanto ai pini in `harbour_shore.tscn`; posti in `harbour_trial_trees.tres`, suolo sotto ogni piede in `harbour_trial_feet.tres`, erba in `harbour_trial_tufts.tres`: li scrive `semina_alberi.py`, da rilanciare se un albero si sposta. Foglie in `chiome_alberi_*`, shader `chioma_*.gdshader` (contenuto comune `chiome_alberi.gdshaderinc`; quelli `_l` sono da lontano).
- `ortaggi.glb`: cavoli, cavolo marino, porri, cipolle, fave, tre forme e tre livelli, e il mucchio d'alghe (`mucchio_alghe.py`), da `ortaggi.py`; foglie in `foglie_orto_*` (11 MB), da `foglie_orto.py`.
- `foglie_porto.gdshader` per le piante basse e `chiome_porto.gdshader` per i pini: stesso contenuto (`foglie_porto.gdshaderinc`), bordi diversi. Chi lo include chiede `world_vertex_coords`. Dal secondo livello le piante basse portano `foglie_porto_lisce.gdshader`, senza rilievo, e all'ultimo `foglie_porto_ferme_lisce.gdshader`, anche senza vento.
- `rocce_rupe.glb`: un lastrone che esce dalla sabbia, due letti di ciottoli e due di pietrame, tre livelli. Li mette in scena sempre `shore_plants.gd`, con le sue distanze.
- `riva_porto.glb`: spiaggia, prati in cima alle rupi, promontorio con il sentiero, rupi (una parete unica
  a strati inclinati, scolpita da `rupe_strati.py` sui blocchi grigi e divisa in tratti da 14 m), muro della banchina
  ai lati dell'angolo con le sue alghe. `massi_riva.glb`: sei massi chiusi anche di sotto, in tre livelli (`massi_interi.py`). Tutto il porto si mette in scena con
  `src/levels/narrows_porto/riva/harbour_shore.tscn`; dove stanno rocce e piante lo dicono i quattro `harbour_*.tres` accanto.
- `spiaggia.gdshader`: la sabbia dell'angolo, bagnata dall'ultima onda passata; la porta anche il fondale. `prato.gdshader`: zolla e terra battuta.
- `*.tres`: i materiali. Le superfici del modello portano il loro nome.
- `riva_comune.gdshaderinc`: la linea di marea, uguale per muro, massi e sabbia. Le fasce (licheni gialli, licheni neri, balani, alghe)
  seguono la quota nel mondo: un masso spostato in su o in giù si riveste da solo.

## Come si rifà

Le scansioni a 4K si scaricano da Poly Haven in una cartella fuori dal progetto (`SCANSIONI`), poi, da `tools/blender/narrows_porto_verde/`:

```
python -I suolo_scansioni.py SCANSIONI/tex TEXTURE
python -I massi_scansione.py SCANSIONI TEXTURE
python massi_interi.py SCANSIONI
python superfici_marea.py TEXTURE
python foglie_porto.py TEXTURE
python -I massi_scansione.py SCANSIONI TEXTURE affiora
python piante_rupe.py assets/art/environments/narrows_riva/piante_rupe.glb
python rocce_rupe.py SCANSIONI assets/art/environments/narrows_riva/rocce_rupe.glb
python piante_muro.py assets/art/environments/narrows_riva/piante_muro.glb
python piante_scogliera.py assets/art/environments/narrows_riva/piante_scogliera.glb
python fiori_porto.py assets/art/environments/narrows_riva/fiori_porto.glb
python semina_scogliera.py CARTELLA   # dopo harbour_plants.tscn e ground_faces.tscn, una volta sola
python semina_composta.py CARTELLA USCITA   # per ultima, secondo composizione_fiori.json, con piante.json rifatto dopo la precedente
python foglie_alberi.py SCANSIONI/tex TEXTURE
python alberi_porto.py TEXTURE/chiome_alberi_colore.webp assets/art/environments/narrows_riva/alberi_porto.glb
python semina_alberi.py
python angolo_marea.py SCANSIONI assets/art/environments/narrows_riva/angolo_marea.glb src/levels/narrows_porto/riva/tide_corner_plants.tres
python posa_porto.py src/levels/narrows_porto/data/porto_grigio.json assets/art/environments/narrows_riva \
    assets/art/environments/narrows_riva src/levels/narrows_porto/riva
```

`posa_porto.py` va rilanciato ogni volta che cambia la pianta del porto (`porto_grigio.json`): ci mette 20 secondi e si ferma se una roccia
occupa un percorso.

## Da dove viene ogni superficie

Le scansioni sono tutte di Poly Haven, licenza CC0. Nessun credito e nessuna immagine generata nelle texture.

| Superficie | Fogli | Partenza | Memoria video (BC7 con mipmap) |
|---|---|---|---|
| massi a, b, c (anche i ciottoli) | 2K | [namaqualand_boulder_04](https://polyhaven.com/a/namaqualand_boulder_04), [05](https://polyhaven.com/a/namaqualand_boulder_05), [06](https://polyhaven.com/a/namaqualand_boulder_06), più la grana della pietra del porto | 32 MB |
| massi d, e, f | 2K | [namaqualand_boulder_03](https://polyhaven.com/a/namaqualand_boulder_03), [02](https://polyhaven.com/a/namaqualand_boulder_02), [boulder_01](https://polyhaven.com/a/boulder_01) | 32 MB |
| sabbia, ghiaia, scoglio | 2K | [damp_beach_sand](https://polyhaven.com/a/damp_beach_sand), [low_tide_rocks](https://polyhaven.com/a/low_tide_rocks), [seaside_rock](https://polyhaven.com/a/seaside_rock) | 32 MB |
| alghe (fuco, ulva, alga rossa) | 4096 × 2048 | disegnate da `superfici_marea.py` guardando foto vere | 21 MB |
| laminaria | 1024 × 1024 | disegnata da `mucchio_alghe.py CARTELLA` guardando [foto](https://www.inaturalist.org/observations/337434764) [vere](https://www.inaturalist.org/observations/59993664) (CC0, [altre](https://www.inaturalist.org/observations/196366508) CC BY); nessuna foto è nel gioco | 2,7 MB |
| balani, licheni | 2K | disegnati da `superfici_marea.py` guardando foto vere | 21 MB |
| lastrone nella sabbia | 2K | [coast_rocks_05](https://polyhaven.com/a/coast_rocks_05) | 11 MB |
| rupe | 2K | [cliff_side](https://polyhaven.com/a/cliff_side), portata al grigio della pietra del porto | 11 MB |
| zolla, terra del sentiero | 2K | [withered_grass](https://polyhaven.com/a/withered_grass), [rocky_trail](https://polyhaven.com/a/rocky_trail) | 21 MB |
| corteccia dei pini | 2K | [pine_bark](https://polyhaven.com/a/pine_bark) | 11 MB |
| foglie, fiori, aghi e muschio di tutte le piante | 2K | disegnati da `foglie_porto.py` guardando foto vere | 11 MB |
| foglie dei tre alberi in prova | 4096 × 2048 | disegnate da `foglie_alberi.py` guardando la tavola e foto vere | 21 MB |
| cortecce di leccio, corbezzolo, Hawserwood | 2K | [japanese_camphor_bark](https://polyhaven.com/a/japanese_camphor_bark), [bark_willow_02](https://polyhaven.com/a/bark_willow_02), [chinese_cedar_bark](https://polyhaven.com/a/chinese_cedar_bark) | 33 MB |
| macchie (rumore condiviso) | 1K | fatte dallo script | 1 MB |

Senza i tre alberi in prova (54 MB in più, solo nella loro scena): totale 172 MB (108 prima di piante e rupe, 226 con le due rupi scansionate, tolte quando la rupe è diventata una parete sola), una volta sola per tutta la riva. Il muro usa in più la `pietra` del porto, già caricata.
