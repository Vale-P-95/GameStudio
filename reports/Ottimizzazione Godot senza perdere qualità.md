# Alleggerire Godot 4.7 senza togliere alcun pixel

Per portare il progetto a 1080p e 60 fps su una GTX 1660 Super senza perdere dettaglio, le leve sicure sono quasi tutte di organizzazione: meno nodi con variabili per istanza, shader compilati al caricamento invece che in gioco, GDScript tipizzato nei cicli per frame, vegetazione in MultiMesh per cella e misure ripetibili prima di ogni modifica. La VRAM si esaurisce per il numero di texture uniche caricate in una zona più che per la risoluzione di ciascuna, e a Stillmere parte del problema è già ricondotta alle variabili per istanza dello shader (E-41, E-50). Le leve che cambiano l'immagine, come la compressione BC7 delle texture, la distanza delle ombre, i LOD, gli impostor e l'FSR, esistono ma vanno proposte a Valerio con un diff e una soglia, non attivate. Il quadro è incompleto: quasi tutte le pagine ufficiali di Godot 4.7 non sono state lette e mancano i costi in millisecondi, quindi nessun risparmio è ancora misurato. La prima azione è quindi fissare la baseline.

Legenda: **[V]** verificato con fonte letta; **[N]** non verificato; **[I]** inferenza.

## Le azioni da fare, in ordine

1. Fissare la baseline: un commit, il percorso molo, canneto, arena, ritorno, tre run con GPU reale, screenshot in `production/qa/evidence/`. [I]
2. Stabilire se la gola di Eight Vales (16,9 ms) è limitata da CPU o GPU con Profiler e monitor di Godot, prima di toccare qualsiasi impostazione. [I]
3. Trovare i nodi con variabili per istanza (tinta, distanza di svanimento) a Stillmere e a Eight Vales, e spostare quei valori in vertex color o in texture di dati a parità di valore, con diff a zero. [I]
4. Inventariare le texture uniche per zona con formato, risoluzione e mipmap reali, senza cambiare nulla: è il dato che decide il budget VRAM. [I]
5. Compilare in caricamento terreno, vegetazione, outline e particelle, e attivare SDFGI, MSAA e ombre solo all'avvio. [V]
6. Tipizzare variabili e funzioni nei cicli per frame di creature e paesani, poi misurare il tempo di `_process`. [V]
7. Controllare che ogni tipo di vegetazione sia un MultiMesh per cella con una sola mesh e un solo materiale, e valutare l'alpha scissor al posto dell'alpha blend solo dopo diff. [V da repo]
8. Presentare a Valerio, con diff e soglia per ciascuna, le leve lossy: compressione texture, distanza ombre, FSR, LOD. [I]

## Il budget VRAM dipende da quante texture uniche carichi insieme

