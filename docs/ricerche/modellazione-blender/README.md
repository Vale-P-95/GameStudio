# Tecniche di modellazione in Blender

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [blender](../../tecniche/blender.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026, chiesta da Valerio. **Niente installato o provato.** Non ripete il quinto giro di
[video](../video-youtube/README.md) (cortecce, kit modulari), né [addon](../addon-blender/README.md).

## Che cosa facciamo già (letto nel codice)

- Case e oggetti da script: conci a cuscino, assi smussate, tronchi irregolari (`tools/blender/hollow_plains_house_kit.py`: `stone`, `plank`, `log`).
- Creature e personaggi: base image-to-3D e rifinitura (`tools/creature_pipeline`), isole UV con xatlas.
- Normali pesate solo in `library3d_pieces.py` e `rocks/make_vales_rocks.py`.
- **Nessuno script in `tools/` cuoce da alto a basso** (nessun `selected_to_active`).
- Diversi esportatori GLB scrivono `export_tangents=False`: le tangenti le crea Godot (`ensure_tangents`, attivo nei 1423 file importati, con i LOD automatici).
- Difetti già visti sulle basi generate ([ERRORI.md](../../ERRORI.md)): dita fuse (E-120), viste in ordine sbagliato (E-121), UV sovrapposte (E-123).

## Come si applicano le tecniche

### Spigoli puliti senza triangoli in più (smusso e normali pesate)
- Smusso con metodo di limite `Angle` (solo gli spigoli netti) o `Weight` (a scelta); con 1 segmento e normali pesate basta quasi sempre.
- Normali pesate, modo `Face Area`: le facce grandi decidono la luce e restano piatte. `Weight` 50 è uniforme, sopra 50 pesa di più le facce grandi.
  `Keep Sharp` conserva gli spigoli marcati.
- Il modificatore Smusso può segnare la "forza" delle facce (`Set Strength`), e le normali pesate la usano con `Face Influence`.

### Cuocere il dettaglio di una maglia fitta su una leggera
1. UV sulla maglia leggera, senza isole sovrapposte, con margine tra le isole (evita sbavature di colore).
2. **Triangolare prima di cuocere**; dove c'è uno spigolo duro le UV vanno separate (Polycount).
3. Immagine `Non-Color`, a 32 bit in virgola mobile per le normali (nel video di Ryan King).
4. Cycles, `Selected to Active` (prima le fitte, per ultima la leggera), pochi campioni.
5. `Extrusion` il minimo che toglie le macchie nere (nel video 0,01, poi 0,02 nella scala del suo modello). Senza gabbia i raggi seguono le normali e sbagliano sugli spigoli.
6. Stessa base delle tangenti in cottura e nel gioco (MikkTSpace in Blender e in Godot). Godot consiglia di **esportare le tangenti da Blender** invece di farle creare a lui.

### Rimettere in ordine una base generata (dal video di Stefan 3D AI e dal manuale)
- Generare testa, vestiti e parti a sé dà più dettaglio e meno fusioni; occhi e bocca vanno separati per il viso.
- Buchi su maglia fitta: pennello `Inflate` e poi rimaglia a voxel (nel video 0,02 m); su maglia leggera `F` e dissolvi il bordo.
- `Orientamento facce` per vedere facce interne e buchi.
- Rimaglia `Voxel` crea una maglia chiusa ma cancella le UV; `Remove Disconnected` toglie i pezzetti; `Adaptivity` crea triangoli.
- Riduzione: `Decimate Collapse` (il rapporto conta i triangoli), `Planar` per le superfici piatte.

## Tre prove

| # | Prova | Dove | Guadagno atteso | Come si misura |
|---|---|---|---|---|
| 1 | **Smusso con forza delle facce e normali pesate** sui pezzi delle case | una casa di Cedar Deep | Superfici più pulite con luce radente, costo quasi nullo (i vertici possono crescere agli spigoli netti) | Stessa vista prima e dopo; triangoli e memoria |
| 2 | **Cancello di controllo sulle basi generate**: vertici doppi, bordi aperti, pezzi staccati, UV sovrapposte, facce interne, con la skill `blender-asset-qa`, prima di rifinire | prossimo vestito di Wren o prossima creatura | Meno difetti che arrivano nel gioco | Conteggi prima e dopo; difetti trovati da Valerio |
| 3 | **Da alto a basso per le rocce**, con la ricetta sopra e `export_tangents=True` (skill `blender-texture-baking`) | una parete di Eight Vales | Spigoli e strati leggibili senza triangoli | Confronto da 3 e 20 m; millisecondi e memoria video (texture BC7) |

## Fonti: che cosa ho letto davvero

Lette (le parti sul tema):
- Manuale Blender 5.3: [smusso](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/bevel.html), [normali pesate](https://docs.blender.org/manual/en/latest/modeling/modifiers/normals/weighted_normal.html),
  [cottura](https://docs.blender.org/manual/en/latest/render/cycles/baking.html), [rimaglia](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/remesh.html), [decimazione](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/decimate.html)
- Polycount: [dettagli delle normal map](https://wiki.polycount.com/wiki/Normal_Map_Technical_Details) e [cottura](https://wiki.polycount.com/wiki/Texture_Baking)
- Godot 4.7: [impostazioni d'importazione](https://docs.godotengine.org/en/4.7/tutorials/assets_pipeline/importing_3d_scenes/import_configuration.html)
- [Flusso mid-poly in Unreal 5](https://80.lv/articles/creating-assets-within-the-mid-poly-workflow-in-ue5/) (80.lv)
- Video [cuocere il dettaglio](https://www.youtube.com/watch?v=Zxl38NpPWdo) (Ryan King Art, trascrizione fino a 12:00 e un fotogramma)
- Video [correggere modelli generati](https://www.youtube.com/watch?v=O6G6taj5M14) (Stefan 3D AI, trascrizione fino a 9:00 e un fotogramma)

Solo trovate: [Blender 5.3](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/) (letto l'articolo: porta Loop Tools e Quad Sphere, non cita novità per UV e cottura), manuale dell'esportatore glTF (pagina non trovata all'indirizzo provato).
