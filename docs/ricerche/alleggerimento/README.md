# Alleggerire il gioco senza perdere qualità

Che cosa pesa davvero nel porto, misurato il 29/12: [classifica dei costi](classifica-costi-porto.md).

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [fluidita](../../tecniche/fluidita.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026, chiesta da Valerio. **Niente installato, provato o misurato di nuovo**: i numeri nostri sono quelli già nel repo.
Non ripete [ottimizzazione](../../tech/ottimizzazione-godot-gtx1660.md), [tecniche nuove](../../tech/tecniche-nuove-rendering-2026-12.md) e [memoria texture](../../tech/memoria-texture.md).

Il [piano del 1/1/2027, approvato](piano-2027-01-01.md), quello [del 29/12/2026](piano-2026-12-29.md), il [registro delle misure](../../misure/REGISTRO.md) e le altre pagine: [vegetazione fitta e fotogrammi stabili](vegetazione-e-stabilita.md) (29/12: studi, fattibilità in Godot 4.7, proposte per la rupe) e [classifica dei costi](classifica-costi-porto.md).

**Sprechi del porto, 2/1/2027:** [setaccio di memoria, calcoli e disco](setaccio-2027-01-02.md), in ordine di guadagno. [Terzo giro](setaccio-terzo-giro-2027-01-02.md), con orme, laccio, lampo e immagini. [Quarto giro](setaccio-quarto-giro-2027-01-02.md), con viso di Wren, velo d'acqua ed errore del registro.

**Da provare, 2/1/2027:** [altre tecniche degli studi](tecniche-nuove-2027-01-02.md), sette proposte in ordine e quelle scartate. [Secondo giro](tecniche-nuove-giro-2-2027-01-02.md): cinque proposte nuove e l'esito delle prime sette. [Terzo giro](tecniche-nuove-giro-3-2027-01-02.md): cinque proposte, quasi tutte per la cittadina.

**Che cosa provare e in che ordine:** [scaletta delle prove](scaletta-prove.md), unica per tutti i giri.

## In breve

- **Non ho trovato nulla che recuperi 3-8 ms in QHD lasciando l'immagine identica.** Quello che lascia l'immagine uguale vale, a stima, frazioni di ms fino a 1-2 ms.
- Per 3-8 ms bisogna disegnare meno pixel del 3D, e allora l'immagine cambia: va guardata e approvata.
- **Aggiornamento del 29/12, misurato da noi:** nel porto FSR 2 al 67% toglie 5,3 ms in QHD e 3,3 in Full HD rispetto alla risoluzione piena con il suo antialiasing. La riga sotto, presa da un'altra scena e un'altra scheda, qui non vale.
- **FSR 2 non è la scorciatoia.** Ha un costo fisso alto: in una prova su Godot 4.6, al 67% è andato più piano del nativo senza anti-aliasing.

## Da dove si parte (misure del repo)

| Misura | Valore | Fonte |
|---|---|---|
| QHD: arrivo / borgo / borgo dall'alto / piazza dall'alto | 17,1 / 19,8 / 24,9 / 23,9 ms | tecniche-nuove-rendering, PR 638 |
| Gola di Eight Vales, 1080p | 17,0 ms: decorazione 5,2, oggetti 2,9, ombre 2,8; CPU di render 4,7; limitata dalla scheda grafica | nota-stato-ottimizzazione, 23/12 |
| Metà dei pixel per lato nella gola | -4,7 ms | stessa nota |
| Triangoli d'ombra che nessuna parte della vista raccoglie | borgo 23%, dall'alto 17%, piazza 24% | memoria-texture |
| Errore dal riferimento, borgo con camera in moto | nativo 4x 3,24 · bordi pieni 4,66-4,71 · FSR 2 a metà pixel per lato 6,26 (su 255) | tecniche-nuove-rendering |

## FSR 2 e le alternative

**Costo del solo FSR 2** (tabella di AMD per FSR 2.3.3 in DirectX 12, uscita 2560x1440, modo Qualità; Godot usa la 2.2 in Vulkan):
RX 5700 XT 1,1 ms, Vega 56 1,9 ms, RX 590 2,3 ms. La GTX 1660 Super non c'è: **stimo** 1,5-2,3 ms.

**In Godot** (video di ZetBit, Godot 4.6.2, RX 7700 XT, 1920x1080, fps medi, una sola scena):

| Impostazione | fps |
|---|---|
| Nessun AA / FXAA / SMAA / MSAA 2x / MSAA 4x | 67,6 / 67,9 / 67,2 / 66,7 / 65,7 |
| TAA | 54,6 (oltre 3 ms in più) |
| Bilineare o FSR 1 al 67% / al 50% | circa 82 / circa 89 |
| FSR 2 al 67% / al 50% / al 100% | 63,1 / 66,2 / 54,5 (+3,7 ms) |

Lì il costo di FSR 2 è più alto di quanto dica la tabella di AMD, su una scheda più forte della nostra.
In una vista più larga dello stesso video torna un piccolo guadagno (81,5 contro 77,8). Con la CPU come limite nessuna scala cambia nulla.

**Quanto si nota**

- Bilineare sotto il 100%: tutto più morbido; a metà pixel per lato i bordi diventano scalini larghi e sfumati.
- FSR 1: tiene i bordi più netti, ma se parte da un'immagine con scalette le esalta (mattoni "sgranati" nel video, che lo prova senza AA).
  La guida di Godot chiede MSAA o TAA sotto: noi abbiamo già MSAA 2x.
- FSR 2: bordi molto puliti e fermi; ha l'anti-aliasing suo (ignora il TAA). Come ogni effetto nel tempo ammorbidisce il movimento e può lasciare scie.
  Nella nostra misura con camera in moto l'errore è quasi il doppio del nativo.
- La guida di Godot indica nitidezza di FSR 0,2 (0 massima, 2 minima) e corregge da sola le mipmap con `log2(scala)`.

In megapixel disegnati in QHD: 100% = 3,69; 85% = 2,66; 75% = 2,07; 67% = 1,65.

## Che cosa lascia l'immagine uguale

| Leva | Che cosa dicono le fonti | Da noi |
|---|---|---|
| Ombre inutili | Godot: con 4 fasce un oggetto che le attraversa tutte è disegnato 5 volte. Decima interroga le ombre a parte, con dettaglio più lasco | Lanciatori semplificati già in uso; restano i triangoli d'ombra che nessuno vede |
| Livelli di dettaglio | La soglia `mesh_lod_threshold` di Godot a 1 pixel è data come impercettibile; alzarla si vede poco ma si vede | Non è "identica": solo con confronto |
| LOD a mano fatti male (Bart Wilmink, GodotCon 2026) | Se si imposta la dissolvenza del materiale senza `visibility_range`, tutti i livelli restano disegnati sempre: sembra giusto e costa doppio | Controllo utile sui nostri pezzi a due livelli |
| Occlusione | La guida avverte che può non valere il costo in scene aperte | **Già provata in Eight Vales senza guadagno (E-74): non riproporre lì** |
| Unire copie identiche | Meno chiamate di disegno, lavoro di CPU | Libera soprattutto memoria; la gola è limitata dalla scheda grafica |

Scartati già da noi: precisione adattiva (0 ms), ombre a metà distanza e celle di piante da 20 m (E-74).

## Tre prove

| # | Prova | Dove | Guadagno atteso | Come si misura |
|---|---|---|---|---|
| 1 | **Ombre che non si vedono mai**: elencare i primi oggetti di `shadow_idle` e togliere la loro ombra | borgo e piazza delle Pianure | Stima: qualche decimo di ms (tutte le ombre valgono 2,8 ms nella gola) | Stessa vista prima e dopo, tre giri, differenza fra immagini |
| 2 | **Confronto alla cieca delle scale in QHD**: nativo, FSR 1 all'85% e al 77%, FSR 2 al 75%, sempre con MSAA 2x (FSR 2 usa il suo) | le quattro viste in QHD, ferme e con camera in moto | FSR 1 all'85%: circa il 28% di pixel in meno, a stima 2-4 ms nei borghi. FSR 2 al 75%: da circa zero a poco | ms e memoria video, ritagli al 100% affiancati senza etichette per Valerio, errore su 255 |
| 3 | **Controllo automatico dei doppi disegni**: cercare coppie di livelli con dissolvenza ma senza intervallo di visibilità, e intervalli che si sovrappongono | tutti i livelli | Solo se ne trova; altrimenti zero | Triangoli disegnati dalla lente prima e dopo |

## Fonti: che cosa ho letto davvero

Lette per intero (le parti sul tema):
- Godot 4.7: [scala di risoluzione](https://docs.godotengine.org/en/4.7/tutorials/3d/resolution_scaling.html), [anti-aliasing](https://docs.godotengine.org/en/4.7/tutorials/3d/3d_antialiasing.html),
  [occlusione](https://docs.godotengine.org/en/4.7/tutorials/3d/occlusion_culling.html), [intervalli di visibilità](https://docs.godotengine.org/en/4.7/tutorials/3d/visibility_ranges.html),
  [LOD delle mesh](https://docs.godotengine.org/en/4.7/tutorials/3d/mesh_lod.html), [ombre](https://docs.godotengine.org/en/4.7/tutorials/3d/lights_and_shadows.html)
- Video [prove di anti-aliasing e upscaling in Godot](https://www.youtube.com/watch?v=a38KDd1NhTo) (ZetBit, trascrizione e due fotogrammi)
- Video [LODs demystified](https://www.youtube.com/watch?v=etvs8CynGqg) (Bart Wilmink, GodotCon 2026, trascrizione, senza fotogrammi)

Lette in parte:
- [Manuale FSR 2 di AMD](https://gpuopen.com/manuals/fidelityfx_sdk/techniques/super-resolution-temporal/): tabelle dei costi e limiti, non l'algoritmo
- [Decima: visibilità di Horizon Zero Dawn](https://www.guerrilla-games.com/media/News/Files/GCAP2017_DecimaVisibility.pdf): solo un riassunto automatico
- Video [Where every millisecond counts](https://www.youtube.com/watch?v=d8HF2WPcHqU) (SceneTree): solo i passi cercati per parole; riguarda visori e telefoni, poco utile per noi

Solo trovate: [ombre memorizzate di CryEngine](https://www.cryengine.com/docs/static/engines/cryengine-3/categories/1114113/pages/21267738) e [corpi semplici per le ombre](https://www.cryengine.com/docs/static/engines/cryengine-3/categories/1114113/pages/21268752): la pagina non restituisce il testo.

## Le ombre di sera nel porto nuovo (28/12/2026)

Il porto a 2560 × 1440 di sera costa 23 ms nella rimessa, contro i 16,7 che servono per 60 fps. Contati i triangoli nel cloud:
la vista ne disegna circa 1 milione, le ombre da 3,4 a 7,5 milioni. I millisecondi si misurano sul PC con
`tools/misure/giro_misure.py`; fino ad allora queste sono prove, non tecniche approvate.

| Prova | Triangoli in meno per fotogramma | Immagine | Stato |
|---|---|---|---|
| Fondale del mare fuori dalle ombre (`harbour_sea.gd`) | 1,9 - 3,1 milioni | a tempo fermo, insieme alla riga sotto: identica in 11 confronti su 12 (mezzogiorno e sera; spiaggia, acqua bassa, strada, promontorio), 75 pixel nell'altro | nel gioco, manca il PC |
| Otto posti grandi per le ombre delle luci (`narrows_porto.gd`) | circa 1 milione dove si vedono più di quattro luci; sul PC forse meno | bordi delle ombre delle lanterne appena diversi da vicino | nel gioco, manca il PC |
| Corpo leggero di Wren per le sole lanterne | fino a 1,4 milioni | da provare | aspetta il corpo leggero |
| Fuochi che oscillano senza rifare l'ombra ogni volta | fino a 1,5 milioni | da provare | lavoro delle stanze |
| Ombre fisse e mobili in memorie separate | - | - | scartata: Godot 4.7 non la offre senza modificare il motore |

Perché le luci si ridisegnavano anche a gioco fermo: ogni luce a tutto tondo occupa due riquadri nella mappa delle ombre. Con la
divisione di partenza i riquadri grandi sono otto, cioè quattro luci; le altre provano a prendersi un posto grande appena possono, e chi
cambia posto si ridisegna. Il motore aspetta almeno mezzo secondo prima di spostare una luce: nel cloud, dove un fotogramma dura
di più, accade a ogni fotogramma; sul PC sarebbe uno scatto ogni tanto.

Per confrontare due immagini il gioco in pausa non basta: le nuvole continuano a passare e cambiano la luce. Serve anche
`Engine.time_scale` quasi a zero (zero esatto rompe le posizioni).

Fonti:
- [Shadows Optimizations in Cyberpunk 2077](https://history.siggraph.org/wp-content/uploads/2022/06/2021-Talks-Dybisz_Shadows-Optimizations-in-Cyberpunk-2077.pdf)
  (CD Projekt RED, SIGGRAPH 2021, letto): corpi diversi dei personaggi per le ombre, oggetti fissi e mobili separati, tetto alle luci locali con ombra. Non dà millisecondi.
- [CSM Scrolling](https://advances.realtimerendering.com/s2012/insomniac/Acton-CSM_Scrolling(Siggraph2012).pdf) (Insomniac, SIGGRAPH 2012, riassunto automatico):
  l'ombra delle cose ferme si tiene da un fotogramma all'altro; circa il 70% della geometria fissa non va ridisegnata.
- [Knockout City, un fotogramma smontato](https://velanstudios.com/post/knockout-city-frame-breakdown) (Velan Studios, riassunto automatico): una fascia d'ombra disegnata solo al caricamento, occlusione a metà risoluzione. Senza tempi.
- [Ombre in Unity HDRP](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.1/manual/Shadows-in-HDRP) (riassunto automatico): ombre tenute in memoria per luce, e che cosa succede quando i posti finiscono.
- Sorgente di Godot 4.7.2 (letti i passi): [renderer_scene_cull.cpp](https://github.com/godotengine/godot/blob/4.7.2-stable/servers/rendering/renderer_scene_cull.cpp),
  [light_storage.cpp](https://github.com/godotengine/godot/blob/4.7.2-stable/servers/rendering/renderer_rd/storage_rd/light_storage.cpp): quando un'ombra si ridisegna e come si assegnano i posti.

## Misure sul PC del 29/12/2026

Tabelle in [dati](dati/), prese sulla GTX 1660 Super: porto voce per voce, stanze con Full HD e Wren, [prove di alleggerimento, acqua e sabbia](dati/prove-acqua-sabbia-2026-12-29.md). La lettura d'insieme è nella [classifica dei costi](classifica-costi-porto.md).
