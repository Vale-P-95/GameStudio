# Fonti: ottimizzazione Godot 4.7 senza perdita di qualità

Elenco delle fonti citate nelle note di ricerca (`letteratura.md`, `godot_docs_sorgenti.md`, `renderer_vram.md`, `cpu_mondo_aperto.md`, `asset_misure.md`). Data: 2026-12-23.

Totale: 67 riferimenti. Scaricati: 33 (in `/mnt/project-files/ricerche/biblioteca/ottimizzazione/`, fuori dal repository). Solo link: 33. A pagamento: 1.

Il file di lettura guidata con le cartelle e le sezioni da leggere è `/mnt/project-files/ricerche/biblioteca/ottimizzazione/README.md`. Il file macchina è `/mnt/project-files/ricerche/biblioteca/ottimizzazione/INDICE.csv`.

Le note citano anche due file interni del repository (`docs/tech/ottimizzazione-godot-gtx1660.md`, `docs/ERRORI.md`). Non sono fonti esterne e non sono contate qui.

## renderer

### D01. 3D lights and shadows (Godot 4.7 docs)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7 (sorgente RST)
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/lights_and_shadows.html
- Copre: limiti luci per renderer; directional, omni, spot, area; shadow atlas; dimensione ombre; filtri; 16/32 bit; distance fade; PCSS
- Utile per: VRAM Stillmere (atlas e mappe ombra); gorge 16.9 ms (costo ombre e luci)
- Inizio lettura: Shadow atlas (riga 486); Balancing performance and quality (537); Light/shadow distance fade (596)

### D02. Reducing stutter from shader (pipeline) compilations

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/performance/pipeline_compilations.html
- Copre: precompilazione pipeline da 4.4; ubershader; shader baker da 4.5; funzioni che causano ricompilazione in gioco; monitor
- Utile per: draw call/hitch Eight Vales e Pianure (hitch shader)
- Inizio lettura: Pipeline precompilation monitors (79); Pipeline precompilation features (139); Shader baker (227)

### D03. Renderers

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/rendering/renderers.html
- Copre: confronto Compatibility, Mobile, Forward+; costo base e di scaling; funzioni per renderer
- Utile per: gorge 16.9 ms (scelta renderer e funzioni); VRAM Stillmere
- Inizio lettura: Tabelle di confronto funzionalita e costo base/scaling

### D04. Environment and post-processing

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/environment_and_post_processing.html
- Copre: SSR, SSAO, SSIL, SDFGI, glow, volumetric fog, tonemap, DoF; impostazioni di qualita in Project Settings
- Utile per: gorge 16.9 ms (effetti a schermo, costo GPU)
- Inizio lettura: Screen-Space Reflections (336); SSAO (386); SSIL (495); SDFGI (566); Volumetric Fog (808)