Godot documenta che una texture RGBA8 da 4096 pixel per lato, con mipmap, occupa 85,33 MiB in Lossless e 21,33 MiB in VRAM Compressed, cioè un fattore da 4 a 6, mentre i mipmap aggiungono circa il 33% ([importing_images.rst](https://github.com/godotengine/godot-docs/blob/master/tutorials/assets_pipeline/importing_images.rst)) [V]. Un formato a blocchi come BC7 usa 8 bit per pixel, quindi una texture 4K in BC7 con mip pesa circa 21,3 MiB, una 2K circa 5,3 MiB e una 1K circa 1,3 MiB [I, calcolo sui bitrate standard non letti in fonte]. Duecento texture 4K occupano così circa 4,2 GB, oltre il 90% del budget di 4,5 GB fissato dal repo, mentre cinquecento texture 2K ne occupano circa 2,6 GB [I]. Il terreno di Terrain3D, con 12 layer da 1K tra albedo e normal, pesa circa 32 MiB e non è il collo di bottiglia [I]. La GTX 1660 Super ha 6 GB di GDDR6 [N, specifica NVIDIA non letta], e parte della memoria va a sistema e driver, quindi il budget utile è inferiore [N].

Una nota di coerenza con la regola di Valerio: la compressione a blocchi cambia i pixel, quindi è una scelta lossy anche se il progetto la usa già per il terreno ([docs/tech/ottimizzazione-godot-gtx1660.md](/home/user/GameStudio/docs/tech/ottimizzazione-godot-gtx1660.md)). Va confrontata con la baseline con un diff e dichiarata come decisione, non presentata come ottimizzazione gratuita [I].

## Gli hitch di shader si spostano al caricamento, e il buffer delle variabili ha un costo fisso

Prima della 4.4 le pipeline venivano costruite quando un oggetto entrava in vista per la prima volta, e da lì nascevano gli scatti alla prima partita ([pipeline_compilations.rst](https://github.com/godotengine/godot-docs/blob/master/tutorials/performance/pipeline_compilations.rst)) [V]. Dalla 4.4 Godot usa ubershader con specialization constants e precompila al caricamento delle mesh e all'aggiunta dei nodi, ma solo con Vulkan, D3D12 o Metal: il renderer Compatibility non ha questa protezione [V]. Funzioni di render come MSAA, SDFGI, VoxelGI, ombre a 16 o 32 bit e ombre omni vanno attivate presto, altrimenti la pipeline si compila in gioco, e SDFGI, VoxelGI, SSR, SSAO e SSIL attivano anche il buffer normal/roughness [V, stessa fonte].

Dalla 4.5 lo shader baker in export (`Shader Baker > Enabled`, disattivo di default) precompila SPIR-V per Vulkan, DXIL per D3D12 e MIL per Metal. Non compila la pipeline finale del driver, non corregge gli hitch già presenti, aumenta il tempo di export e il PCK di qualche MB, e non funziona con Compatibility, web o export headless. Su Windows copre Vulkan e D3D12, su Linux solo Vulkan [V, stessa fonte]. Per la 4.7 non ho trovato una nota su compilazione o baker. L'unica modifica di rendering letta dalla pagina di rilascio è "Pass unique environment uniform buffer", senza numeri ([Godot 4.7](https://godotengine.org/releases/4.7/)) [V per il testo, N per l'effetto].

Il buffer delle variabili globali (`rendering/limits/global_shader_variables/buffer_size`) è una memoria condivisa per tutti i nodi con parametri per istanza. Il limite conta unità uniform e non byte, e il default di 65536 è quello discusso nell'issue [godot #85374](https://github.com/godotengine/godot/issues/85374) [V]. Il registro del repo documenta due aumenti: a 262144 (4 MB) in E-41 per i cespugli neri di Stillmere, poi a 1.048.576 (16 MB, circa 65.536 nodi) in E-50 per i tronchi di Cedar Deep, dove ogni nodo con valori propri occupa 16 posti ([docs/ERRORI.md](/home/user/GameStudio/docs/ERRORI.md)) [V, registro interno]. Il costo è una memoria fissa pagata sempre, anche quando i nodi non ci sono [I]. La via senza costo è avere meno nodi con parametri per istanza, spostando i valori in vertex color o in texture di dati, e va provata con diff [I].

## Lossless, lossy e trade-off: cosa si può fare senza chiedere

La regola del progetto è che l'output resti identico. Solo le voci della prima classe possono entrare nel default, le altre richiedono l'approvazione di Valerio.

| Tecnica | Classe | Nota e verifica |
|---|---|---|
| Tipizzare variabili e funzioni nei cicli per frame | Lossless | Il risultato non cambia. Nell'articolo ufficiale del 2020, in build di debug, le operazioni sono più veloci del 25-50% e le chiamate a classi native del 70-150% ([typed instructions](https://godotengine.org/article/gdscript-progress-report-typed-instructions)) [V]. Un test informale del 2024 riporta circa -55% su un solo run ([beep.blog](https://beep.blog/2024-02-14-gdscript-typing)) [V, dato debole]. |
| Precompilazione degli shader e attivazione di feature al caricamento | Lossless | Non cambia il pixel, sposta il costo. Verifica con il log dei hitch in gioco prima e dopo. [V] |
| MultiMesh per cella, una mesh per tipo | Lossless | Riduce i draw call. Limiti: una mesh, un materiale, nessuna collisione, nessun culling per istanza ([repo, §3](/home/user/GameStudio/docs/tech/ottimizzazione-godot-gtx1660.md)) [V da repo]. |
| Riordino di triangoli e vertici (vertex cache, vertex fetch) | Lossless da verificare | La geometria non cambia. Con blend o z-fighting l'ordine può cambiare il pixel: diff a zero. [V algoritmi, I effetto] |
| Occluder baked, mai spostati a runtime | Lossless | Costo CPU fisso; in esterni aperti il guadagno è probabilmente basso ([repo, §4](/home/user/GameStudio/docs/tech/ottimizzazione-godot-gtx1660.md)) [I]. |
| Meno nodi con variabili per istanza | Lossless | Stessi valori, diff a zero. [I] |
| Compressione texture BC7 o VRAM Compressed | Lossy | Fattore 4-6 di VRAM [V]. Cambia i pixel [I]. Richiede approvazione. |
| Distanza e cascate delle ombre, risoluzione dell'atlas | Lossy | Ombre tagliate o più sfocate. Richiede approvazione. |
| LOD di vegetazione, impostor, billboard, HLOD | Lossy | Cambia la silhouette a distanza e rischia il pop-in. Richiede approvazione. |
| FSR e scala di rendering | Lossy | Cambia l'immagine. La baseline del progetto già lo usa (design §5.5), va dichiarato. |
| SSAO, SSIL, SDFGI, nebbia volumetrica spenti | Lossy | Cambia illuminazione e atmosfera. Costo non misurato [N]. |
| Quantizzazione di vertici, normali ottaedriche, atlas di texture | Lossy | Spostamenti sub-pixel e bleeding ai bordi dell'atlas [I]. |
| VAT per la folla lontana | Lossy | Animazione campionata: perde il blend e la reazione al terreno [I]. |
| Mesh con compressione meshopt nel GLB | Non verificato | Riduce il disco, non la VRAM. Il supporto in Godot 4.7 non è confermato [N]. |

Due trade-off vanno tenuti presenti. Occluder e MultiMesh hanno costi CPU e limiti di gameplay. `AreaLight3D`, nuova in 4.7, è una luce in più e costa invece di alleggerire [I, da [release page](https://godotengine.org/releases/4.7/) che non riporta costi].

## CPU e draw call: organizzare il mondo costa zero in qualità

Il frustum culling è automatico in Godot, e la documentazione 4.8 raccomanda i MultiMesh per grandi quantità di copie, con accesso diretto al server oltre le migliaia di istanze ([Optimizing 3D performance](https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html)) [V, solo meta-descrizione letta]. Il repo applica un MultiMesh per cella da 32 m, con al massimo quattro LOD per asset, dalla documentazione di Terrain3D 1.2.0, mentre il progetto usa la 1.1.0: va verificato [V da repo, N sulla versione]. Su Terrain3D cambiare il numero di luci direzionali visibili può ricompilare lo shader, e la pagina suggerisce di portare l'energia a zero con un tween invece di spegnere la luce ([Terrain3D tips](https://terrain3d.readthedocs.io/en/latest/docs/tips.html)) [V]. Lo stesso indirizzo dice che disattivare il backface culling del terreno costa prestazioni, quindi conviene l'alternativa a doppia faccia per le ombre [V per il costo, I per l'equivalenza visiva].

Sullo streaming, il caricamento in background è pensato per le schermate di caricamento, e le segnalazioni di stallo sul forum riguardano soltanto i titoli, letti senza il corpo [V titoli, N contenuto]. Il costo più probabile è l'istanziazione dei nodi sul thread principale, non la lettura dei file [I]. Il registro segnala già un problema di collisione del terreno sui paesani (E-51) [V, registro interno], il cui costo fisico va misurato.

## Misurare prima di toccare: protocollo e problemi noti

Il protocollo è questo. Commit fisso con hash; scena a 1920×1080 con le stesse impostazioni grafiche; percorso di camera guidato da script, con delta fisso, molo, canneto, arena e ritorno, per circa tre minuti; almeno tre run per configurazione, escludendo i primi 300 frame. La misura va fatta con GPU reale, perché il server headless non rende la scena e non dà tempi GPU [I]. Le metriche sono media, p50, p99 e 1% low del frame time, più draw call, primitive, VRAM e memoria texture, e tempo CPU di processo e fisica. I nomi dei monitor di Godot sono di memoria e vanno confermati nel build 4.7 [N]. Per i controlli esterni, FrameView di NVIDIA calcola 1% low e 0,1% low ma funziona solo con interfaccia grafica [V]. RenderDoc serve per un singolo frame [V], mentre Nsight Graphics esiste e la compatibilità con la GTX 1660 Super va confermata [N].

Per il confronto a pixel, Pillow o numpy eseguiti con `python -I` bastano: zero differenze per le modifiche lossless e una soglia documentata, come PSNR o differenza massima per canale, per quelle lossy [I]. Numeri e screenshot vanno in `production/qa/evidence/`, come richiede il repo. Il budget di riferimento del repo (§5.5) è di 16,6 ms per frame, con 13 ms di GPU e 8 ms di CPU, 1,5 milioni di triangoli, 1000 draw call e 4,5 GB di VRAM [V, repo]. Il target dell'utente è 16,7 ms: conviene fissare un solo valore.

I problemi noti da colpire sono tre, come riportati nella richiesta. A Stillmere la VRAM è piena per le texture; a Eight Vales e Pianure ci sono draw call e hitch; la gola di Eight Vales arriva a 16,9 ms, cioè 0,3 ms sopra il budget. Queste misure non sono nelle note e non le ho verificate [N]. Per Stillmere, E-41 mostra che parte della pressione viene dai nodi con variabili per istanza. Per Eight Vales e Pianure le cause candidate sono i draw call per cella, la compilazione al primo uso e l'istanziazione sul thread principale [I]. Infine, il target di 60 fps va dichiarato con la scala di rendering usata, perché l'FSR è già nella baseline del progetto e nasconde una parte del costo reale [I].

## Conclusione

Il risultato più utile per il progetto è uno spostamento di priorità. Il collo di bottiglia è probabilmente meno lo shading puro e più la memoria, gli hitch di compilazione e l'istanziazione sul thread principale. Per questo i primi guadagni vengono dal numero di texture uniche e di nodi con parametri per istanza, non dal taglio delle ombre. La sequenza di tagli già scritta nel repo (ombre della vegetazione, distanza dei canneti, LOD del terreno, outline lontano, FSR) è lossy a ogni passo, quindi contraddice la regola di Valerio: va sostituita da una lista lossless da completare per prima, e solo dopo si presentano le voci lossy per approvazione.

Nulla di questo è ancora un risparmio misurato. Le cifre di VRAM sono aritmetica su bitrate standard, i costi in millisecondi mancano, e i nomi delle impostazioni 4.7 vanno letti nel progetto. Fino alla prima misura con il protocollo sopra, ogni stima resta un'ipotesi.

## Domande aperte e prossimi esperimenti

- Test del GLB con compressione meshopt su Godot 4.7: il file importa, nodo e materiale sono identici, il diff è a zero?
- Test KTX2 e BC7 con diff: su dieci texture di Stillmere, misurare differenza massima per canale, PSNR e VRAM prima e dopo.
- Confermare in Project Settings i nomi 4.7 di shader baker, precompilazione, `buffer_size` e impostazioni delle ombre.
- Leggere le pagine 4.7 che non si sono aperte: lights and shadows, SDFGI, visibility ranges, occlusion culling, e la pagina Performance Tips di Terrain3D.
- Verificare la versione di Terrain3D (1.1.0 nel progetto contro 1.2.0 nella fonte) prima di riusare i suoi limiti di instancer.
- Misurare separatamente il tempo di `instantiate` e di `add_child` durante lo streaming.
- Capire se "Pass unique environment uniform buffer" cambia qualcosa nel progetto, con il profiler.
