# Rilievo vero delle superfici: guida di lettura

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [superfici](../../tecniche/superfici.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026. Domanda: come dare profondità, contorno e ombre proprie a terra, roccia, corteccia, muri e tetti in
Godot 4.7.2, su una GTX 1660 Super in QHD, partendo da mappe di altezza.

| Documento | Tema | Che cosa ne abbiamo preso |
|---|---|---|
| [1-rilievo-nel-pixel.md](1-rilievo-nel-pixel.md) | attraversare il rilievo nello shader: parallasse, coni, gusci curvi, ray tracing | ricerca lineare corta + secante; oltre 12 cm serve geometria |
| [2-geometria-spostata.md](2-geometria-spostata.md) | spostare geometria vera: anelli, Terrain3D, mesh adattive, limiti di Godot | anello attorno al protagonista; pezzi scolpiti con triangoli dove servono |
| [3-luce-e-filtro.md](3-luce-e-filtro.md) | ombre d'orizzonte, cavità, filtro con la distanza | orizzonti a 8 direzioni in due texture |

**Che fonti ci sono.** Articoli scientifici (SIGGRAPH, HPG, JCGT, arXiv), presentazioni di studi (GDC), documentazione e
sorgenti di Godot 4.7.2 e Terrain3D 1.1.0, blog tecnici. L'elenco con i link è in fondo a ogni documento, con ciò che si trova
in ciascuna fonte e se è stata aperta davvero o vista solo nel riassunto. I numeri "nostri" sono prove fatte qui in Python.

**Correzioni nate dai prototipi** (`prototypes/rilievo-vero/`):
- documento 2, §9: `ArrayMesh.shadow_mesh` più grossa **non** va usata, perché Godot la usa anche nel pre-passaggio di profondità
  e l'immagine si buca. Serve un nodo a parte che fa solo ombra.
- documento 1, §2.3: i coni non convengono da noi, 12-16% di letture in più con altezze lisce.
- documento 2, §3: in Terrain3D la scala per texture si ferma a 2, quindi "globale 0,05" da solo non basta.
