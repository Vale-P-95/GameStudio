# Fonti: streaming delle texture

Consultate il 25/12/2026. Stati: **Testo letto**, **Estratto**, **Non aperto** (spiegati in [README.md](README.md)). "n.d." = non dichiarato nella pagina letta.

## Godot

### G1. Texture streaming (documentazione)
Godot contributors, 2026. https://docs.godotengine.org/en/latest/tutorials/rendering/texture_streaming.html (sorgente: https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/rendering/texture_streaming.rst). **Testo letto** (sorgente, ramo master).
Spiega lo streaming per livelli della 4.8: impostazioni, bilancio, limiti, formula del livello.
Il riferimento principale con cui confrontare `livelli/` e `bisogno/`.

### G2. Codice del modulo `texture_streaming`
Trevor Davenport e Godot contributors, 2026, licenza MIT. https://github.com/godotengine/godot/tree/4.8-stable/modules/texture_streaming (letti `texture_streaming.cpp`, parti di `.h`, `scene/resources/streamed_texture.cpp`, `scene_forward_streaming_inc.glsl`). **Testo letto**.
Algoritmo completo: lettura dalla scheda, bilancio con isteresi, scelta di chi ridurre, sostituzione.
Riusabile con l'avviso MIT; la logica di bilancio si traduce bene in GDScript.

### G3. Pull request 113429
Trevor Davenport (tdaven), 2026, unita per la 4.8. https://github.com/godotengine/godot/pull/113429. **Estratto** (copia di settembre 2026).
Discussione: VRAM da circa 930 a 340 MB in una scena, ma anche un calo di fps su un Mac.
Utile per i dubbi dei revisori sul caricamento ripetuto dell'intera catena di livelli.

### G4. Proposta 3177, "Add support for texture streaming"
Autore n.d. (progetto tecnico nei commenti di clayjohn), chiusa da G3. https://github.com/godotengine/godot-proposals/issues/3177. **Estratto**.
Progetto alternativo mai adottato: gruppi di texture array con indirezione e segnalazione dalla scheda.
Vicino alla nostra idea di `pagine/`.

### G5. Difetti dello streaming 4.8
https://github.com/godotengine/godot/issues/125316 (calo di qualità applicato più volte: aperto, correzione in PR 126315), /125124 (materiali circa 4 volte più costosi su Apple M4: aperto), /124229 (decal sempre sfocate: aperto), /124180 (texture che non si aggiornano: aperto). 2026. **Estratto**, da copie di ottobre-dicembre 2026.
Dicono che cosa controllare prima di passare alla 4.8.
Vista solo nel titolo: /123424 (il triplanare rompeva lo streaming, chiuso).

### G6. Annunci della 4.8
Godot 4.8 dev 5, 10/09/2026: https://godotengine.org/article/dev-snapshot-godot-4-8-dev-5/. Uscita stabile il 10/12/2026: https://hwbusters.com/news/godot-4-8-brings-texture-streaming-to-rein-in-vram-and-makes-net-10-mandatory-for-c-projects/. **Estratto**.
Confermano data di uscita e stato sperimentale, spento di serie.
Il codice etichettato `4.8-stable` conferma il rilascio.

### G7. `RenderingDevice` e archivio texture, 4.7.2
Godot contributors, 2026, licenza MIT. https://github.com/godotengine/godot/tree/4.7.2-stable (`servers/rendering/rendering_device.cpp`, `doc/classes/RenderingDevice.xml`, `modules/betsy/config.py`, `texture_storage.cpp`). **Testo letto** nelle parti citate.
Dice che cosa si può davvero fare da GDScript: aggiornare uno strato intero, copiare regioni, leggere senza bloccare.
Decide la forma della memoria di `pagine/`.

### G8. Terrain3D
TokisanGames, licenza n.d. nelle pagine lette. https://github.com/TokisanGames/Terrain3D (letto `doc/docs/texture_prep.md`). **Testo letto** solo per quel file.
Il terreno usa due texture array, quindi lo streaming della 4.8 (solo texture 2D) non lo copre.
Non ho trovato una texture virtuale già pronta né qui né in altri addon Godot.

### G9. Proposta 7379, "Implement Drawable Textures"
Autore n.d. https://github.com/godotengine/godot-proposals/issues/7379. **Estratto** (settembre 2026).
Scrittura diretta in una texture. Bozza solo per il renderer Compatibility.
Non risolve il nostro caso in Forward+.

## Texture virtuali

### V1. Advanced Virtual Texture Topics
Martin Mittring (Crytek), 2008. https://www.advances.realtimerendering.com/s2008/SIGGRAPH%202008%20-%20Advanced%20virtual%20texture%20topics.pdf. **Estratto**.
Bordi, tabella delle pagine, ripiego sul livello inferiore, dissolvenza, calcolo CPU contro scheda.
La sintesi più pratica fra quelle aperte.

