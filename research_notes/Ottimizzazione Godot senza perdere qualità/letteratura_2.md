# Seconda passata di letteratura: tecniche per alleggerire senza perdita visibile

Scopo: letteratura su rendering real-time (JCGT, I3D, HPG, GPU Gems, GDC) per il progetto Godot 4.7 Forward+, GTX 1660 Super 6 GB, 1080p, 60 fps. Problemi di riferimento: (a) VRAM piena a Stillmere per texture uniche; (b) molte draw call e hitch con erba, canne e vegetazione in Eight Vales e Pianure; (c) costo di acqua e ombre; (d) gorge di Eight Vales a 16,9 ms.

## Come leggere le etichette

- [V] letto nella fonte. Attenzione: il tool di lettura restituisce un riassunto di una pagina o di un PDF prodotto da un modello piccolo, non il testo grezzo. I numeri citati sono quelli riportati dal riassunto e vanno ricontrollati nel PDF prima di usarli in un documento.
- [N] solo titolo, indice o pagina di presentazione letta.
- [I] inferenza nostra.

## Cosa non ho trovato

- JCGT: la ricerca "jcgt grass vegetation" non ha restituito articoli JCGT pertinenti. Nessuna voce letta.
- I3D 2024 e HPG 2025: nessuna voce pertinente trovata con le ricerche fatte. Restano da cercare in una terza passata con titoli precisi.
- GPU Gems capitoli 6 e 16 (alberi e Crysis): compaiono nei risultati ma non sono stati letti.
- Nessun host è stato rifiutato dal proxy in questa passata. Nessun tentativo è stato ripetuto.

## Fonti lette

### L-A. Instant Animated Grass (Habel, Wimmer, Jeschke, 2007)
- Venue: TU Wien, preprint. Anno da riferimenti interni, non dalla pagina [N].
- Link: https://www.cg.tuwien.ac.at/research/publications/2007/Habel_2007_IAG/Habel_2007_IAG-Preprint.pdf
- Accesso: letto [V].
- Tecnica: fili d'erba come billboard a slice definiti nel fragment shader, con early exit. Il vento deforma le coordinate della texture, non i vertici. Il paper dice che il costo è indipendente dalla densità dell'erba; misura circa 140 fps a 1024x768 su hardware del 2007.
- Problema: (b). Lossy: il billboard è un'approssimazione della geometria.
- Effort in Godot: giorni, shader spaziale personalizzato.
- Esempio Godot: non verificato [N].

### L-B. Interactive Grass Rendering Using Real-Time Tessellation (Jahrmann, Wimmer, TU Wien, circa 2013)
- Link: https://www.cg.tuwien.ac.at/research/publications/2013/JAHRMANN-2013-IGR/JAHRMANN-2013-IGR-paper.pdf
- Accesso: letto [V]. Venue e anno non dichiarati nel testo; la bibliografia arriva al 2009.
- Tecnica: ogni filo è geometria tessellata, con LOD per distanza, culling gerarchico per patch e istanziamento di una singola patch. Su GTX 680 il paper riporta 55-84 fps con 136 000 - 1 008 000 fili.
- Problema: (b). Lossy per il LOD a distanza.
- Effort in Godot: settimane. Richiede tessellation, che Godot 4.7 non espone in modo semplice [I].
- Esempio Godot: nessuno trovato [N].

### L-C. Responsive Real-Time Grass Rendering for General 3D Scenes (Jahrmann, Wimmer, I3D 2017)
- Venue: I3D 2017, San Francisco. Link: https://www.cg.tuwien.ac.at/research/publications/2017/JAHRMANN-2017-RRTG/JAHRMANN-2017-RRTG-draft.pdf
- Accesso: letto [V] (bozza).
- Tecnica: ogni filo è una curva di Bézier quadratica. I fili sono raggruppati in patch. Il culling è a più livelli: frustum sulla patch, poi orientamento (fili di taglio), frustum e distanza per filo, occlusione con depth texture. Il disegno è indiretto, senza round-trip verso la CPU. Su GTX 780M a 1024x768, scena Nature di 397 881 fili: 123 fps, con circa 125 000 fili su 168 000 visibili scartati. Scena Helicopter di 900 000 fili: 56 fps.
- Problema: (b) e (d). Lossless: frustum, orientamento e indiretto. Lossy: culling per distanza e densità ridotta.
- Effort in Godot: giorni o settimane. Serve compute shader o RenderingDevice; MultiMesh con culling per chunk è la versione più semplice [I].
- Esempio Godot: nessuno trovato [N].

### L-D. Rendering Countless Blades of Waving Grass (Pelzer, GPU Gems, 2004)
- Link: https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-7-rendering-countless-blades-waving-grass
- Accesso: letto [V]. Il capitolo non ha numeri di prestazione.
- Tecnica: ogni oggetto d'erba è tre quad incrociati con texture a più fili. Il vento si calcola nel vertex shader per oggetto, non per cluster sulla CPU: il paper indica che questo riduce le draw call ("few draw calls, perhaps even just one"). Il LOD è una dissolvenza a distanza, non livelli espliciti.
- Problema: (b). Il vento per oggetto nel vertex shader è lossless.
- Effort in Godot: ore, shader spaziale.
- Esempio Godot: non verificato [N].

