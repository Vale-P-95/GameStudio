# La testa unica di Wren (22/12/2026)

**Tutti i vestiti, anche futuri, usano la stessa testa**: stessa forma, scala e texture. Richiesta di Valerio del 22/12/2026: un solo volto, identico o quasi al concept approvato (variante H, D-047). Un vestito nuovo non porta mai un volto suo: si monta questa testa con `mount_head.py`.

La testa finita (`wren_testa_definitiva.glb`, 23 MB) e il collo di riferimento per il vestito di base (`base_collo_cedar.glb`) stanno in `/mnt/project-files/wren-testa/`, fuori da Git LFS (REGOLE §4.11).

## Rapporto con la regola "Volto dalla base" (REGOLE §3.10)

La base viene da Higgsfield (tavola multivista Seedream, poi Hunyuan 3.1 Pro da quattro viste; job e prompt nel registro degli asset) e **il concept non è mai proiettato sulla texture**. Restano però ritocchi che la regola di solito esclude: naso e proporzioni rimodellati, sopracciglia, ciglia, linea della bocca, lentiggini e tinta della pelle ridisegnate. Sono serviti perché Valerio ha chiesto un volto identico al concept. È un'eccezione per Wren, non un metodo per le creature.

## Ordine degli script

Ogni script legge il GLB del precedente: `blender -b --python <script> -- <ingresso.glb> <uscita.glb> [altro]`.

| # | Script | Cosa fa | Altro |
| --- | --- | --- | --- |
| 1 | `shape_head.py` | Proporzioni e naso, dalla tavola multivista | |
| 2 | `match_concept.py` | Forma, dalle tre viste del concept | `camere.json` |
| 3 | `paint_head.py` | Tinta, sopracciglia, bocca, lentiggini | legge `tratti.json` |
| 4 | `eyes_head.py` | Occhi modellati: bulbo, iride, pupilla, riflesso, palpebre; texture propria da 2048 | |
| 5 | `locks_head.py` | Contorno della chioma e ciocche | `camere.json` |
| 6 | `lighten_head.py` | Versione per il gioco: circa 100.000 triangoli, più 6.000 degli occhi e 9.000 delle ciocche | |
| 7 | `tools/blender/pad_textures.py` | Riempie i texel vuoti fuori dalle isole UV | |
| 8 | `face_island.py` | Il viso in una sola isola UV, invece di migliaia di pezzetti | `camere.json` |
| 9 | `tools/blender/pad_textures.py` | Di nuovo, sulle texture nuove | |
| 10 | `mount_head.py` | Monta la testa su un vestito | `<vestito> <testa> <uscita> <look> [collo di riferimento]` |
| 11 | `../fix_hands.py` | Mani e braccia sulle ossa (README di Wren) | `index,middle+ring,pinky` per scriven, `--cuff` per cold |
| 12 | `tools/blender/pad_textures.py` | Sul vestito finito | |

`camere.json` contiene gli angoli misurati sulle tre viste del concept, `tratti.json` la forma di sopracciglia, ciglia e bocca.

`align.py`, `graft.py`, `brow_colour.py`, `seal_collar.py` e `head_views.py` sono il metodo del 21/12 (una testa diversa per ogni vestito): preparano ancora il corpo prima del passo 10 (`graft.py`, `../fix_arm_weights.py`, `seal_collar.py`, `../clean_hidden_paint.py`, `../fix_coat_weights.py`), ma la loro testa viene sostituita. Le opzioni per ogni vestito sono nella storia di questo file (PR 333).

## Controllo

`tools/godot/model_lab/model_lab.py` confronta Blender e Godot con la stessa camera (README nella sua cartella). Testa finita, da sola: fronte media 7,1 e macchie 30,4, tre quarti 5,9 e 15,8 (limiti 16 e 42).

## Limiti noti

- Di profilo la chioma è un po' meno larga e ordinata del concept.
- Piccole tacche dove il collo entra in scriven e narrows, e un dentino scuro accanto alla piega della sciarpa di cold, visibili solo da molto vicino.