### V2. Virtual Texturing (tesi)
Albert Julian Mayer, TU Wien, 2010. https://repositum.tuwien.at/retrieve/23110. **Estratto** parziale: mancano le parti su bordi e comparsa improvvisa.
Misure di risoluzione della lettura, dimensioni dei blocchi, limiti della tabella.
Tempi su GeForce 8800 GT: utili come rapporti, non come valori.

### V3. Virtual Texturing (tesi)
Andreas Neu, RWTH Aachen, 2010. https://www.arxiv.org/pdf/1005.3163. **Estratto**.
Confronta le strategie di priorità: casuale, pixel coperti, distanza, sguardo in avanti.
Utile per la coda di `pagine/`.

### V4. Sparse Virtual Textures
Sean Barrett, 2008 (anno dalla mia memoria), codice di pubblico dominio. https://silverspaceship.com/src/svt. **Estratto** della pagina; codice e video non visti.
L'origine del metodo con tabella e memoria fissa.
Codice OpenGL per Windows, da usare solo come riferimento.

### V5. Adaptive Virtual Texture Rendering in Far Cry 4
Ka Chen (Ubisoft), GDC 2015. Scheda: https://gdcvault.com/play/1021761/Adaptive-Virtual-Texture-Rendering-in. Resoconto GAME Watch: https://game.watch.impress.co.jp/docs/news/691757.html. **Estratto** di scheda e resoconto; **diapositive non aperte**.
10 texel per centimetro vicino al giocatore, settori di 64 m, blocchi 264 con bordo 4.
Numeri riferiti da un giornalista.

### V6. Terrain in Battlefield 3
Mattias Widmark (EA DICE), GDC 2012. https://media.contentapi.ea.com/content/dam/eacom/frostbite/files/gdc12-terrain-in-battlefield3.pdf. **Estratto**.
32 campioni per metro nella texture virtuale, 500-1000 aggiunti dal dettaglio ripetuto.
La prova più chiara che il dettaglio vicino non si archivia.

### V7. Large Scale Terrain Rendering (Call of Duty)
Etienne (Activision), Advances in Real-Time Rendering, 2023. https://advances.realtimerendering.com/s2023/Etienne%28ATVI%29-Large%20Scale%20Terrain%20Rendering%20with%20notes%20%28Advances%202023%29.pdf. **Estratto**.
Dimensioni della memoria per fascia di qualità, pagine per fotogramma, lettura 240x136.
I numeri recenti più completi per dimensionare `pagine/`.

### V8. Appunti e articolo introduttivo
Meep engine, "Sparse Virtual Texture": https://unpkg.com/@woosh/meep-engine@2.124.2/src/engine/graphics/texture/virtual/NOTES.md. "How Virtual Textures Really Work", originale https://shlom.dev/articles/how-virtual-textures-really-work, letto da https://news.lavx.hu/article/how-virtual-textures-really-work. Autori, anni e licenze n.d. **Estratto**.
Costo del bordo e bit della tabella delle pagine.
Fonti secondarie.

### V9. Documenti di id Software
J.M.P. van Waveren: "id Tech 5 Challenges" (2009), "Software Virtual Textures" (2012), corso con AMD "Virtual Texturing in Software and Hardware" (2012). https://www.quaddicted.com/webarchive/mrelusive.com_20170131/publications/papers/Software-Virtual-Textures.pdf e file vicini. **Non aperto**: il PDF arriva senza testo leggibile.
Sarebbero la fonte primaria su Rage.
Da leggere a mano; nessun numero dello studio viene da qui.

### V10. PVTUT
ACskyline, licenza n.d. https://www.github.com/ACskyline/PVTUT. **Estratto**.
Texture procedurale in Unity: una texture array per livello, scelta dalla sola posizione.
Mostra che si può evitare la lettura dalla scheda, per il terreno.

## Streaming per livelli negli altri motori

### S1. Unreal: panoramica, configurazione, dati
Epic Games, anno n.d. https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-overview-for-unreal-engine, https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-configuration-in-unreal-engine, https://dev.epicgames.com/documentation/en-us/unreal-engine/building-texture-streaming-data-in-unreal-engine. **Estratto**.
Ordine di rinuncia, ordine di caricamento, viste di controllo a colori.
Le viste di controllo sono da imitare in `bisogno/`.

### S2. Unreal: texture virtuali
Epic Games, anno n.d. https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-texture-memory-pools-in-unreal-engine, https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-texturing-settings-and-properties-in-unreal-engine. **Estratto**.
Blocchi da 128, memoria per formato, livello alzato per tutti quando la memoria è piena.
Regola contro lo sfarfallio.