### D05. Volumetric fog

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/volumetric_fog.html
- Copre: nebbia volumetrica Forward+: volume size, volume depth, filtro, noise 3D
- Utile per: gorge 16.9 ms (nebbia volumetrica costosa); parita visiva (la nebbia cambia l'aspetto)
- Inizio lettura: Proprieta Volume Size, Volume Depth, Use Filter (verificare i titoli nel file)

### D06. Using SDFGI

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/global_illumination/using_sdfgi.html
- Copre: SDFGI: costo, Use Occlusion, Bounce Feedback, Cascades, Probe Ray Count, Frames To Converge, Use Half Resolution
- Utile per: gorge 16.9 ms (GI costosa su GPU); hitch da attivazione a runtime
- Inizio lettura: Sezione su costo e impostazioni di Environment e Project Settings

### D07. Using VoxelGI

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/global_illumination/using_voxel_gi.html
- Copre: VoxelGI: costo GPU, Subdiv, Quality (4 o 6 taps), Use Half Resolution, limite di blend
- Utile per: gorge 16.9 ms; VRAM Stillmere (dati voxel in memoria)
- Inizio lettura: Introduzione e proprieta Subdiv e Quality

### D08. Using LightmapGI

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/global_illumination/using_lightmap_gi.html
- Copre: lightmap baked: bake, UV2, bake mode Static, limiti (non dinamico)
- Utile per: gorge 16.9 ms (illuminazione senza costo runtime); parita visiva (perde luci dinamiche sugli oggetti baked)
- Inizio lettura: Sezioni di bake e impostazioni di qualita

### L02. Fast as Hell: idTech8 GI (SIGGRAPH 2025 Advances)

- Autore: John Sousa (id Software)
- Anno: 2025
- Tipo: course slides, SIGGRAPH Advances (PDF)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: advances.realtimerendering.com non raggiungibile
- Link: https://advances.realtimerendering.com/s2025/content/SOUSA_SIGGRAPH_2025_Final.pdf
- Copre: GI di idTech8; note: pensata per hardware di fascia alta, contenuto non letto nelle note
- Utile per: gorge 16.9 ms (solo come riferimento, non applicabile direttamente alla 1660 Super)
- Inizio lettura: Non letto nelle note: solo abstract

### L03. Stochastic Tile-Based Lighting in HypeHype (SIGGRAPH 2025 Advances)

- Autore: autori non indicati nelle note
- Anno: 2025
- Tipo: course notes, SIGGRAPH Advances (PDF)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: advances.realtimerendering.com non raggiungibile
- Link: https://advances.realtimerendering.com/s2025/content/s2025_stb_lighting_v1.1_notes.pdf
- Copre: illuminazione stocastica a tile per molte luci
- Utile per: gorge 16.9 ms (molte luci); VRAM non rilevante
- Inizio lettura: Non letto nelle note: solo abstract

### L04. MegaLights: Stochastic Direct Lighting (SIGGRAPH 2025 Advances)

- Autore: Epic Games (autori non indicati nelle note)
- Anno: 2025
- Tipo: course slides, SIGGRAPH Advances (PDF)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: advances.realtimerendering.com non raggiungibile
- Link: https://advances.realtimerendering.com/s2025/content/MegaLights_Stochastic_Direct_Lighting_2025.pdf
- Copre: illuminazione diretta stocastica con molte luci; pensata per console e hardware alto
- Utile per: gorge 16.9 ms (come riferimento; non applicabile alla 1660 Super secondo le note)
- Inizio lettura: Non letto nelle note: solo abstract

### L23. Global shader uniforms buffer_size (issue Godot #85374)

- Autore: autori dell'issue su GitHub
- Anno: n.d.
- Tipo: issue di progetto open source
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: pagina HTML di issue non prioritaria; soluzione finale non confermata
- Link: https://github.com/godotengine/godot/issues/85374
- Copre: limite del buffer delle variabili di shader globali (65536, 16384, 4096)
- Utile per: hitch e memoria condivisa (E-41 e E-50 del repository)
- Inizio lettura: Discussione sul warning e sul default

## mondo-aperto

### D09. Occlusion culling

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/occlusion_culling.html
- Copre: occlusion culling con OccluderInstance3D; bake; simplification; BVH; cosa non viene considerato (MultiMesh, particelle, CSG)
- Utile per: draw call/hitch Eight Vales e Pianure; gorge 16.9 ms (interni e zone dense)
- Inizio lettura: Performance considerations (216); Avoid moving OccluderInstance3D nodes during gameplay (232); Automatically baking occluders (117)

### D10. Visibility ranges (HLOD)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/visibility_ranges.html
- Copre: visibility range begin/end con margini; fade mode disabled, self, dependencies; visibility parent per HLOD; materiali semplici a distanza
- Utile per: draw call/hitch Eight Vales e Pianure (LOD manuale); parita visiva (pop-in o alpha)
- Inizio lettura: Fade mode (99); Configuration tips (193); Use dithering for LOD transitions (225)

### D11. Optimization using MultiMeshes

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale (marcata outdated nel sorgente)
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/performance/using_multimesh.html
- Copre: MultiMesh: un draw per milioni di oggetti; nessun culling per istanza; visible_instance_count; server diretti per migliaia
- Utile per: draw call/hitch Eight Vales e Pianure (vegetazione)
- Inizio lettura: Pagina breve, leggere per intero; verificare il codice GDScript perche outdated

### D12. Using MultiMeshInstance3D

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale (marcata outdated nel sorgente)
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/using_multi_mesh_instance.html
- Copre: uso pratico di MultiMeshInstance3D nella scena
- Utile per: draw call/hitch Eight Vales e Pianure
- Inizio lettura: Pagina breve, leggere per intero; verificare il codice perche outdated

### D13. Background loading

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/io/background_loading.html
- Copre: ResourceLoader.load_threaded_request, get_status, get; use_sub_threads puo rallentare il thread principale
- Utile per: draw call/hitch Eight Vales e Pianure (streaming Pianure)
- Inizio lettura: Tutta la pagina (circa 3,5 KB); riga su use_sub_threads

### D14. Optimization using Servers

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/performance/using_servers.html
- Copre: uso diretto dei server (RenderingServer); costo di lettura dai server che blocca il thread di rendering
- Utile per: draw call/hitch Eight Vales e Pianure (CPU); gorge 16.9 ms
- Inizio lettura: Servers (37); Getting data from the servers (332); regola di non leggere dai server ogni frame

### D15. Vertex animation (indice)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: indice di sezione
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/performance/vertex_animation/index.html
- Copre: indice della sezione animazione per vertex shader
- Utile per: draw call/hitch (folle lontane)
- Inizio lettura: Solo indice: aprire le due pagine successive

### D16. Animating thousands of fish

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/performance/vertex_animation/animating_thousands_of_fish.html
- Copre: animazione in vertex shader senza ossa; formati dati colore Byte e Float (Byte puo dare artefatti)
- Utile per: draw call/hitch (folle e NPC lontani)
- Inizio lettura: Formati Byte e Float; costo di aggiornamento transform per istanza

### D17. Controlling thousands of fish

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/performance/vertex_animation/controlling_thousands_of_fish.html
- Copre: controllo logico di molte istanze animate con MultiMesh
- Utile per: draw call/hitch (folle lontane)
- Inizio lettura: Sezione di controllo per istanza

### D18. Mesh level of detail (LOD)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/3d/mesh_lod.html
- Copre: generazione e configurazione di LOD mesh in import; confronto visivo e prestazioni; uso con MultiMesh
- Utile per: gorge 16.9 ms e draw call (LOD automatico); parita visiva (LOD cambia la geometria: richiede approvazione)
- Inizio lettura: Generating mesh LOD (67); Comparing mesh LOD visuals and performance (106); Configuring mesh LOD (133)

### L01. Raytracing the world of Assassin's Creed Shadows (SIGGRAPH 2025 Advances)

- Autore: Ubisoft (Leblanc, Conte; nomi completi non nelle note)
- Anno: 2025
- Tipo: course slides, SIGGRAPH Advances in Real-Time Rendering (PDF)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: advances.realtimerendering.com non raggiungibile
- Link: https://www.advances.realtimerendering.com/s2025/content/Advances%202025%20-%20Raytracing%20the%20world%20of%20Assassin's%20Creed%20Shadows.pdf
- Copre: culling delle istanze per angolo solido con time-slicing; soglia; alpha-test semplificato al 60 percento del costo
- Utile per: draw call e CPU a Eight Vales e Pianure (istanze); gorge 16.9 ms
- Inizio lettura: Slide 34 (culling per angolo solido). Da scaricare a mano quando il dominio e raggiungibile

### L06. Plants, Polygons and Pixels: Large-Scale Vegetation Rendering in Godot

- Autore: Karl Bittner
- Anno: 2025 (11 novembre 2025)
- Tipo: talk di conferenza (video), GodotFest 2025
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: media.ccc.de non raggiungibile; licenza CC BY 4.0 secondo le note
- Link: https://media.ccc.de/v/godotfest2025-plants-polygons-and-pixels-large-scale-vegetation-rendering-in-godot
- Copre: pipeline asset per erba e alberi (EZTree, Blender), billboard da foto, scatter su dati geografici, LOD e impostor per mondi aperti
- Utile per: draw call e vegetazione Eight Vales e Pianure; gorge 16.9 ms
- Inizio lettura: Video: cercare le parti su LOD, impostor e billboard. Nessun codice pubblicato secondo le note

### L15. Terrain3D: Tips

- Autore: Terrain3D team (TokisanGames)
- Anno: n.d. (documentazione citata come v1.2.0; il repository usa 1.1.0)
- Tipo: documentazione di add-on
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: terrain3d.readthedocs.io non raggiungibile
- Link: https://terrain3d.readthedocs.io/en/latest/docs/tips.html
- Copre: frustum culling del terreno a piu mesh; cambio del numero di DirectionalLight3D e ricompilazione; update_maps; cull_disabled
- Utile per: gorge 16.9 ms (terreno); hitch (ricompilazione shader da luci)
- Inizio lettura: Sezioni su luci direzionali e backface culling

### L16. OpenVAT adds VAT encoding to Blender (articolo)

- Autore: Digital Production (autore non indicato)
- Anno: 2025 (1 luglio 2025)
- Tipo: articolo di rivista online
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: digitalproduction.com non raggiungibile
- Link: https://digitalproduction.com/2025/07/01/openvat-adds-vat-encoding-to-blender-real-time-asset-ready.md
- Copre: codifica di animazioni in vertex animation texture per uso in tempo reale
- Utile per: folle lontane (draw call e CPU)
- Inizio lettura: Panoramica del flusso VAT

### L17. OpenVAT (estensione Blender)

- Autore: autore non indicato nelle note
- Anno: n.d.
- Tipo: pagina di estensione (Blender Extensions)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: extensions.blender.org non raggiungibile
- Link: https://extensions.blender.org/add-ons/openvat/
- Copre: export VAT da Blender per uso in tempo reale
- Utile per: folle lontane (draw call e CPU)
- Inizio lettura: Documentazione dell'estensione

### L18. Background Loading Stalls/Stuck (thread del forum Godot, t/104045)

- Autore: autori del forum
- Anno: n.d.
- Tipo: forum (thread)
- Stato: solo link
- Provenienza: link citato nelle note, non letto: forum.godotengine.org non raggiungibile
- Link: https://forum.godotengine.org/t/background-loading-stalls-stuck/104045
- Copre: segnalazioni di stallo del caricamento in background (solo titolo letto)
- Utile per: hitch Pianure (streaming)
- Inizio lettura: Non letto nel dettaglio

### L19. Background loading freezing main thread (thread del forum Godot, t/54782)

- Autore: autori del forum
- Anno: n.d.
- Tipo: forum (thread)
- Stato: solo link
- Provenienza: link citato nelle note, non letto: forum.godotengine.org non raggiungibile
- Link: https://forum.godotengine.org/t/background-loading-freezing-main-thread/54782
- Copre: blocco del thread principale durante il caricamento (solo titolo letto)
- Utile per: hitch Pianure (streaming)
- Inizio lettura: Non letto nel dettaglio

### L21. Looking for help implementing a VAT animation (thread del forum Godot, t/59028)

- Autore: autori del forum
- Anno: n.d.
- Tipo: forum (thread)
- Stato: solo link
- Provenienza: link citato nelle note, non letto: forum.godotengine.org non raggiungibile
- Link: https://forum.godotengine.org/t/looking-for-help-implementing-a-vat-animation/59028
- Copre: implementazione VAT in Godot (richieste di aiuto)
- Utile per: folle lontane
- Inizio lettura: Non letto nel dettaglio

### L22. OpenVAT for Godot (thread del forum Godot, t/139440)

- Autore: autori del forum
- Anno: n.d.
- Tipo: forum (annuncio)
- Stato: solo link
- Provenienza: link citato nelle note, non letto: forum.godotengine.org non raggiungibile
- Link: https://forum.godotengine.org/t/openvat-for-godot-animated-multimeshinstance3d-using-vertex-animation-textures/139440
- Copre: nodo OpenVATMultiMeshInstance3D per istanze animate
- Utile per: folle lontane (MultiMesh animato)
- Inizio lettura: Nessuna cifra di prestazione nella pagina

### L25. Occlusion culling (docs Godot 4.8, versione web)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.8)
- Tipo: documentazione ufficiale (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D09 (4.7)
- Link: https://docs.godotengine.org/en/4.8/tutorials/3d/occlusion_culling.html
- Copre: come D09, versione 4.8
- Utile per: vedi D09
- Inizio lettura: Usare D09

### L26. Visibility ranges (docs Godot 4.8, versione web)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.8)
- Tipo: documentazione ufficiale (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D10 (4.7)
- Link: https://docs.godotengine.org/en/4.8/tutorials/3d/visibility_ranges.html
- Copre: come D10, versione 4.8
- Utile per: vedi D10
- Inizio lettura: Usare D10

### L29. Optimization using MultiMeshes (docs Godot 4.4, versione web)

- Autore: Godot Engine contributors
- Anno: 2025 (Godot 4.4)
- Tipo: documentazione ufficiale (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D11 (4.7)
- Link: https://docs.godotengine.org/en/4.4/tutorials/performance/using_multimesh.html
- Copre: come D11, versione 4.4
- Utile per: vedi D11
- Inizio lettura: Usare D11

### L30. Background loading (docs Godot 4.4, versione web)

- Autore: Godot Engine contributors
- Anno: 2025 (Godot 4.4)
- Tipo: documentazione ufficiale (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D13 (4.7)
- Link: https://docs.godotengine.org/en/4.4/tutorials/io/background_loading.html
- Copre: come D13, versione 4.4
- Utile per: vedi D13
- Inizio lettura: Usare D13

## asset

### D19. Importing images

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/assets_pipeline/importing_images.html
- Copre: modi di compressione (Lossless, Lossy, VRAM Compressed, Basis Universal); High Quality BC7; mipmap +33 percento; Detect 3D; normal map RGTC
- Utile per: VRAM Stillmere (formato e mipmap delle texture)
- Inizio lettura: Compress > Mode (170); Compress > High Quality (274); Mipmaps > Generate (375); Detect 3D (134)

### D20. ResourceImporterTexture (classe)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: riferimento API
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/classes/class_resourceimportertexture.html
- Copre: elenco delle proprieta di import delle texture (compress, mipmaps, process)
- Utile per: VRAM Stillmere
- Inizio lettura: Elenco delle proprieta compress/mipmaps; da usare per impostare il preset di import

### D21. meshoptimizer (README)

- Autore: Arseny Kapoulkine (zeux); autore non indicato nelle note, nome dal repository zeux/meshoptimizer
- Anno: n.d.
- Tipo: libreria open source, documentazione (README)
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, branch master (non fissato a un commit)
- Link: https://github.com/zeux/meshoptimizer
- Copre: vertex cache, overdraw, vertex fetch (lossless); quantizzazione e filtri (lossy); codec mesh; decoder 3-6 GB/s
- Utile per: gorge 16.9 ms (GPU vertex stage e overdraw); dimensione dei file (non VRAM)
- Inizio lettura: Sezioni su vertex cache, overdraw, vertex fetch, quantizzazione e codec (cercare i titoli nel README)

### D22. EXT_meshopt_compression (README dell'estensione glTF)

- Autore: Khronos Group (glTF working group); autori non indicati nelle note
- Anno: n.d.
- Tipo: specifica di estensione glTF (README)
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, KhronosGroup/glTF branch main
- Link: https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0/Vendor/EXT_meshopt_compression
- Copre: specifica dell'estensione di compressione meshopt per glTF
- Utile per: Pipeline Blender-glTF-Godot: verificare se l'import Godot 4.7 la supporta (non verificato)
- Inizio lettura: Intero documento (circa 35 KB): sezioni di schema e requisiti

### L20. Compression version of GLB/GLTF is not working (thread del forum Godot, t/94486)

- Autore: autori del forum
- Anno: n.d. (Godot 4.3)
- Tipo: forum (thread)
- Stato: solo link
- Provenienza: link citato nelle note, non letto: forum.godotengine.org non raggiungibile
- Link: https://forum.godotengine.org/t/compression-version-of-glb-gltf-is-not-working/94486
- Copre: GLB con Draco non importato in Godot 4.3; soluzione: riesportare non compresso
- Utile per: pipeline di import mesh compresse (dimensione file)
- Inizio lettura: Non letto nel dettaglio

### L24. EXT_meshopt_compression, pull request 1830 (KhronosGroup/glTF)

- Autore: Khronos Group (autori della PR non indicati nelle note)
- Anno: n.d.
- Tipo: pull request di specifica
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: la specifica vigente e in D22
- Link: https://github.com/KhronosGroup/glTF/pull/1830
- Copre: storia della proposta di estensione meshopt
- Utile per: pipeline di import mesh compresse
- Inizio lettura: Usare D22 per il testo della specifica

### L27. Importing images (docs Godot 4.8, versione web)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.8)
- Tipo: documentazione ufficiale (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D19 (4.7)
- Link: https://docs.godotengine.org/en/4.8/tutorials/assets_pipeline/importing_images.html
- Copre: come D19, versione 4.8
- Utile per: vedi D19
- Inizio lettura: Usare D19

### L33. ResourceImporterTexture (docs Godot 4.3, classe, versione web)

- Autore: Godot Engine contributors
- Anno: 2024 (Godot 4.3)
- Tipo: riferimento API (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D20 (4.7)
- Link: https://docs.godotengine.org/en/4.3/classes/class_resourceimportertexture.html
- Copre: come D20, versione 4.3
- Utile per: vedi D20
- Inizio lettura: Usare D20

## misure

### D23. Performance (classe singleton, monitor)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: riferimento API
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/classes/class_performance.html
- Copre: elenco dei monitor: TIME_PROCESS, RENDER_TOTAL_DRAW_CALLS_IN_FRAME, RENDER_VIDEO_MEM_USED, RENDER_TEXTURE_MEM_USED, PIPELINE_COMPILATIONS_*
- Utile per: VRAM Stillmere (RENDER_VIDEO_MEM_USED); draw call e hitch Eight Vales e Pianure; gorge 16.9 ms (monitor da registrare)
- Inizio lettura: Elenco costanti Performance.* (cercare RENDER_ e PIPELINE_)

### D24. The Profiler

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7 (percorso tutorials/scripting/debug/)
- Link: https://docs.godotengine.org/en/4.7/tutorials/scripting/debug/the_profiler.html
- Copre: profiler CPU di Godot: panoramica, dati misurati, finestre di misura, misura manuale in microsecondi
- Utile per: gorge 16.9 ms (separare CPU da GPU prima di ottimizzare); tutti e tre i problemi
- Inizio lettura: Overview (17); Debugging slow code with the profiler (112); Measuring manually (124)

### L07. NVIDIA FrameView 1.8 User Guide

- Autore: NVIDIA
- Anno: n.d. (guida versione 1.8)
- Tipo: guida utente di strumento (PDF)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: images.nvidia.com non raggiungibile
- Link: https://images.nvidia.com/content/geforce/technologies/frameview/frameview-1-8-user-guide-web-version.pdf
- Copre: misura del frame time: FPS medi, 1 percento e 0,1 percento low; CSV per frame; solo GUI
- Utile per: gorge 16.9 ms (misura del frame time esterna)
- Inizio lettura: Sezioni su metriche di frame e formato CSV

### L08. NVIDIA Nsight Graphics User Guide

- Autore: NVIDIA
- Anno: n.d.
- Tipo: guida utente di strumento (HTML)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.nvidia.com non raggiungibile
- Link: https://docs.nvidia.com/nsight-graphics/UserGuide
- Copre: profiler GPU; compatibilita con GTX 1660 Super da verificare
- Utile per: gorge 16.9 ms (GPU bound o CPU bound); draw call
- Inizio lettura: Da leggere: sezioni di frame profiling e GPU trace

### L09. RenderDoc documentation

- Autore: RenderDoc project
- Anno: n.d.
- Tipo: documentazione di strumento (HTML)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: renderdoc.org non raggiungibile
- Link: https://renderdoc.org/docs/
- Copre: cattura di un singolo frame, lista dei draw call e stato GPU
- Utile per: draw call e overdraw (Eight Vales e Pianure)
- Inizio lettura: Frame capture e event browser

### L10. The highs & lows of frame counting

- Autore: Opinali (handle su Medium)
- Anno: n.d.
- Tipo: articolo blog
- Stato: solo link
- Provenienza: link citato nelle note, non letto: medium.com non raggiungibile (l'articolo e a pagamento o a accesso limitato)
- Link: https://medium.com/@opinali/the-highs-lows-of-frame-counting-ce50e943272b
- Copre: metodologia su percentili e medie del frame time
- Utile per: misure del frame time (protocollo di misura)
- Inizio lettura: Leggere solo se si accede senza bypass di paywall

### L11. Godot 3D optimization guide 2026

- Autore: StraySpark (sito commerciale)
- Anno: 2026
- Tipo: blog commerciale (fonte non ufficiale)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: www.strayspark.studio non raggiungibile; fonte non ufficiale senza benchmark
- Link: https://www.strayspark.studio/blog/godot-3d-optimization-guide-2026
- Copre: opinioni su SSAO, nebbia, SDFGI, PSSM; nessun dato di benchmark
- Utile per: solo ipotesi da verificare
- Inizio lettura: Non usare come fonte di dati

### L12. GDScript typing (blog post)

- Autore: Beep Blog (autore non indicato)
- Anno: 2024 (14 febbraio 2024)
- Tipo: blog
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: beep.blog non raggiungibile; test informale su singola macchina
- Link: https://beep.blog/2024-02-14-gdscript-typing
- Copre: benchmark tipizzazione GDScript (-55 percento su Vector2, un solo run)
- Utile per: script per CPU a scala (tipizzare il codice per frame)
- Inizio lettura: Risultati del test; codice nel repository cariad/gdscript-typed-performance (non letto)

### L13. GDScript progress report: typed instructions

- Autore: Godot Engine team
- Anno: 2020 (ottobre 2020)
- Tipo: articolo ufficiale (progress report)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: godotengine.org non raggiungibile
- Link: https://godotengine.org/article/gdscript-progress-report-typed-instructions
- Copre: istruzioni tipizzate piu veloci del 25-50 percento (debug); fonte pre-Godot 4
- Utile per: script per CPU a scala
- Inizio lettura: Sezione sui numeri di velocita (datata)

### L31. Performance (docs Godot stable, classe, versione web)

- Autore: Godot Engine contributors
- Anno: stable
- Tipo: riferimento API (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D23 (4.7)
- Link: https://docs.godotengine.org/en/stable/classes/class_performance.html
- Copre: come D23
- Utile per: vedi D23
- Inizio lettura: Usare D23

### L32. The Profiler (docs Godot stable, versione web)

- Autore: Godot Engine contributors
- Anno: stable
- Tipo: documentazione ufficiale (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D24 (4.7)
- Link: https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html
- Copre: come D24
- Utile per: vedi D24
- Inizio lettura: Usare D24

## godot-docs

### D25. Optimizing 3D performance

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: documentazione ufficiale
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/performance/optimizing_3d_performance.html
- Copre: panoramica: culling, occlusione, trasparenze, LOD, billboard, instancing automatico (solo Forward+), MultiMesh, luci baked, animazione, large worlds
- Utile per: tutti e tre i problemi (checklist generale)
- Inizio lettura: Culling (9); Level of detail (60); Use automatic instancing (107); Use manual instancing (121); Bake lighting (132)

### D26. Upgrading to Godot 4.5 (guida)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.5)
- Tipo: guida alla migrazione
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/migrating/upgrading_to_godot_4.5.html
- Copre: cambiamenti tra 4.4 e 4.5; rimozione di API di interpolazione fisica
- Utile per: parita visiva (cambi di API e rendering tra versioni)
- Inizio lettura: Cercare le voci di rendering e RenderingServer

### D27. Upgrading to Godot 4.6 (guida)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.6)
- Tipo: guida alla migrazione
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/migrating/upgrading_to_godot_4.6.html
- Copre: glow (blend Screen, intensita 0.3), SSR depth tolerance 0.5, volumetric fog piu luminoso, Jolt default
- Utile per: parita visiva (cambi di default che alterano l'aspetto a parita di progetto)
- Inizio lettura: Voci su glow e SSR; confrontare con la baseline di screenshot

### D28. Upgrading to Godot 4.7 (guida)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: guida alla migrazione
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/tutorials/migrating/upgrading_to_godot_4.7.html
- Copre: roughness_layers 7 a 8; LinearToSRGB non clampato; viewport_set_size; particles_request_process_time
- Utile per: parita visiva (cambi che alterano l'output rispetto alla versione precedente)
- Inizio lettura: Sezione Core e voci rendering

### D29. GeometryInstance3D (classe)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: riferimento API
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/classes/class_geometryinstance3d.html
- Copre: proprieta visibility_range_* (begin, end, margin, fade_mode) e altre proprieta di istanza
- Utile per: draw call Eight Vales e Pianure; gorge 16.9 ms (LOD manuale)
- Inizio lettura: Proprieta visibility_range_*

### D30. Light3D (classe)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: riferimento API
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/classes/class_light3d.html
- Copre: shadow_blur, shadow_bias, shadow_normal_bias, distance_fade_*, light_size (PCSS), light_angular_distance
- Utile per: VRAM Stillmere (dimensioni ombre); gorge 16.9 ms (costo luci)
- Inizio lettura: Proprieta shadow_* e distance_fade_*

### D31. DirectionalLight3D (classe)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: riferimento API
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/classes/class_directionallight3d.html
- Copre: directional_shadow_max_distance, split, blend_splits, pancake, mode PSSM
- Utile per: gorge 16.9 ms (ombre del sole); parita visiva (distanza ombre)
- Inizio lettura: Proprieta directional_shadow_*

### D32. MultiMeshInstance3D (classe)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: riferimento API
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/classes/class_multimeshinstance3d.html
- Copre: nodo MultiMeshInstance3D e riferimenti ai tutorial
- Utile per: draw call Eight Vales e Pianure (vegetazione)
- Inizio lettura: Descrizione e proprieta multimesh

### D33. ResourceLoader (classe)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.7)
- Tipo: riferimento API
- Stato: scaricato
- Provenienza: raw.githubusercontent.com, godot-docs branch 4.7
- Link: https://docs.godotengine.org/en/4.7/classes/class_resourceloader.html
- Copre: load_threaded_request, load_threaded_get_status, load_threaded_get, cache_mode
- Utile per: hitch Pianure (streaming con caricamento in thread)
- Inizio lettura: load_threaded_request e load_threaded_get_status

### L14. Godot 4.7 release page

- Autore: Godot Engine team
- Anno: 2026
- Tipo: pagina ufficiale di release
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: godotengine.org non raggiungibile; note di release 4.7 non presenti nel branch RST
- Link: https://godotengine.org/releases/4.7/
- Copre: novita di 4.7: uniform buffer per pass, AreaLight3D, nearest scaling, HDR output
- Utile per: parita visiva (verifica di novita che cambiano l'output)
- Inizio lettura: Sezione rendering; le sezioni occlusion e LOD non erano nel testo letto

### L28. Optimizing 3D performance (docs Godot 4.8 e stable, versione web)

- Autore: Godot Engine contributors
- Anno: 2026 (Godot 4.8 e stable)
- Tipo: documentazione ufficiale (versione web)
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: docs.godotengine.org non raggiungibile; sostituito dal file D25 (4.7)
- Link: https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html
- Copre: come D25
- Utile per: vedi D25
- Inizio lettura: Usare D25

## letteratura

### L05. SIGGRAPH 2025 Advances in Real-Time Rendering (indice)

- Autore: Organizzatori SIGGRAPH 2025 (Advances in Real-Time Rendering)
- Anno: 2025
- Tipo: indice di conferenza
- Stato: solo link
- Provenienza: link citato nelle note, non scaricato: advances.realtimerendering.com non raggiungibile
- Link: https://advances.realtimerendering.com/s2025/
- Copre: indice di tutte le talk e le slide del corso Advances 2025
- Utile per: punto di partenza per cercare altre talk su culling, LOD e streaming
- Inizio lettura: Indice: cercare occlusion, LOD, streaming, impostor

### P01. Real-Time Rendering, 4th edition

- Autore: Tomas Akenine-Moller, Eric Haines, Naty Hoffman
- Anno: 2018 (anno da conoscenza generale, non nelle note)
- Tipo: libro
- Stato: a pagamento
- Provenienza: carta: edizione Routledge/CRC; ISBN 9781138627000; non scaricato (libro a pagamento)
- Link: https://www.routledge.com/Real-Time-Rendering/Fourth-Edition/p/book/9781138627000
- Copre: capitoli su LOD, impostor, culling, shadow e pipeline (contenuto non letto nelle note)
- Utile per: tutti; base teorica per LOD, impostor e culling
- Inizio lettura: Capitoli su LOD, impostor e culling (cercarli nell'indice del libro)

## letteratura, seconda passata (S2)

Dettagli e tag [V]/[N]/[I]: [letteratura_2.md](letteratura_2.md).

### S2-A. Instant Animated Grass
- Autori: Ralf Habel, Michael Wimmer, Stefan Jeschke
- Anno: 2007 (dalla bibliografia, non dalla pagina)
- Tipo: preprint, TU Wien
- Stato: letto (riassunto di pagina)
- Link: https://www.cg.tuwien.ac.at/research/publications/2007/Habel_2007_IAG/Habel_2007_IAG-Preprint.pdf

### S2-B. Interactive Grass Rendering Using Real-Time Tessellation
- Autori: Klemens Jahrmann, Michael Wimmer
- Anno: circa 2013 (non dichiarato)
- Tipo: paper, TU Wien
- Stato: letto (riassunto di pagina)
- Link: https://www.cg.tuwien.ac.at/research/publications/2013/JAHRMANN-2013-IGR/JAHRMANN-2013-IGR-paper.pdf

### S2-C. Responsive Real-Time Grass Rendering for General 3D Scenes
- Autori: Klemens Jahrmann, Michael Wimmer
- Anno: 2017
- Venue: I3D 2017
- Stato: letto (bozza)
- Link: https://www.cg.tuwien.ac.at/research/publications/2017/JAHRMANN-2017-RRTG/JAHRMANN-2017-RRTG-draft.pdf

### S2-D. Rendering Countless Blades of Waving Grass (GPU Gems cap. 7)
- Autore: Kurt Pelzer
- Anno: 2004
- Tipo: capitolo di libro, NVIDIA
- Stato: letto (pagina web)
- Link: https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-7-rendering-countless-blades-waving-grass

### S2-E. Automatic Image Placement to Provide a Guaranteed Frame Rate
- Autori: Daniel G. Aliaga, Anselmo Lastra
- Anno: 1999
- Venue: SIGGRAPH 1999
- Stato: letto (PDF tramite riassunto)
- Link: https://www.cs.purdue.edu/cgvlab/www/resources/papers/Aliaga-SIGGRAPH-1999-Automatic_Image_Placement_to_Provide_A_Guaranteed_Frame_Rate.pdf

### S2-F. Advanced Geometrically Correct Shadows for Modern Game Engines (HFTS)
- Autore: Jon Story (NVIDIA)
- Anno: 2016
- Tipo: slide
- Stato: letto (slide, riassunto)
- Link: https://developer.download.nvidia.com/gameworks/events/GDC2016/jstory_hfts.pdf

### S2-G. Compact Precomputed Voxelized Shadows
- Autori: Erik Sintorn, Viktor Kampe, Ola Olsson, Ulf Assarsson
- Anno: 2014
- Venue: ACM Transactions on Graphics 33(4)
- Stato: letto (preprint)
- Link: https://www.cse.chalmers.se/~d00sint/CompressedShadowsPreprint.pdf

### S2-H. Real-Time Rendering and Animation of Vegetation
- Autore: Ralf Habel
- Anno: circa 2007-2010 (non dichiarato)
- Tipo: paper, TU Wien
- Stato: letto (riassunto di pagina)
- Link: https://www.cg.tuwien.ac.at/research/publications/2010/Habel_RAV_2010/Habel_RAV_2010-paper.pdf

### S2-I. Procedural grass rendering (mesh shaders)
- Autore: Max Oberberger, con Carsten Faber, Bastian Kuth, Quirin Meyer
- Anno: 2024
- Tipo: articolo tecnico, AMD GPUOpen
- Stato: letto (circa 90% del testo, riassunto)
- Link: https://gpuopen.com/learn/mesh_shaders/mesh_shaders-procedural_grass_rendering/

### S2-J. Interactive Wind and Vegetation in God of War
- Autore: Sean Feeley (Sony Santa Monica)
- Anno: 2019
- Tipo: talk GDC, a pagamento
- Stato: solo abstract (pagina a pagamento)
- Link: https://gdcvault.com/play/1026036/Interactive-Wind-and-Vegetation-in

### Non trovato in questa passata
- JCGT, I3D 2024, HPG 2025: nessuna voce pertinente nei risultati di ricerca. Da cercare con titoli precisi.
- GPU Gems capp. 6 e 16 (alberi, Crysis): compaiono nei risultati, non letti.

## Tecniche nuove (24/12/2026)

Usate da `docs/tech/tecniche-nuove-rendering-2026-12.md`. Tipo di fonte fra parentesi.

### Precisione di calcolo adattiva (VRS)
- Gears 5, VRS Tier 2 (blog tecnico Microsoft): 13,3 → 12,3 ms in 4K, qualità. https://devblogs.microsoft.com/directx/gears-vrs-tier2/
- NVIDIA Adaptive Shading (articolo del produttore). https://www.nvidia.com/en-us/geforce/news/nvidia-adaptive-shading-a-deep-dive
- Intel VALAR (articolo e codice; licenza da verificare). https://intel.com/content/www/us/en/developer/articles/technical/velocity-luminance-adaptive-rasterization-vrs-tier.html
- AMD FidelityFX Variable Shading (codice MIT). https://gpuopen.com/fidelityfx-variable-shading/
- Jindal e altri 2021, ALSaRR (articolo scientifico). https://www.cl.cam.ac.uk/~rkm38/pdfs/jindal2021_ALSaRR.pdf
- Godot, Variable rate shading (manuale). https://docs.godotengine.org/en/stable/tutorials/3d/variable_rate_shading.html
- Unity, Variable Rate Shading (manuale). https://docs.unity.com/en-us/engine/6000.7/manual/analysis/graphics-performance-profiling/in-urp/variable-rate-shading/implementation
- DOOM The Dark Ages, versione software (blog tecnico). https://developer.microsoft.com/en-us/games/articles/2026/04/variable-rate-compute-shaders-doom-the-dark-ages/
- Call of Duty Modern Warfare, versione software (SIGGRAPH 2020). https://research.activision.com/publications/2020-09/software-based-variable-rate-shading-in-call-of-duty--modern-war

### Memoria del suolo
- Unreal, Runtime Virtual Texturing (manuale). https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-virtual-texturing-in-unreal-engine
- Terrain in Battlefield 3 (GDC 2012). https://media.contentapi.ea.com/content/dam/eacom/frostbite/files/gdc12-terrain-in-battlefield3.pdf
- Large Scale Terrain Rendering, Activision (SIGGRAPH 2023). https://advances.realtimerendering.com/s2023/Etienne%28ATVI%29-Large%20Scale%20Terrain%20Rendering%20with%20notes%20%28Advances%202023%29.pdf
- Adaptive Virtual Texture in Far Cry 4 (GDC 2015, solo scheda). https://gdcvault.com/play/1021761/Adaptive-Virtual-Texture-Rendering-in
- Terrain3D, shader del terreno (codice MIT). https://github.com/TokisanGames/Terrain3D

### Ombre
- GPU Gems 2, cap. 17 (libro). https://developer.nvidia.com/gpugems/GPUGems2/gpugems2_chapter17.html
- Unity HDRP, Shadow update mode (manuale). https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@16.0/manual/shadow-update-mode.html
- Cyberpunk 2077 (SIGGRAPH Talks 2021). https://history.siggraph.org/wp-content/uploads/2022/06/2021-Talks-Dybisz_Shadows-Optimizations-in-Cyberpunk-2077.pdf
- CSM Scrolling, Insomniac (SIGGRAPH 2012). https://advances.realtimerendering.com/s2012/insomniac/Acton-CSM_Scrolling(Siggraph2012).pdf
- Virtual Shadow Maps in Fortnite (blog tecnico): il sole che si muove impedisce di conservarle. https://www.unrealengine.com/tech-blog/virtual-shadow-maps-in-fortnite-battle-royale-chapter-4?lang=en-US
- Screen space shadows, Bend Studio (blog tecnico e codice; licenza da verificare). https://bendstudio.com/blog/inside-bend-screen-space-shadows

### Risoluzione dinamica, erba, impostori
- Unity HDRP, Dynamic Resolution (manuale). https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.2/manual/Dynamic-Resolution.html
- Proposta Godot 917 (discussione, non realizzata). https://github.com/godotengine/godot-proposals/issues/917
- Procedural Grass in Ghost of Tsushima (GDC 2021, solo scheda). https://gdcvault.com/play/1027214
- GodotGrass (codice MIT). https://github.com/2Retr0/GodotGrass
- Impostori ottagonali per Godot (codice; licenza da verificare). https://github.com/SIsilicon/Godot-Octahedral-Impostors

### Scelta di cosa disegnare fatta dalla scheda grafica (24/12/2026)
Base del setaccio delle istanze, [docs/tech/setaccio-istanze.md](../../docs/tech/setaccio-istanze.md).

- GPU-Driven Rendering Pipelines, Haar e Aaltonen (SIGGRAPH 2015): scelta per istanza e profondità del fotogramma prima, usata in Assassin's Creed Unity. https://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf
- Unity URP, GPU occlusion culling (manuale): la stessa idea come funzione di serie. https://docs.unity3d.com/Manual/urp/gpu-culling.html
- Unity URP, GPU Resident Drawer (manuale). https://docs.unity3d.com/6000.3/Documentation/Manual/urp/gpu-resident-drawer.html
- Godot 4.7.2, sorgente del disegno (licenza MIT): livello di dettaglio unico per MultiMesh, comandi indiretti, conteggio dei triangoli. https://github.com/godotengine/godot/blob/4.7.2-stable/servers/rendering/renderer_rd/forward_clustered/render_forward_clustered.cpp
- Godot 4.7.2, parametri per istanza degli shader (licenza MIT): due nomi nella stessa casella si sovrascrivono senza avviso. https://github.com/godotengine/godot/blob/4.7.2-stable/servers/rendering/instance_uniforms.cpp

### Fisica ed effetti
- Interactive Wind and Vegetation in God of War (GDC 2019, solo scheda). https://gdcvault.com/play/1026036/Interactive-Wind-and-Vegetation-in
- Wind Simulation in God of War (GDC 2019, solo scheda). https://gdcvault.com/play/1025972/Wind-Simulation-in-God-of
- Responsive Real-Time Grass Rendering for General 3D Scenes, Jahrmann e Wimmer (articolo, 2017). https://www.cg.tuwien.ac.at/research/publications/2017/JAHRMANN-2017-RRTG/JAHRMANN-2017-RRTG-draft.pdf
- Creating Interactive Grass in Unreal Engine 4, Kodeco (guida). https://www.kodeco.com/6314-creating-interactive-grass-in-unreal-engine-4?page=1
- Snow Deformation (blog tecnico, 2025). https://pappaniels.github.io/posts/2025/01/23/Snow-Deformation.html
- Unity, six-way lighting per il fumo (blog tecnico). https://unity.com/blog/engine-platform/realistic-smoke-with-6-way-lighting-in-vfx-graph
- Unity 6, urti nel VFX Graph (discussione ufficiale). https://discussions.unity.com/t/unity-6-collision-improvements-in-vfx-graph/1557951
- Godot, urti delle particelle 3D (manuale). https://docs.godotengine.org/ja/4.4/tutorials/3d/particles/collision.html
- Small Steps in Physics Simulation, Macklin e altri (articolo, 2019). https://diglib.eg.org/handle/10.1145/3309486-3340247
- Position-Based Simulation Methods (dispense Eurographics 2017). https://animation.rwth-aachen.de/media/papers/2017-EG-CourseNotes.pdf
- Velvet, stoffa XPBD su GPU (codice; licenza da verificare). https://github.com/vitalight/Velvet
- Unreal, Fluid Simulation overview (manuale). https://dev.epicgames.com/documentation/en-us/unreal-engine/fluid-simulation-in-unreal-engine---overview

### Bordi pieni, colori su un quarto dei punti (trovate con una ricerca web il 24/12/2026, non lette per intero)

- Rendering Rainbow Six Siege, El Mansouri (GDC 2016, presentazione). https://archive.org/download/GDC2016Mansouri/GDC2016-Mansouri.pdf
- 4K Checkerboard in Battlefield 1 and Mass Effect Andromeda, DICE (presentazione). https://es.slideshare.net/DICEStudio/4k-checkerboard-in-battlefield-1-and-mass-effect-andromeda
- Checkerboard Rendering for Real-Time Upscaling on Intel Integrated Graphics (articolo tecnico). https://intel.com/content/dam/develop/external/us/en/documents/checkerboard-rendering-for-real-time-upscaling-on-intel-integrated-graphics.pdf
- An Excursion in Temporal Supersampling, Salvi (GDC 2016, presentazione). https://developer.download.nvidia.com/gameworks/events/GDC2016/msalvi_temporal_supersampling.pdf
- A Survey of Temporal Antialiasing Techniques, Yang e altri (2020). https://research.nvidia.com/labs/rtr/publication/yang2020survey
- Decoupled Coverage Anti-Aliasing (HPG 2015). https://research.nvidia.com/sites/default/files/pubs/2015-08_Decoupled-Coverage-Anti-Aliasing/hpg15_DCAA.pdf

### Ombre di contatto

- Inside Bend: Screen Space Shadows (blog tecnico; codice Apache 2.0). https://www.bendstudio.com/blog/inside-bend-screen-space-shadows/
- Contact Shadows in Unreal Engine (manuale). https://dev.epicgames.com/documentation/en-us/unreal-engine/contact-shadows-in-unreal-engine

### Luce del cielo coperta (occlusione e rimbalzo)

- Screen Space Indirect Lighting with Visibility Bitmask, Therrien e altri (2023, articolo). https://arxiv.org/abs/2301.11376
- Practical Realtime Strategies for Accurate Indirect Occlusion, Jimenez e altri (Activision, 2016, rapporto tecnico). https://www.iryoku.com/downloads/Practical-Realtime-Strategies-for-Accurate-Indirect-Occlusion.pdf
