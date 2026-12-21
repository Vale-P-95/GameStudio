# Curupira: dalla base Higgsfield allo stile c

Piccolo guardiano della foresta di Cedar Deep. Tavola comune: `../leshy_curupira_tavola_stile_c.jpg`.

| | |
|---|---|
| Base | Hunyuan 3D v3 da `curupira_riferimento_higgsfield.jpg`, 195.820 tris |
| Misure | 0,9 m di altezza |
| LOD0 | 79.672 tris: corpo 78.968 piu' i due occhi (piedi girati sulla mesh grezza prima della riduzione) |
| LOD1 / LOD2 | 40.188 / 16.496 tris (`curupira_LOD1.glb`, `curupira_LOD2.glb`, occhi compresi) |
| Pipeline | 1,0 min (bake CPU) |
| Texture | 4096 px: colore, normal, roughness e AO cotte dalla base grezza; testa a 3,5 volte i texel del corpo |
| QA / export Godot | PASS / PASS, anche LOD1 e LOD2 (dopo il ritocco 02) |
| IoU sul riferimento | 0,81 (base grezza 0,80; misurata sulla versione PR 220, la sagoma non cambia) |

**Piedi rivolti all'indietro**, il tratto del canone: nel riferimento sono normali. `assets/art/creatures/curupira/scripts/01_piedi_indietro.py`
gira ogni piede di 180 gradi attorno a un asse verticale al centro della caviglia: sotto i 5,5 cm la rotazione e' rigida, tra 5,5
e 12,5 cm l'angolo sale con continuita' (smoothstep), su una fascia suddivisa una volta. La mesh resta chiusa (0 spigoli di
bordo). Talloni in avanti, dita indietro: si legge nel laterale e in `curupira_primo_piano_piedi_{laterale,34}.jpg`.
La caviglia, torta di 180 gradi, mostra qualche piega da vicino.

**Z-fighting.** La base aveva 14 coppie di triangoli sovrapposti, salite a 41 con la torsione. `02_separa_facce_coplanari.py` sposta di
1,5 mm il triangolo piu' piccolo di ogni coppia, senza aprire buchi: dopo 3 passate ne restano 0 e il QA passa.

**Volto e occhi.** Occhi ambra puliti, pupille leggibili, denti turchesi come nel riferimento; nessun ritocco necessario.
Primi piani: `curupira_primo_piano_volto_{fronte,34}_{stile_c,clay}.jpg`. Nessuna parte rompibile, nessun emissivo.

Render: `curupira_stile_c_34.jpg` (camera calibrata sul riferimento), `_laterale.jpg`, `_cedardeep.jpg`, `_scala_umana.jpg` (figura di 1,70 m).

## Standard di dettaglio del 21/12/2026

Rifatto da capo con `creature_pipeline.py` e i nuovi default (vedi `docs/tools/creature-pipeline.md`, "Standard di
dettaglio"): circa 80.000 triangoli invece di 30.000, bake a 4096 con AO dalla mesh grezza, testa a 3,5 volte i texel del corpo,
LOD1 al 50% e LOD2 al 20%. Gli occhi sono bulbi separati (`curupira_Occhio_L`/`_R`, materiale `M_Curupira_Occhi`, texture
`T_Curupira_Occhi.png`) fatti con `tools/creature_pipeline/face_pass.py`: iride ambra (#E0A526), posizione data a mano, pupilla netta, riflesso e palpebra, niente
emissivo. Contorno a inchiostro molto piu' sottile (circa un terzo), seppia `#4A3021`, sul viso a 0,3 dello spessore.
Prima e dopo: `curupira_prima_dopo.jpg` (a sinistra la versione della PR 220).

I piedi all'indietro sono il tratto del mito (il curupira confonde chi segue le sue orme): `01_piedi_indietro.py` ora e' un
ritocco della pipeline sulla mesh grezza (`touchups` nel TOML), cosi' il bake combacia.
