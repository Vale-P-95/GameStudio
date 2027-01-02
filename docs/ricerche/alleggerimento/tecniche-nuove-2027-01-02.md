# Altre tecniche degli studi, non ancora trovate o provate

Ricerca chiesta da Valerio nella notte fra l'1 e il 2/1/2027. **Solo ricerca: nessuna modifica al gioco, nessuna misura nuova.**
Traguardo: 60 fps stabili a 2560 × 1440 sulla GTX 1660 Super, con FSR 2 al 67% (D-086, D-096).
Non ripete le [ricerche precedenti](README.md), le [candidate del 28/12](tecniche-degli-studi.md) né ciò che è [scartato](../../TECNICHE.md#scartate).

**Come leggere i guadagni.** "Letto nel codice" vuol dire che il fatto è scritto nel sorgente di Godot 4.7.2 (etichetta `4.7.2-stable`) o nel nostro. Quanti fps valga lo dice solo la misura sul PC: dove non c'è un numero, non lo conosciamo.

**Esito delle sette e cinque proposte nuove:** [secondo giro](tecniche-nuove-giro-2-2027-01-02.md).

## In breve

1. **Le tre prove più utili non vengono da una tecnica nuova, ma da lavoro inutile trovato nel codice**: vento calcolato dove non si vede, pini ancora trattati come trasparenti, una lanterna che forse ridisegna la sua ombra di continuo.
2. **Sulla memoria piena c'è una spiegazione possibile del crollo che va e viene:** con Vulkan, Godot non dice alla scheda quali dati tenere per primi. Si prova senza toccare il gioco.
3. Le tecniche di punta del 2025-2026 (luci a campione, calcolo a precisione variabile, ray tracing) chiedono un altro motore o un'altra scheda.

## Da provare, in ordine

| # | Tecnica | Che cosa risolve | Guadagno atteso | Si vede? | Fatica | Rischio |
|---|---|---|---|---|---|---|
| 1 | Direct3D 12 al posto di Vulkan, come prova | Crollo a memoria piena | Nessun fps in più a memoria libera; a memoria piena da misurare | Non dovrebbe | Minima: un'opzione di avvio | Medio se si adotta, nullo come prova |
| 2 | Niente vento sulle piante basse oltre 26 m | Promontorio, pineta, rupe | Non stimato | Movimento di circa un punto | Bassa | Basso |
| 3 | Pini con ritaglio netto quando c'è FSR 2 | Pineta, rupe | Non stimato | Da guardare: bordo degli aghi | Bassa | Medio |
| 4 | Lanterna libera dalle piante mosse dal vento | Porta al tramonto | Non stimato; zero se le piante non entrano nella sua ombra | Si perde l'ombra di pochi ciuffi | Minima | Basso |
| 5 | Ombra di Wren solo dalla lanterna più vicina | Porta al tramonto, con Wren in moto | Fino a una parte dei 5 milioni di triangoli delle lanterne | Poco, da guardare | Media | Medio |
| 6 | Letture delle texture a campione | Superfici, sabbia, stanze | Non stimato sulla nostra scheda | Possibile grana | Media | Medio-alto |
| 7 | Piante lontane unite a gruppi | Migliaia di disegni sul promontorio | Alleggerisce il processore, che oggi non frena | No | Media | Basso |

### 1. Chi resta nella scheda quando la memoria è piena

- **Che cosa fanno gli altri.** La libreria di memoria di AMD, che Godot usa, consiglia di creare per prime le immagini di lavoro dello schermo e di dare loro la priorità più alta, così a memoria piena escono prima le texture ([uso consigliato](https://gpuopen-librariesandsdks.github.io/VulkanMemoryAllocator/html/usage_patterns.html), [priorità](https://skia.googlesource.com/external/github.com/GPUOpen-LibrariesAndSDKs/VulkanMemoryAllocator/+/master/docs/html/vk_ext_memory_priority.html)).
- **Un caso vero.** ARK: Survival Ascended, passato a Unreal 5.5, crollava a oltre 200 ms per fotogramma sulle schede da 8 GB e spesso non si riprendeva. La causa trovata da chi lo sviluppa: le priorità non avevano effetto ([discussione](https://forums.unrealengine.com/t/unrecoverable-200ms-gpu-frame-time-after-nearing-local-vram-budget-pc-d3d12-resources-appear-to-page-to-shared-and-not-page-back-when-local-is-available-possibly-related-to-r-rdg-transientallocator/2642549)).
- **Da noi, letto nel codice.** In `drivers/vulkan/` non compaiono né `VK_EXT_memory_priority` né `VK_EXT_pageable_device_local_memory`: tutto ha lo stesso peso. Con Direct3D 12, invece, Windows dà da solo priorità alta alle immagini di lavoro ([Microsoft](https://learn.microsoft.com/en-us/windows/win32/direct3d12/residency)).
- **Ipotesi, non provata.** Se a memoria piena finisce nella RAM un'immagine di lavoro, tutto il fotogramma rallenta; se ci finisce una texture poco usata, quasi non si nota. Questo spiegherebbe perché il crollo del 1/1 non è tornato in quattro avvii. Microsoft avverte anche che lo spazio concesso a un gioco cambia quando si usano altri programmi.
- **Prova piccola.** La stessa prova con 768 MB di zavorra, prima con Vulkan e poi aggiungendo `--rendering-driver d3d12`; poi le quattro viste ferme a memoria libera, per sapere se Direct3D 12 è più lento. Da guardare anche le immagini: i nostri effetti scritti a mano non sono mai stati provati lì.
- **Se Direct3D 12 regge meglio:** si decide fra cambiare driver e compilare Godot con le priorità, una modifica piccola al motore ma da mantenere a ogni aggiornamento.
- **Senza cambiare nulla:** FSR 2 acceso fin dall'avvio. Da solo occupa circa 207 MB in QHD al 67% ([tabella di AMD](https://gpuopen.com/manuals/fidelityfx_sdk/techniques/super-resolution-temporal/), misurata su un'altra scheda); accenderlo a memoria già piena è il caso peggiore.

### 2. Vento spento da lontano

- **Che cosa fanno gli altri.** Fortnite smette di calcolare il vento oltre una distanza scelta dagli artisti, perché lontano non si distingue ([Epic](https://www.unrealengine.com/tech-blog/bringing-nanite-to-fortnite-battle-royale-in-chapter-4)). Horizon Zero Dawn fa lo stesso ([piano del 29/12](piano-2026-12-29.md)).
- **Da noi, letto nel codice.** Con FSR 2 un materiale che usa `TIME` per spostare i vertici esce dalla passata normale ed entra in una passata a parte, dove il programma dei vertici gira due volte: una per la posizione di adesso, una per quella di prima (`render_forward_clustered.cpp`, `RENDER_LIST_MOTION`; `scene_forward_clustered.glsl`, `MOTION_VECTORS`). Le 5.469 piante basse usano `foglie_porto` con il vento a ogni distanza.
- **Quanto si perde.** A 26 m, in QHD, 2 cm di oscillazione sono circa un punto (calcolo con il campo di 53° del gioco). Preso un punto a caso fra le piante, circa il 61% di quelle entro 140 m sta oltre i 26 m.
- **Come.** Un secondo materiale senza vento per il terzo livello, che comincia già a 26 m. **Gli alberi nuovi lo fanno già** (`chioma_porto_l.gdshader`): è un nostro metodo da estendere. Per i pini (5 cm, terzo livello da 40 m) lo spostamento è di circa due punti: va guardato.
- **Da controllare:** il passaggio a 26 m, perché la pianta ferma deve stare nella posizione media di quella mossa.
- **Prova piccola.** Una voce in `tools/godot/harbour_trials.gd` che cambia il materiale del terzo livello; promontorio, pineta e rupe A.

### 3. Pini fuori dai trasparenti quando c'è FSR 2

- **Da noi, letto nel codice.** I pini stanno fra i trasparenti per avere i bordi sfumati dall'antialias MSAA. Con FSR 2 il gioco spegne l'MSAA (`effective_antialiasing` in `graphics_settings.gd`), ma `chiome_porto.gdshader` li tiene lì lo stesso, perché usa `ALPHA_ANTIALIASING_EDGE`.
- **Che cosa costa.** Si disegnano da dietro in avanti, uno alla volta, e non scrivono il proprio movimento: FSR 2 non sa che gli aghi si muovono. AMD cita proprio gli oggetti trasparenti fra i casi difficili per FSR 2.
- **Come.** Con FSR 2 acceso si passa al ritaglio netto, già scritto in `foglie_porto.gdshaderinc` (basta non definire `BORDI_SFUMATI`).
- **Attenzione:** passando fra gli opachi, anche i pini entrano nella passata del movimento. Il guadagno può essere piccolo, e per questo si prova insieme al punto 2. Da confrontare sfarfallio, bordi e ombra. Il ritaglio delle carte dei pini è già stato scartato: questa è un'altra cosa.

### 4. Una lanterna che forse non riposa mai

- **Che cosa fanno gli altri.** Le ombre delle luci ferme si tengono in memoria e si ridisegnano solo se qualcosa cambia. Godot lo fa già per le lanterne.
- **Da noi, letto nel codice.** Basta **un solo** oggetto con materiale animato dentro l'ombra di una lanterna perché Godot la ridisegni tutta a ogni fotogramma (`renderer_scene_cull.cpp`, `animated_material_found`). Attorno alla lanterna in (34; 6,19; -14) ci sono 11 piante con il vento entro 8,5 m, e la luce arriva a 7,5. Attorno alle altre quattro del nodo `Lanterne` nessuna; le altre luci del porto non sono state controllate.
- **Come.** Togliere le piante basse dalla `shadow_caster_mask` di quella lanterna. Hanno già uno strato loro (`LOW_LAYER`), usato per la luce del cielo; quelle sopra i 70 cm vanno aggiunte.
- **Prova piccola.** Contare i triangoli d'ombra di quella luce a gioco fermo, con lo strumento del lavoro sulle ombre.

### 5. L'ombra di Wren da una sola lanterna

- **Che cosa fanno gli altri.** Cyberpunk 2077 mette un tetto alle luci locali con ombra e separa ciò che è fermo da ciò che si muove ([CD Projekt RED](https://history.siggraph.org/wp-content/uploads/2022/06/2021-Talks-Dybisz_Shadows-Optimizations-in-Cyberpunk-2077.pdf)).
- **Da noi, letto nel codice.** Quando Wren si muove, Godot ridisegna per intero l'ombra di **ogni** lanterna che la raggiunge. Escluderla con `shadow_caster_mask` non basta: conta la `light_cull_mask`.
- **Come.** Il corpo visibile non fa ombra; la fanno copie invisibili su uno strato a parte, che solo la lanterna più vicina vede. Le altre restano ferme in memoria.
- **Rischio:** togliere a Wren l'ombra delle lanterne è già stato scartato. Qui ne resta una, e il passaggio da una lanterna all'altra non deve scattare.

### 6. Letture delle texture a campione

- **Che cos'è.** Invece di leggere e mescolare più texture per ogni punto, se ne legge una a caso e la media la fa l'antialias nel tempo. NVIDIA misura fino a 7,9 volte più veloce nel suo caso migliore, su una RTX 4090 in 4K con DLSS ([studio del 2024](https://arxiv.org/html/2407.06107v1)).
- **Da noi.** FSR 2 è sempre acceso, quindi la condizione c'è. `superficie_porto.gdshader` ha 13 righe che leggono texture, `sabbia.gdshader` 11.
- **Limiti.** Gli autori segnalano tremolii e scie in movimento, e FSR 2 non è DLSS. Una scheda del 2019 può guadagnare molto meno. È la più incerta delle sette: prima un solo materiale, a camera ferma e in movimento.

### 7. Piante lontane a gruppi

Ogni pianta bassa è oggi tre nodi separati, circa 16.400 in tutto. Con il vento spento (punto 2) quelle lontane si possono unire per zona. Aiuta il processore, che nelle misure non frena: si fa solo se la misura mostra il contrario. Le celle da 20 m sono già state provate a Eight Vales senza guadagno (E-74).

## Trovate e scartate

| Tecnica | Chi la usa | Perché no |
|---|---|---|
| Calcolo a precisione variabile via software | [DOOM: The Dark Ages](https://developer.microsoft.com/en-us/games/articles/2026/04/variable-rate-compute-shaders-doom-the-dark-ages/), 1-2 ms | Chiede un motore che separa forma e colore; Godot Forward+ non lo fa. La versione della scheda da noi ha dato 0 ms |
| Luci scelte a campione | [HypeHype e Unreal (MegaLights)](https://advances.realtimerendering.com/s2025/) | Motore da riscrivere; serve a chi ha centinaia di luci |
| Ray tracing e luce indiretta in tempo reale | [Assassin's Creed Shadows, idTech 8](https://advances.realtimerendering.com/s2025/) | La nostra scheda non ha le unità dedicate |
| Ultima fascia d'ombra disegnata solo al caricamento | [Book of the Dead, Unity](https://www.slideshare.net/slideshow/unite-berlin-2018-book-of-the-dead-optimizing-performance-for-high-end-consoles/113340970): ombre da 13 a 7,9 ms insieme ad altri quattro interventi | In Godot 4.7.2 serve modificare il motore, e il nostro sole si muove |
| Ombre lontane cotte nella luce | Funzione di Godot (`LightmapGI`) | Valgono per un sole fermo |
| FSR 3, FSR 4, XeSS, fotogrammi generati | Molti giochi | Non ci sono in Godot 4.7.2; si aggiungono solo con programmi esterni che si infilano nel gioco |
| Foglie come geometria piena invece di ritagli | [Fortnite](https://www.unrealengine.com/tech-blog/bringing-nanite-to-fortnite-battle-royale-in-chapter-4) | Senza Nanite moltiplica i triangoli, che sono già il nostro problema |

Già nell'elenco del 28/12 e ancora senza prova: vernici più semplici da lontano, visibilità calcolata prima, scelta di che cosa disegnare dalle aperture delle stanze. Restano valide.

## Quali lavori toccano

| Lavoro | Punti |
|---|---|
| Causa del crollo in QHD | 1 |
| Promontorio e pineta | 2, 3, 7 |
| Ombre e luci al tramonto | 4, 5 |
| Nessuno per ora | 6 |

## Limiti di questa ricerca

- Nessuna prova in gioco. I punti da 2 a 5 dicono che un lavoro in più esiste, non quanto pesa.
- Le pagine web sono lette tramite un riassunto automatico, non parola per parola. Di Book of the Dead non sono state lette le ultime pagine; di SIGGRAPH 2025 e 2026 solo i sommari.
- Non trovato: una relazione tecnica sulle prestazioni di Ghost of Yōtei, Clair Obscur o Kingdom Come: Deliverance 2, né un gioco realistico in Godot che pubblichi misure utili.
- La pagina di Microsoft sulle priorità è stata letta nella versione ceca, tradotta.