### S3. Unity: configurazione e formula
Unity Technologies, 2026. https://docs.unity.com/en-us/engine/6000.5/manual/materials-and-shaders/textures/texture-loading/texture-streaming/configure.md, https://docs.unity.com/en-us/engine/6000.5/script-reference/unityengine/mesh/getuvdistributionmetric.md, https://docs.unity3d.com/2020.3/Documentation/Manual/TextureStreaming. **Testo letto** le prime due, **Estratto** la terza.
Codice ufficiale per ricavare il livello dalla distanza, dalla CPU.
Controprova per `needed_level.gd`; non copiare il codice.

### S4. Texture streaming: mipmap bias
Hannes (hannomalie), anno n.d. https://hannomalie.github.io/posts/texture-streaming-mipmap-bias.html. **Estratto**.
Nasconde l'arrivo di un livello facendo scendere piano il bias.
Richiede una variabile nel materiale.

## Compressione

### C1. Understanding BCn Texture Compression Formats
Nathan Reed, 2012. https://reedbeta.com/blog/understanding-bcn-texture-compression-formats. **Estratto**.
Bit per pixel e uso consigliato di ogni formato.
Base della tabella in `compressione/`.

### C2. Texture Compression in 2020
Aras Pranckevičius, 2020. https://aras-p.info/blog/2020/12/08/Texture-Compression-in-2020/. **Estratto**.
Qualità e velocità indicative di BC1 e BC7.
Valori letti da grafici, quindi intervalli.

### C3. bc7enc_rdo
Rich Geldreich, 2021 e aggiornamenti. https://github.com/richgel999/bc7enc_rdo. Licenza n.d. nelle parti lette. **Testo letto** (inizio del README).
File su disco più piccoli del 10-50%.
Non cambia la memoria video.

### C4. Oodle Texture in Unreal
Epic Games, anno n.d. https://dev.epicgames.com/documentation/en-us/unreal-engine/oodle-texture-in-unreal-engine. **Estratto**.
Valori consigliati per la perdita controllata, più bassi per le normali.
Prodotto commerciale: solo riferimento.

### C5. RTX Neural Texture Compression
NVIDIA, 2026, versione 0.10.1 beta, licenza proprietaria "NVIDIA RTX SDKs". https://github.com/NVIDIA-RTX/RTXNTC. **Testo letto** (gran parte del README).
Requisiti, dimensioni e avviso di lentezza sulle schede vecchie.
Esclude l'uso diretto sulla 1660.

### C6. Random-Access Neural Compression of Material Textures
Vaidyanathan e altri (NVIDIA), 2023. https://arxiv.org/pdf/2305.17105. **Estratto**.
Tempi su RTX 4090 a 4K.
Serve per capire l'ordine di costo.

### C7. Prova di RTXNTC
Tom's Hardware, anno n.d. https://www.tomshardware.com/uk/pc-components/gpus/benchmarking-nvidias-rtx-neural-texture-compression-tech-that-can-reduce-vram-usage-by-over-80-percent. **Estratto**.
Millisecondi su RTX 5060, 5070 e 4060 portatile.
Nessuna misura su schede GTX.

## Dettaglio oltre la risoluzione

### D1. High-Performance By-Example Noise using a Histogram-Preserving Blending Operator
Eric Heitz, Fabrice Neyret, 2018. https://doi.org/10.1145/3233304 (scheda letta: https://api.crossref.org/works/10.1145%2F3233304). Riassunto: https://rivten.github.io/posts/2018-07-07-tldr-noise-histogram. **Estratto** di scheda e riassunto; **articolo non aperto**.
Fonde tre campioni conservando contrasto e colori.
Adatto a muschio, roccia, sabbia.

### D2. On Histogram-preserving Blending for Randomized Texture Tiling
Brent Burley, 2019. https://www.jcgt.org/published/0008/04/02/paper.pdf. **Estratto**.
Rende il metodo di D1 più semplice ed evita i tagli di colore.
La formula del taglio morbido va ricopiata dall'originale.

### D3. Practical Real-Time Hex-Tiling
Morten S. Mikkelsen, 2022. https://jcgt.org/published/0011/03/05/paper-lowres.pdf. Codice MIT: https://github.com/mmikk/hextile-demo. **Estratto** l'articolo; **Testo letto** README e licenza.
Tre campioni della texture originale, senza preparazione.
Attenzione alle normali non ricavate da un'altezza.

### D4. Hex-tiling per Godot
nodding_sloth, 2026, licenza MIT. https://godotshaders.com/shader/stochastic-hex-tiling-mikkelsens-adaptation/. **Estratto**; codice non provato.
Porta D3 in uno shader spaziale di Godot 4.
Punto di partenza rapido.

### D5. Procedural Stochastic Texturing in Unity
Unity (Deliot, Heitz), anno n.d. https://unity.com/blog/engine-platform/procedural-stochastic-texturing-in-unity. **Estratto**.
Limiti: solo superfici naturali, non disegni geometrici.
Prototipo di ricerca senza assistenza.
