<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Fonti: quattro tecniche in prototipo (stato al 24/12/2026)

## Come leggere

- **[L]** pagina aperta. La lettura passa da un riassunto automatico: per numeri o licenze che contano, riaprire l'originale.
- **[V]** vista solo come titolo o link nei risultati di ricerca. Non prova niente sul contenuto.
- **Tipi:** *doc* (documentazione ufficiale), *art* (articolo scientifico), *com* (proposta, forum, blog), *cod* (codice).
- **Mio** segna un giudizio o un calcolo mio, non di una fonte.
- "Non trovato" vuol dire non trovato con queste ricerche, non che non esista.
- Nessun codice copiato. Senza licenza letta, il codice non si usa.

## 1. Pennellate e dithering frattale sulle superfici

**In Godot 4.7:** non trovato nel nucleo. Esistono due porting esterni.
**Fuori:** la tecnica è di Rune Skovbo Johansen (Unity); i punti restano sulle superfici e tengono quasi la stessa misura a schermo.
La sua pagina non cita giochi pubblicati che la usano. Ispirazione dichiarata: *Return of the Obra Dinn*.

- [L][com] https://runevision.com/tech/dither3d (autore; la pagina non spiega il metodo né la licenza)
- [L][cod] https://godotengine.org/asset-library/asset/4555 : porting di Gardene-el, **MPL-2.0**, indicato per Godot 4.2
- [L][cod] https://github.com/tufourn/Dither3D-Godot : **MIT**, rifatto senza copiare l'originale (che il README dice MPL-2.0)
- [V] https://tufourn.com/blog/2025-03-24-surface-stable-fractal-dithering-in-godot/
- [V][art] https://hhoppe.com/hatching.pdf (Real-Time Hatching: tratti a livelli di tono, antenato delle pennellate ancorate)

**Trappole:** nel porting di tufourn la luce d'ambiente va spenta, e manca un passaggio dopo tutte le luci (lavora in `light()`).
**Mio:** da noi l'ambiente e `SkyShade` sono accesi, quindi quel metodo non si adatta così com'è; MPL-2.0 obbliga a pubblicare le modifiche ai suoi file.
**Nostro, se riesce:** pennellate (non punti) che prendono il posto del dettaglio con la distanza, con la mano delle tavole. Non trovato altrove.

## 2. Ombre lontane da campo di altezze (horizon mapping)

**In Godot 4.7:** non trovato nel nucleo né in un addon 3D pronto. La proposta per ombre a grande distanza è chiusa.
**Fuori:** horizon mapping è del 1988 (Max). Unreal passa oltre le cascate con le ombre da campi di distanza.

- [L][com] https://github.com/godotengine/godot-proposals/issues/5464 : chiusa a favore di mappe virtuali e ray tracing
- [L][art] https://elib.dlr.de/216096/1/hpg20251171.pdf : orizzonte compresso in serie di Fourier (HPG 2025)
- [L][com] https://dasilvagf.github.io/posts/2020/08/fun-with-horizon-maps/ : 8 direzioni in due texture RGBA8; nessuna licenza
- [L][doc] https://dev.epicgames.com/documentation/unreal-engine/distance-field-soft-shadows-in-unreal-engine
- [L][com] https://github.com/godotengine/godot/pull/126557 : cache di ombre statiche, solo Mobile, **non unita** (chiusa; un commento cita il divieto di PR scritte da IA)
- [L][doc] https://terrain3d.readthedocs.io/en/latest/docs/tips.html : nulla sulle ombre lontane
- [V][com] https://github.com/TokisanGames/Terrain3D/discussions/133 (non letta: limite del servizio di lettura)
- [V][cod] https://godotshaders.com/shader/basic-self-shadowing-from-heightmap/
- Aperta ma senza testo utile: https://www.cryengine.com/docs/static/engines/cryengine-5/categories/23756816/pages/36339974

**Trappole:** precalcolo costoso; con 8 bit penombre rumorose e bande; ridurre la risoluzione rovina le punte delle ombre (art. HPG).
Vale per un campo di altezze: ponti, sporti e chiome diventano colonne piene. Il suolo deve restare quello del precalcolo.
**Mio:** 8 direzioni a 8 bit su 2048x2048 fanno 32 MB, su 4096x4096 128 MB (calcolo, senza mipmap).
**Nostro, se riesce:** case, rocce e boschi timbrati nel campo come occlusori, dentro lo stile a tre toni e con Terrain3D. La base è nota.

## 3. Paesaggio lontano in cubemap o impostor con profondità

**In Godot 4.7:** non trovata una cache di questo tipo nel nucleo. Ci sono i raggi di visibilità (HLOD a mano) e addon di impostor per singoli oggetti.
**Fuori:** impostor a strati in cubemap per celle di vista (Jeschke, 2002); HLOD e impostor in World Partition di Unreal.

