# Altre tecniche, secondo giro (2/1/2027)

Chiesto da Valerio. Continua le [sette del primo giro](tecniche-nuove-2027-01-02.md). **Solo ricerca: nessuna modifica al gioco, nessuna misura nuova sul PC.**
Traguardo: 60 fps stabili a 2560 × 1440 sulla GTX 1660 Super, con FSR 2 al 67% (D-086, D-096).

"Letto nel codice" vuol dire scritto nel sorgente di Godot 4.7.2 (`4.7.2-stable`) o nel nostro. "Stima" è un mio conto, non una misura.

## Che fine hanno fatto le prime sette

| # | Tecnica | Esito al 2/1, mattina |
|---|---|---|
| 1 | Direct3D 12 | in coda sul PC |
| 2, 3 | Vento fermo lontano, pini netti | nel gioco (PR 1069). Con le ombre leggere dell'erba, misurate insieme: promontorio 41 → 45 fps, pineta 41 → 48, a mezzogiorno |
| 4 | Lanterna senza piante mosse dal vento | approvata (PR 1095): porta al tramonto 53 → 55 fps |
| 5 | Ombra di Wren da una sola lanterna | da non fare per ora, vedi [sotto](#le-due-rimaste-del-primo-giro) |
| 6 | Texture a campione | prima una prova che dice se può servire, vedi [sotto](#le-due-rimaste-del-primo-giro) |
| 7 | Piante lontane a gruppi | non serve: il processore non frena |

## Da provare, in ordine di resa attesa

| # | Tecnica | Dove serve | Resa attesa in QHD | Si vede? | Fatica |
|---|---|---|---|---|---|
| 1 | Ombre del sole e del cielo con metà letture e **stessa larghezza del bordo** | rupe A e porta al tramonto; forse ovunque | circa +3 fps al tramonto (1,1 ms già misurati) | Non dovrebbe; possibile grana fine | Minima: tre valori |
| 2 | Vento delle foglie calcolato nel mondo | promontorio, rupe A, pineta | Non stimata; indizio forte | No | Minima: poche righe |
| 3 | Ombra del cielo aperto tenuta ferma | rupe A e porta al tramonto | Non stimata; prima si misura il tetto | Poco: Wren perde quell'ombra, già molto sfumata | Media |
| 4 | Immagini di servizio dei materiali in formato leggero | memoria video | circa 85 MB, nessun fps | Da guardare sui riflessi | Bassa |
| 5 | Foglie lette meno fini con FSR 2 | promontorio, pineta | Piccola, non stimata | Da guardare: meno brulichio o foglie più morbide | Minima |

I guadagni non si sommano: 1 e 3 toccano la stessa voce.

### 1. Metà letture, stesso bordo

- **Che cosa fanno gli altri.** Call of Duty: Advanced Warfare legge 8 punti e gira il disegno delle letture a ogni fotogramma, così la grana la toglie l'antialias nel tempo. Bevy ha ripreso il metodo ([richiesta 8006](https://github.com/bevyengine/bevy/pull/8006), che cita il gioco).
- **Perché riaprire una prova scartata.** Il 29/12 un gradino di morbidezza in meno al tramonto faceva risparmiare in media 1,1 ms in QHD con FSR 2 (fino a 1,6), ma "il bordo si stringe". Letto nel codice: quel gradino fa **due** cose insieme. Dimezza le letture (da 16 a 8) e stringe il bordo di un terzo (raggio da 3 a 2, `renderer_scene_render_rd.cpp`). Basta allargare la sfumatura di 1,5 volte e il bordo torna largo come prima.
- **Lo abbiamo già fatto altrove:** è la tecnica ["ombra del sole con metà letture"](../../tecniche/luce.md#ombra-del-sole-con-metà-letture) di Stillmere e delle Pianure, 0,6-1,4 ms in meno e differenza media 0,14 su 255. Nel porto non c'è.
- **In più, con FSR 2** Godot gira davvero le letture a ogni fotogramma (`taa_frame_count`): la grana ha modo di sparire. Quando si fece la prova sulle altre terre FSR 2 non c'era.
- **Al tramonto vale doppio:** le luci con ombra morbida sono due, sole e cielo aperto.
- **Come.** In `narrows_porto.gd`, `_filter_shadows`: `SOFT_MEDIUM` al posto di `SOFT_HIGH`; `sun_shadow_blur` da 1,0 a 1,5; `OpenSky.shadow_blur` da 2,5 a 3,75. La notte resta com'è.
- **Conto:** 1,1 ms in meno portano 50 fps a circa 53 e 56 a circa 60. Di giorno con FSR 2 non è mai stato misurato.
- **Prova che lo dimostra:** tre versioni (oggi; metà letture; metà letture e bordo allargato) a rupe A, porta e banchina al tramonto, promontorio a mezzogiorno. Fps e ritagli al 100% dei bordi, fermi e con la camera che scivola. Passa se il bordo è largo uguale e non si vede grana. Senza FSR 2 restano le 16 letture.

### 2. Il vento che rifà un conto inutile per ogni vertice

- **Letto nel codice.** `foglie_porto.gdshaderinc` e `chiome_alberi.gdshaderinc` trovano la spinta del vento nel mondo, poi calcolano `inverse(MODEL_MATRIX)` **per ogni vertice** per riportarla nel modello. Subito dopo il motore la rimoltiplica per la matrice diritta: i due conti si annullano. Lo fanno anche le foglie ferme, in ogni passata: profondità, colore e ombre.
- **Come.** `render_mode world_vertex_coords`: il motore consegna i vertici già nel mondo e si scrive solo `VERTEX += spinta`. Cambia anche la lettura della posizione, che non va più moltiplicata. Normali e tangenti le converte il motore.
- **Perché può pesare.** Nella festuca frena il numero di vertici, non il colore: la luce calcolata sui vertici ha reso zero, mentre togliere **una** delle esecuzioni di questo stesso programma (orologio del mare, PR 1089) ha reso 2-3,8 fps. Qui si alleggeriscono quelle che restano.
- **Si vede?** La matematica è la stessa; può cambiare qualche punto per arrotondamento.
- **Limite:** il compilatore della scheda potrebbe già semplificare una parte del conto. Per questo non do una stima.
- **Prova:** promontorio, rupe A e pineta, giorno e tramonto, dopo l'unione della PR 1089 (stessi file). Immagini con il vento fermo: attesi zero punti diversi, salvo arrotondamenti.

### 3. L'ombra del cielo aperto tenuta ferma

- **Che cosa fanno gli altri.** Unity HDRP tiene in memoria le ombre degli oggetti fermi e ridisegna solo quelli che si muovono ([guida](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.1/manual/Shadows-in-HDRP)). Godot lo fa solo per lampade e faretti, mai per le luci come il sole.
- **Da noi, letto nel codice.** `OpenSky` non gira mai: cambia solo la sua forza. Però è una luce direzionale, quindi Godot rifà la sua ombra a ogni fotogramma.
- **Idea nostra.** Sostituirla con un faretto lontanissimo e stretto, che copre tutto il porto: i raggi arrivano quasi paralleli e l'ombra resta in memoria. Legge anche meno punti (4 invece di 16).
- **Quanto può valere.** Il 29/12 luce e ombra del cielo aperto costavano fino a 5,3 ms a rupe A al tramonto, a risoluzione piena e prima degli alleggerimenti. Oggi è meno, e non sappiamo quanto.
- **Ostacoli:**
  - basta un solo oggetto animato nella sua ombra per ridisegnarla tutta: fuori le piante mosse dal vento (o dentro con una copia ferma), e da controllare gru, zattera e sacchi;
  - il corpo visibile di Wren non deve fare ombra, e la sua copia d'ombra va tenuta fuori dal faretto: Wren perde l'ombra di questa luce;
  - una mappa da 2048 punti su circa 170 m dà 8 cm a punto: va bene solo perché il bordo è già largo;
  - con una sola luce direzionale il sole riceve tutta la mappa delle ombre: il suo bordo cambia e va ritarato.
- **Prova in due passi.** Prima il tetto, senza costruire nulla: a rupe A e porta al tramonto si spegne solo l'ombra di `OpenSky`, poi tutta la luce. Se l'ombra vale meno di 1 ms ci si ferma. Si fa **dopo** la 1, che abbassa già questa voce.

### 4. Immagini di servizio in formato leggero

- **Che cosa fanno gli altri.** Unreal comprime le immagini di servizio dei materiali (occlusione, ruvidità, metallo) in DXT1 con l'impostazione "Masks" ([documentazione](https://docs.unrealengine.com/4.27/RenderingAndGraphics/Textures/TextureCompressionSettings)). DXT1 occupa metà di BC7.
- **Da noi.** Tutte le `_orm` del porto sono in BC7. Secondo la lente dell'1/1 ne sono caricate 29. Tolte le tre di ferro e vernice, sono 262 MB; con la riduzione appena approvata delle immagini dei materiali ne restano circa 170. In DXT1 diventano 85: **circa 85 MB liberi, a pari risoluzione**.
- **Errore, provato in cloud** su ritagli di sei immagini, con il compressore di Pillow e non con quello di Godot. Nelle quattro di pietra, legno e quercia la ruvidità si sposta in media di 1,5-2,7 livelli su 255. Il ferro di 4,4. Nella vernice scrostata il metallo sbaglia di 10 in media e fino a 94: **ferro, ferro battuto e vernice restano in BC7**.
- **Come.** `compress/high_quality=false` nei file `.import` di quelle immagini. Le normali e i colori non si toccano.
- **Trappola:** se il canale del metallo fosse zero ovunque, Godot sceglierebbe un altro formato, grande quanto BC7. Nelle immagini caricate non succede.
- **Prova:** conto della memoria prima e dopo, e riflessi radenti a 0,5 m su pietra bagnata, legno e quercia. Da fare insieme alla riduzione delle immagini, che tocca gli stessi file.

- **Esito (2/1/2027, pomeriggio):** provata con il compressore di Godot. Sedici immagini su 29 restano uguali a occhio: 72,7 MB in meno invece di 85 nel punto peggiore, 17,3 lontano dalle stanze. Le altre restano in BC7 ([scheda](../../tecniche/fluidita.md#ruvidità-e-occlusione-in-formato-leggero)).

### 5. Foglie lette troppo fini

- **Letto nel codice.** Con FSR 2 al 67% Godot legge già tutte le texture più fini di 0,58 livelli (`renderer_viewport.cpp`). Le foglie chiedono di loro altri 0,7 livelli: in tutto circa 1,3, più del dettaglio che lo schermo può mostrare. In più, la correzione che tiene piene le chiome lontane conta solo lo 0,7.
- **Che cosa può dare.** Meno letture sparse e, forse, meno brulichio delle foglie in movimento. Il colore delle foglie però oggi pesa poco, quindi mi aspetto poco.
- **Prova:** con FSR 2 togliere lo 0,7; promontorio e pineta, fermi e con la camera che scivola. Vale soprattutto come prova di nitidezza.

## Le due rimaste del primo giro

- **5, ombra di Wren da una sola lanterna: non ora.** Alla porta vale circa 1,5 milioni di triangoli. Togliere 2,3 milioni di triangoli d'ombra nello stesso punto ha reso 0,66 ms sul PC: in proporzione sono circa 0,4 ms, cioè **poco più di 1 fps, e solo mentre Wren si muove**. In cambio si vede. Da riprendere solo se alla porta manca esattamente quello. Prova piccola: spegnere l'ombra di Wren per tutte le lanterne mentre cammina; quel numero è il massimo ottenibile.
- **6, texture a campione: prima il tetto.** È la più rischiosa per la grana e nessuno ha misurato quanto pesano le texture con FSR 2. Prova piccola, mezz'ora: dare a `superficie_porto` e `sabbia` un colore unito, senza texture, a porta, banchina e spiaggia. Se si guadagnano meno di 2 ms la tecnica si scarta. Lo stesso numero decide anche sulle "vernici più semplici da lontano" del 28/12.

## Trovate e scartate

| Tecnica | Perché no |
|---|---|
| Togliere le piante dalla prima passata di sola profondità | Godot ci mette per forza tutto ciò che è opaco (`render_forward_clustered.cpp`); spegnerla per tutti toglie la profondità all'occlusione leggera appena approvata |
| Ombre ferme del cielo cotte nella luce (`LightmapGI`) | Obbliga a cuocere la luce di tutto il porto; il punto 3 ottiene lo stesso senza cottura |
| Ombre del sole fuori dalla vista | Già calcolato e scartato con la PR 1101: meno di 1 fps |
| Godot 4.8 | Da quanto letto, per le prestazioni porta il caricamento delle texture a pezzi, già provato da noi con sfocature, e una gestione più rapida dei nodi, che oggi non frenano ([Linuxiac](https://linuxiac.com/godot-4-8-game-engine-released-with-texture-streaming-native-3d-trails/)) |
| SIGGRAPH 2026 | Nell'[elenco degli interventi](https://advances.realtimerendering.com/s2026/index.html) ci sono ray tracing, volumi e ricostruzione per PS5 Pro: niente per una scheda del 2019 |

## Ordine consigliato sul PC

1. **Prova unica al tramonto:** punto 1, più i due tetti (ombra di `OpenSky`, superfici senza texture). Sono solo interruttori nel banco.
2. **Punto 2**, appena entra la PR 1089.
3. **Punto 4**, insieme alla riduzione delle immagini già approvata.
4. Punto 3 solo se il suo tetto supera 1 ms. Punto 5 per ultimo.

## Limiti

- Nessuna prova in gioco: i numeri in fps sono conti sulle misure vecchie.
- Le pagine web sono lette tramite un riassunto automatico. La fonte di Call of Duty è citata da Bevy, non letta all'origine. Di Godot 4.8 è letta una notizia, non le note ufficiali.
