# Tarantasio: dalla base Higgsfield allo stile c

> **Superato il 22/12/2026.** Il modello in gioco nasce dalla base nuova (`tarantasio_tavola_multivista.jpg`): vedi `assets/art/creatures/tarantasio/README.md`.
> Quanto segue documenta la prima versione e le immagini `*_stile_c_*`.

Boss di Stillmere. Tavola comune: `../tarantasio_humbaba_tavola_stile_c.jpg`.

| | |
|---|---|
| Base | Hunyuan 3D v3 da `tarantasio_riferimento_higgsfield.jpg`, 199.536 tris, coda arrotolata di lato |
| Ritocco | `assets/art/creatures/tarantasio/scripts/01_distendi.py`: coda distesa dietro il corpo (sezione e profilo conservati), tronco allungato del 30% tra le zampe anteriori e posteriori (testa e zampe non deformate), lunghezza 28 m, zampe sul piano |
| Misure finali | 28,0 m dal muso alla coda, 8,2 m al punto piu' alto (la testa), 5,9 m di larghezza; garrese 7,55 m |
| LOD0 / LOD1 | 59.876 / 29.938 tris (`tarantasio.glb`, `tarantasio_LOD1.glb`) |
| Pipeline | 61,5 s (ritocco 3,5 s, bake CPU 21 s), in parallelo con Ḫumbaba |
| QA / export Godot | PASS / PASS (anche il LOD1) |
| IoU sul riferimento | base grezza 0,85; finale 0,73: il calo e' voluto, la sagoma e' stata distesa e allungata rispetto al riferimento tozzo |

**Proporzione.** Lunghezza/garrese = 3,7:1, non 7-8:1. Il riferimento ha l'avantreno sollevato: spalle e collo stanno
gia' a circa 7,5 m, e allungare il tronco e distendere la coda non basta senza riposare l'animale. Per arrivare a 7-8:1
serve abbassare collo e spalle, cioe' rimettere in posa le zampe anteriori: e' lavoro da rig (la posa di riposo del boss),
non da ritocco di mesh. Con il rig il collo si potra' abbassare fino alla "testa a 3 m sul pelo dell'acqua" del level design.

**Fiato giallo.** La mesh e' un pezzo unico (nessun frammento staccato). Il giallo sul muso sono i barbigli, presenti anche
nel riferimento: non e' fiato.

Render: `tarantasio_stile_c_34.jpg`, `_laterale.jpg`, `_stillmere.jpg` (palette di Stillmere), `_scala_umana.jpg`
(figura di 1,70 m accanto alle zampe anteriori). Fatti con `tools/creature_pipeline/blender/style_c_render.py --palette stillmere --human`.