### L-E. Automatic Image Placement to Provide a Guaranteed Frame Rate (Aliaga, Lastra, SIGGRAPH 1999)
- Link: https://www.cs.purdue.edu/cgvlab/www/resources/papers/Aliaga-SIGGRAPH-1999-Automatic_Image_Placement_to_Provide_A_Guaranteed_Frame_Rate.pdf
- Accesso: letto [V].
- Tecnica: budget di primitive per punto di vista. Un'immagine a layer (LDI) sostituisce un gruppo di geometria lontana, con warping al frame corrente. Il paper riporta circa un decimo della geometria con modelli da 0,85-2 milioni di triangoli, con al massimo 3,8 GB di immagini; la garanzia vale solo per traslazione e imbardata.
- Problema: (b) e (d). Lossy.
- Effort in Godot: settimane, con preprocessing. Non è pratico in Godot 4.7 senza GDExtension [I].
- Esempio Godot: nessuno.

### L-F. Advanced Geometrically Correct Shadows for Modern Game Engines (Story, NVIDIA, slide 2016)
- Link: https://developer.download.nvidia.com/gameworks/events/GDC2016/jstory_hfts.pdf
- Accesso: letto [V] (solo slide; testo breve, senza numeri in ms).
- Tecnica: Hybrid Frustum Traced Shadows. Le ombre tracciate per frustum (dure, vicino al contatto) si mescolano con PCSS (morbide) tramite un fattore basato sulla distanza del bloccante. Il frustum tracing si applica solo alla prima cascata.
- Problema: (c). Lossy rispetto a PCSS: cambia la penombra.
- Effort in Godot: settimane, shader e pipeline di luce. Non esiste nel renderer 4.7 [I].
- Esempio Godot: nessuno.

### L-G. Compact Precomputed Voxelized Shadows (Sintorn, Kampe, Olsson, Assarsson, ACM TOG 33(4), 2014)
- Link: https://www.cse.chalmers.se/~d00sint/CompressedShadowsPreprint.pdf
- Accesso: letto [V] (preprint).
- Tecnica: la shadow map viene convertita in un octree di visibilità sparso e poi compresso in DAG. Il paper riporta una compressione di oltre tre ordini di grandezza per scene chiuse, e un filtro 9x9 in 0,43 ms contro 0,52 ms per PCF hardware a 1080p, sull'hardware del test.
- Problema: (c) e (a). Lossless sui dati, ma vale solo per luci e geometria statiche. Non copre il sole dinamico.
- Effort in Godot: molto alto, ricerca. L'idea più vicina applicabile è precalcolare le ombre statiche in lightmap [I].
- Esempio Godot: nessuno.

### L-H. Real-Time Rendering and Animation of Vegetation (Habel, TU Wien, circa 2007-2010)
- Link: https://www.cg.tuwien.ac.at/research/publications/2010/Habel_RAV_2010/Habel_RAV_2010-paper.pdf
- Accesso: letto [V]. Nessun numero di prestazione.
- Tecnica: foglie da scansione e BSSRDF per la translucenza; vento come campo stocastico FFT, applicato con gerarchia di spostamenti nel vertex shader.
- Problema: (b), in secondo piano. Riferimento teorico più che una tecnica da applicare subito.

### L-I. Procedural grass rendering (AMD GPUOpen, Oberberger et al., 2024)
- Link: https://gpuopen.com/learn/mesh_shaders/mesh_shaders-procedural_grass_rendering/
- Accesso: letto [V] per circa il 90% del testo; la parte finale non è stata letta.
- Tecnica: un thread group di mesh shader genera una patch d'erba. Ogni filo è una curva di Bézier; con la distanza il numero di fili scende e quelli rimasti si allargano. Limite: 256 vertici per patch, 32 fili.
- Problema: (b). Lossy a distanza.
- Effort in Godot: alto. Mesh shader non sono disponibili in Godot 4.7 senza GDExtension [I].

### L-J. Interactive Wind and Vegetation in God of War (Feeley, GDC 2019)
- Link: https://gdcvault.com/play/1026036/Interactive-Wind-and-Vegetation-in
- Accesso: solo abstract [N]. La lezione è a pagamento. Temi dichiarati: vento 3D, erba reattiva, card-cluster LOD e shadow proxy, texture flood-fill con mip.
- Problema: (b) e (c). Da cercare in un'altra fonte gratuita.

## Note di sintesi

- La maggior parte delle tecniche per erba e vegetazione è lossy a distanza. Le parti lossless sono: vento per oggetto nel vertex shader (L-D), culling per frustum e orientamento (L-C) e disegno indiretto.
- Per le ombre (c), nessuna fonte letta dà un'opzione lossless applicabile in Godot 4.7. Le fonti più forti (HFTS, compressione) richiedono ricerca o GDExtension.
- Per (a), le fonti lette non trattano lo streaming di texture. Il riferimento è da cercare (virtual texturing, shading atlas streaming, arXiv 1005.3163 solo come link [N]).
