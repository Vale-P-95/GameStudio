# Riva del porto dei Narrows

- `angolo_marea.glb`: l'angolo campione sotto lo scolo della banchina (muro, sette massi, sabbia, banco di roccia, tre pozze, alghe,
  patelle, ciottoli, filo d'acqua). Si mette in scena con `src/levels/narrows_porto/riva/tide_corner.tscn`.
- `piante_muro.glb`: armeria, finocchio marino, felce marina e muschio, tre forme e tre livelli ciascuno (`armeria_a_l0` è la più vicina).
  Dove crescono lo dice `src/levels/narrows_porto/riva/tide_corner_plants.tres`; le mette in scena `shore_plants.gd`.
- `piante_rupe.glb`: festuca, ginestrone ed erica in tre forme, pino marittimo quasi dritto in quattro (da 5 a 9,6 m), tre livelli.
  I pini vanno in un `ShorePlants` a parte, con distanze 9, 60 e 600 m; le piante basse con 8, 26 e 140.
- `foglie_porto.gdshader` per le piante basse e `chiome_porto.gdshader` per i pini: stesso contenuto (`foglie_porto.gdshaderinc`), bordi diversi.
- `rocce_rupe.glb`: rupe a strati in due pezzi (circa 20 × 7 e 8 × 5 m, aperti dietro: vanno appoggiati al terreno), un lastrone che esce dalla sabbia,
  due letti di ciottoli e due di pietrame, tre livelli. Li mette in scena sempre `shore_plants.gd`, con le sue distanze.
- `*.tres`: i materiali. Le superfici del modello portano il loro nome.
- `riva_comune.gdshaderinc`: la linea di marea, uguale per muro, massi e sabbia. Le fasce (licheni gialli, licheni neri, balani, alghe)
  seguono la quota nel mondo: un masso spostato in su o in giù si riveste da solo.

## Come si rifà

Le scansioni a 4K si scaricano da Poly Haven in una cartella fuori dal progetto (`SCANSIONI`), poi, da `tools/blender/narrows_porto_verde/`:

```
python -I suolo_scansioni.py SCANSIONI/tex TEXTURE
python -I massi_scansione.py SCANSIONI TEXTURE
python superfici_marea.py TEXTURE
python foglie_porto.py TEXTURE
python -I massi_scansione.py SCANSIONI TEXTURE rupe_a rupe_b affiora
python piante_rupe.py assets/art/environments/narrows_riva/piante_rupe.glb
python rocce_rupe.py SCANSIONI assets/art/environments/narrows_riva/rocce_rupe.glb
python piante_muro.py assets/art/environments/narrows_riva/piante_muro.glb
python angolo_marea.py SCANSIONI assets/art/environments/narrows_riva/angolo_marea.glb src/levels/narrows_porto/riva/tide_corner_plants.tres
```

## Da dove viene ogni superficie

Le scansioni sono tutte di Poly Haven, licenza CC0. Nessun credito e nessuna immagine generata nelle texture.

| Superficie | Fogli | Partenza | Memoria video (BC7 con mipmap) |
|---|---|---|---|
| massi a, b, c (anche i ciottoli) | 2K | [namaqualand_boulder_04](https://polyhaven.com/a/namaqualand_boulder_04), [05](https://polyhaven.com/a/namaqualand_boulder_05), [06](https://polyhaven.com/a/namaqualand_boulder_06), più la grana della pietra del porto | 32 MB |
| sabbia, ghiaia, scoglio | 2K | [damp_beach_sand](https://polyhaven.com/a/damp_beach_sand), [low_tide_rocks](https://polyhaven.com/a/low_tide_rocks), [seaside_rock](https://polyhaven.com/a/seaside_rock) | 32 MB |
| alghe (fuco, ulva, alga rossa) | 4096 × 2048 | disegnate da `superfici_marea.py` guardando foto vere | 21 MB |
| balani, licheni | 2K | disegnati da `superfici_marea.py` guardando foto vere | 21 MB |
| rupe grande | 4K | [namaqualand_cliff_02](https://polyhaven.com/a/namaqualand_cliff_02) | 43 MB |
| rupe a blocchi, lastrone nella sabbia | 2K | [namaqualand_cliff_01](https://polyhaven.com/a/namaqualand_cliff_01), [coast_rocks_05](https://polyhaven.com/a/coast_rocks_05) | 21 MB |
| corteccia dei pini | 2K | [pine_bark](https://polyhaven.com/a/pine_bark) | 11 MB |
| foglie, fiori, aghi e muschio di tutte le piante | 2K | disegnati da `foglie_porto.py` guardando foto vere | 11 MB |
| macchie (rumore condiviso) | 1K | fatte dallo script | 1 MB |

Totale 194 MB (108 prima di piante e rupe), una volta sola per tutta la riva. Il muro usa in più la `pietra` del porto, già caricata.