- [L][art] https://graphicsinterface.org/wp-content/uploads/gi2002-1.pdf : errore di parallasse limitato a circa un pixel
- [L][com] https://gamedev.net/forums/topic/711289-far-away-objects-and-horizon-in-an-open-world-game/5443853/
- [L][com] https://github.com/godotengine/godot-proposals/issues/5351 : richiesta di impostor ottagonali, stato non indicato
- [V][cod] https://godotengine.org/asset-library/asset/5528 e https://github.com/SIsilicon/Godot-Octahedral-Impostors (licenze **da verificare**)
- [V][com] https://github.com/Weichwolf/outshine/issues/1976 (cubemap con profondità riusate; non letta)
- [V][com] https://github.com/godotengine/godot-proposals/issues/355 (scena "di sfondo")
- [V][doc] https://dev.epicgames.com/documentation/unreal-engine/world-partition---hierarchical-level-of-detail-in-unreal-engine

**Trappole:** scatto visibile al cambio; la griglia dei blocchi si nota dall'alto; le sorgenti vanno ricaricate per ridisegnare;
precalcolo lungo (12 ore per un corridoio nel 2002); solo scene statiche.
**Mio:** restano anche i buchi per parti mai viste (disocclusione), ora e meteo che invecchiano la cache, e la memoria delle 6 facce.
**Nostro, se riesce:** aggiornamento a facce o riquadri dentro un bilancio di tempo, con profondità per la parallasse, senza compilare Godot.
L'idea di fondo è nota.

## 4. Bilancio di tempo sul thread principale

**In Godot 4.7:** non trovato un gestore generale nel nucleo; ci sono caricamento in background e thread. **Nel nostro codice** esiste già a pezzi:
`grass_ring.gd` (3000 µs), `ground_memory.gd` (riquadri per fotogramma), `footprint_field.gd`.
**Fuori:** Unreal ha limiti in ms per caricamento e registrazione degli oggetti, e un bilancio per le animazioni (1 ms, per importanza).

- [L][doc] https://dev.epicgames.com/documentation/unreal-engine/streaming-settings-of-the-unreal-engine-project-settings
- [L][doc] https://dev.epicgames.com/documentation/unreal-engine/animation-budget-allocator-in-unreal-engine
- [L][com] https://forum.godotengine.org/t/threaded-instantiation/139671 : `add_child()` fa scattare anche se la scena è creata in un thread
- [L][cod] https://godotengine.org/asset-library/asset/2374 : TimeManager, **MIT**, 4.2 (la pagina non dice cosa fa)
- [V][cod] https://github.com/mashumafi/nylon (coroutine; licenza da verificare)
- [V][com] https://github.com/godotengine/godot-proposals/issues/4650
- Aperte ma senza il testo che serviva: https://docs.godotengine.org/en/4.7/tutorials/performance/thread_safe_apis.html e
  https://docs.godotengine.org/en/stable/tutorials/performance/pipeline_compilations.html

**Trappole:** un singolo lavoro indivisibile sfora comunque (il forum suggerisce di spezzare le scene).
**Mio:** servono una priorità che invecchia (niente lavori mai eseguiti), una riserva per i lavori urgenti (collisioni sotto i piedi),
e la consapevolezza che il tempo misurato in GDScript non comprende ciò che il motore fa dopo (invio alla scheda, ricalcolo di collisioni).
**Nostro:** un bilancio unico per tutti i nostri sistemi, con costo stimato per tipo di lavoro. Utile, ma non nuovo.

## Idee in più (non trovate in TECNICHE.md né nel documento delle tecniche di dicembre)

1. **Mipmap che conservano la copertura delle foglie.** Le chiome con `alpha_scissor` si assottigliano da lontano; si corregge
   alla preparazione della texture, senza costo per fotogramma. Metodo noto, non nuovo: [L][com] http://the-witness.net/news/2010/09/computing-alpha-mipmaps/
   (non dà una soluzione esatta e non riguarda le ombre). Controllare prima se le nostre chiome ne soffrono e cosa fa l'importatore di Godot (non verificato).
2. **Giudice delle distanze di dettaglio.** Uno strumento che fotografa ogni oggetto intero e semplificato a varie distanze, confronta sagoma e colore
   e propone i raggi di visibilità. Si appoggia a `popin_walk` e alla lente dei costi. Non è nuovo in ricerca: [L][art] https://arxiv.org/pdf/2208.12674
   (reti neurali). Ci sono anche brevetti sulla scelta del dettaglio ([V] https://patents.justia.com/patent/12134039): **leggerli prima** di farne
   una scelta a gioco in corso; qui si propone solo uno strumento di sviluppo.

La terza idea possibile (piastrellatura stocastica contro le ripetizioni) è scartata: esistono già shader pronti
([V] https://godotshaders.com/shader/stochastic-hex-tiling-mikkelsens-adaptation/).
