# Squonk: dalla base Higgsfield allo stile c

Creaturina timida di Cedar Deep. Tavola comune: `../squonk_basajaun_tavola_stile_c.jpg` (quinta colonna: primo piano del volto).

| | |
|---|---|
| Base | Hunyuan 3D v3 da `squonk_riferimento_higgsfield.jpg`, circa 200.000 facce, PBR |
| Misure | 0,5 m di lunghezza, 0,23 m di altezza |
| LOD0 | 80.488 tris: corpo 79.784 piu' i due occhi (testa protetta nella riduzione) |
| LOD1 / LOD2 | 40.596 / 16.660 tris (`squonk_LOD1.glb`, `squonk_LOD2.glb`, occhi compresi) |
| Texture | 4096 px: colore, normal, roughness e AO cotte dalla base grezza; testa a 3,5 volte i texel del corpo |
| QA / export Godot | PASS / PASS su LOD0, LOD1 e LOD2 |
| IoU sul riferimento | 0,81 (base grezza 0,81, camera calibrata `production/qa/evidence/creature-pipeline/squonk-basajaun/calib_squ_60.json`) |

Fatto con lo standard di dettaglio del 21/12/2026 (`docs/tools/creature-pipeline.md`): `creature_pipeline.py` con
`tools/creature_pipeline/examples/squonk/squonk.toml`, poi `face_pass.py` per gli occhi.

**Occhi.** Il tratto chiave. La base aveva gia' occhi grandi, castani e lucidi, dipinti puliti nella texture. I bulbi separati
(`squonk_Occhio_L`/`_R`, iride castana #7A4A22, pupilla, riflesso e palpebra pesante) sono affondati nell'orbita
(`--eye-depth 0.85`): si vede soprattutto l'occhio dipinto, con la palpebra del bulbo che lo rende piu' triste.
Primi piani: `squonk_primo_piano_volto_{fronte,34}_{stile_c,clay}.jpg`.

**Lacrime solo dipinte.** Nessuna goccia staccata. La base aveva anche gocce in rilievo attaccate a guance e mento:
`assets/art/creatures/squonk/scripts/01_lacrime_piatte.py` le appiattisce sulla pelle (11 gocce, 849 vertici) senza toccare
le UV, cosi' la lacrima dipinta resta. **Resta un rilievo leggero sotto gli occhi**, che si vede nel clay: la normal map
e' cotta dalla base con le gocce. `02_separa_facce_coplanari.py` toglie poi le 5 coppie di facce sovrapposte nate dallo
smoothing.

**Pelle, verruche, zoccoli.** Pieghe profonde, verruche e nei vengono dalla base e si leggono nella normal a 4096:
`squonk_primo_piano_pelle.jpg`; zoccoli in `squonk_primo_piano_piedi_{34,fronte}.jpg`.

Render: `squonk_stile_c_34.jpg` (camera calibrata), `_laterale.jpg`, `_cedardeep.jpg`, `_scala_umana.jpg` (figura di 1,70 m).
Contorno a inchiostro sottile, seppia #4A3021. Nessuna parte rompibile, nessun emissivo.
