# Cortecce

Una corteccia nasce da una ricetta in [barks.json](barks.json) e finisce su un albero in tre passi.

1. **Scansioni libere** (una volta sola): `python tools/art/bark/fetch_scans.py /tmp/bark_scans`. Serve solo l'altezza, come grana finissima.
2. **Texture:** `python tools/art/bark/make_bark.py assets/art/3d/environments/trees/textures/bark oak_plains --size 2048`. Colore con l'altezza nell'alfa, normale, misure in metri e `.import` già in BC7. `moss` rifà i cuscini di muschio comuni; `--sheet foglio.jpg` disegna una tavola di controllo.
3. **Albero:** `python tools/blender/trees/make_tree.py oak <cartella> --seed 1 --name tree_oak_a --bark oak_plains` (conifere: `make_conifer.py`). Il rilievo viene inciso nel tronco del primo livello di dettaglio. Poi si aggiunge il modello a `textures/bark/barks.json`: `models` dice quale corteccia porta, `looks` quanto muschio e quale luce.

Prima del commit importa il progetto con Godot e salva i `.import` che riscrive: la CI vuole la riga `uid`.

Servono `numpy scipy numba opencv-python-headless pillow` e, per l'albero, Blender o `bpy`.

## Ricetta
- `kind`: `furrowed` (placche spaccate), `stringy` (strisce sovrapposte), `smooth` (pelle liscia con strappi).
- Misure in **metri**: `tile` larghezza, `plate` placca, `relief` profondità, `fibre` fibra.
- `like`: parte da un'altra ricetta e cambia solo ciò che scrivi. È il modo più rapido per una variante.
- `tones`, `second`, `under`, `floor`, `lichen`, `wet`, `char`: colori, licheni, bagnato, bruciato.

Controllo prima e dopo: `tools/godot/bark_stage.tscn -- <cartella> tree_oak_a:oak`. Quale corteccia va a quale terra: [design/art/cortecce-per-terra.md](../../../design/art/cortecce-per-terra.md).
