# Wren: modello, animazioni, armi

> **Oggi (2/1/2027):** nel gioco c'è il Wren realistico con il vestito di prima. Il corpo nuovo vestito non è ancora nel gioco (PR 1075 e 1087 aperte) e il vestito si sta ancora rifinendo. Delle mosse nuove è nel gioco il passo furtivo.

> **Dal 27/12/2026 Wren si rifà da capo** (D-071, D-072, D-076): uomo di 20 anni, un solo vestito e una sola spada. Il modello descritto qui sotto è quello ancora nel gioco.
> - **Fatto (PR 890, non nel gioco):** modello completo in Blender con scheletro da 98 ossa, approvato da Valerio il 28/12; altezza 1,80 m (D-080); materiali dei vestiti (PR 901) montati.
> - **Fatto, non ancora nel gioco:** volto e corpo definitivi per Godot, approvati da Valerio il 28/12, in [`assets/art/3d/characters/wren/definitivo/`](../../assets/art/3d/characters/wren/definitivo/LEGGIMI.md): materiali, tre versioni per la distanza, ombra leggera per le lanterne. Gli occhi non si toccano più.
> - **Misurato sul PC il 29/12:** alla distanza di gioco il Wren definitivo pesa come quello di oggi; in primo piano costa 4,5 ms in QHD. **Da fare:** montarlo nel gioco.
> - **Animazioni (D-081, D-091), giudicate in Godot il 29/12:** approvate camminata, corsa corretta, salto, capriola, colpo pesante rifatto (come base), salto lungo, discesa dall'alto e Wren fermo. Colpo leggero tenuto per ora; mani approvate per il momento. Collo e ombra dei capelli sul viso risolti. Lavoro nella PR 890.
> - **Scavalco dei muretti animato (29/12, PR 890):** pose approvate da Valerio, movimento da corsa a corsa per 0,35, 0,9 e 1,2 m, approvato da Valerio il 29/12. [Scheda](../tecniche/animazioni.md#scavalco-dei-muretti), [fotogrammi](../../production/qa/evidence/wren-definitivo/scavalco-animazione.jpg). Corretti anche [ginocchio e risvolto dello stivale](../tecniche/wren.md#ginocchio-e-risvolto-dello-stivale) nel modello definitivo.
> - **Arrampicata e appiglio (29/12, PR 953):** arrampicata approvata da Valerio; l'appiglio per ora va bene, dopo venerdì va reso più faticoso. [Schede](../tecniche/animazioni.md#arrampicata-su-parete).
> - **Nel gioco dal 29/12:** scavalco, arrampicata e risalita sul bordo, [sul Wren di oggi](../tecniche/animazioni.md#mosse-nuove-nel-gioco-di-oggi). Il Wren definitivo non è ancora montato.
> - **Spada (30/12):** il Wren definitivo la estrae e la rinfodera nel gioco, [scheda](../tecniche/animazioni.md#estrazione-e-rinfodero-della-spada); aspetta il parere di Valerio.
> - **Presa di oggetti e manovella (30/12, PR 964):** il Wren definitivo raccoglie da terra e da un tavolo e gira la gru del porto, [schede](../tecniche/animazioni.md#presa-di-oggetti-e-raccolta); aspetta il parere di Valerio. I gesti da fermo sono già accesi.
> - **Mosse nuove (1/1/2027):** salti da fermo e con presa, atterraggi per altezza, camminata accovacciata e corsa laterale. Prime pose respinte da Valerio. Anche la lista di video veri da archivi pubblici è rifiutata; [piano Higgsfield](https://claude.ai/artifact/BDkUctJnEsLVccVRRiVAob) approvato per la sola prova del passo furtivo (D-108): attore 2 scelto, video di lato scelto (ripresa 1), video di fronte fatto, movimento 3D ricavato con GEM-X ([ricerca](../ricerche/salti-e-passi/README.md)), [scheda](../tecniche/animazioni.md#salti-nuovi-atterraggi-passo-furtivo-e-corsa-laterale). Passo furtivo già portato su Wren dalla ripresa 1, pose e movimento approvati (D-112); nel gioco con Ctrl sinistro, con appoggio dei piedi neutro invece che in punta (D-117), che Valerio trova migliorato. Terza versione da un video nuovo (D-119): di tre quarti, passi di 60 cm, piedi più larghi, mano sinistra sul fodero; approvata da Valerio sul filmato ([scheda](../tecniche/animazioni.md#passo-furtivo-da-video-generato)). Le altre mosse si animano dopo i ritocchi al modello.
> - **Corpo nuovo senza vestiti (1/1/2027, D-113):** viste e base Tripo fatte, [confronto](../../production/qa/evidence/wren-corpo-nuovo/viste-e-modello.jpg) e [job](../../assets/ai-generated/prompts/wren-corpo-nuovo-2027-01-01.md); il 3D ha avuto il pollice in su di Valerio. Maglia di MakeHuman stesa sul corpo e riportata alle viste, scheletro con i nomi del gioco, **pieghe a corpo nudo approvate da Valerio (D-115)**: [confronto](../../production/qa/evidence/wren-corpo-nuovo/pieghe-0-confronto.jpg), [gomiti](../../production/qa/evidence/wren-corpo-nuovo/pieghe-1-gomiti.jpg), [polsi](../../production/qa/evidence/wren-corpo-nuovo/pieghe-2-polsi.jpg), [spalle](../../production/qa/evidence/wren-corpo-nuovo/pieghe-3-spalle.jpg), [ginocchia e anche](../../production/qa/evidence/wren-corpo-nuovo/pieghe-4-ginocchia-anche.jpg), [come](../tecniche/wren.md#pieghe-del-corpo-da-carne-simulata). **Corpo completo montato in Godot, approvato da Valerio (1/1/2027, D-122):** testa, capelli e mani già approvati cuciti al corpo nella stessa pelle, colore unico; gomito, rilievo di addome e schiena e bicipite corretti. [Confronto](../../production/qa/evidence/wren-corpo-nuovo/completo-1-confronto.jpg), [giunzioni](../../production/qa/evidence/wren-corpo-nuovo/completo-2-giunzioni.jpg), [gomito prima e adesso](../../production/qa/evidence/wren-corpo-nuovo/completo-5-gomito-prima-e-adesso.jpg), [braccia](../../production/qa/evidence/wren-corpo-nuovo/completo-3-pieghe-braccia.jpg), [altre pose](../../production/qa/evidence/wren-corpo-nuovo/completo-4-altre-pose.jpg), [come](../tecniche/wren.md#testa-e-mani-cucite-al-corpo). **Corretto su richiesta di Valerio:** scalino dell'avambraccio, punta del gomito, segni dietro il braccio, mani in piedi, tinta del corpo più dorata. Prima e adesso: [in piedi](../../production/qa/evidence/wren-corpo-nuovo/corretto-1-in-piedi.jpg), [gomito e braccio](../../production/qa/evidence/wren-corpo-nuovo/corretto-2-gomito-e-braccio.jpg), [da vicino](../../production/qa/evidence/wren-corpo-nuovo/corretto-3-da-vicino.jpg). Vestiti: [piano](../../design/art/wren-vestiti-piano.md). **Camicia attillata (D-123), calzoni e farsetto approvati da Valerio (1/1/2027, D-127), corretti come concordato:** [in piedi](../../production/qa/evidence/wren-vestiti/1-in-piedi.jpg), [prima e adesso](../../production/qa/evidence/wren-vestiti/2-camicia-e-calzoni-prima-e-adesso.jpg), [farsetto](../../production/qa/evidence/wren-vestiti/3-farsetto.jpg), [da vicino, sopra](../../production/qa/evidence/wren-vestiti/4-da-vicino-sopra.jpg), [da vicino, sotto](../../production/qa/evidence/wren-vestiti/4-da-vicino-sotto.jpg), [dodici pose](../../production/qa/evidence/wren-vestiti/5-dodici-pose.jpg), [braccia aperte](../../production/qa/evidence/wren-vestiti/6-braccia-aperte.jpg), [correzioni al farsetto](../../production/qa/evidence/wren-vestiti/7-correzioni-farsetto.jpg), [correzioni nelle pose](../../production/qa/evidence/wren-vestiti/8-correzioni-pose.jpg), [come](../tecniche/wren.md#camicia-e-calzoni-da-stoffa-simulata); tinta del volto accordata al corpo, [prima e dopo](../../production/qa/evidence/wren-vestiti/5-volto-prima-dopo.jpg), [riflesso del naso](../../production/qa/evidence/wren-vestiti/5-naso.jpg) smorzato. **Prossimo passo: la giacca di cuoio.** File in `wren/vestiti-nuovi/`. **Mancano:** millisecondi sul PC; versioni per la distanza; giacca, stivali e accessori. Non è nel gioco. File in `wren/corpo-nuovo/completo/`; prova delle pieghe in `wren/corpo-nuovo/pieghe/` fra i file del progetto. Le PR 987, 1000 e 1010 sulle braccia del corpo vecchio non si uniscono.
> - **Giacca di cuoio (1/1/2027):** modellata sopra i tre capi approvati (D-127), [riferimento, prima e dopo](../../production/qa/evidence/wren-vestiti/9-giacca-in-piedi.jpg), [scheda](../tecniche/wren.md#giacca-di-cuoio-sopra-il-farsetto). Dopo le osservazioni di Valerio: ascella alzata da 126 a 129 cm anche nella camicia ([ascella prima e dopo](../../production/qa/evidence/wren-vestiti/12-giacca-ascella.jpg)), bordo dritto a braccia alzate, cuoio più materico. **Approvata da Valerio (D-130)**; non è nel gioco finché il vestito non è completo. Da riguardare nella rifinitura finale: cuoio a macchie e pieghe delle maniche più morbide della tavola.
> - **Prossimo passo:** montare il Wren definitivo; appiglio più faticoso; spostamento di lato e appeso a una mano; scala a pioli (torre e vedetta hanno gradini di pietra, D-089). Ogni animazione parte da video veri dello stesso movimento (D-094).
> - **Stivali, cintura con borsa e pendenti, bracciale sinistro (1/1/2027):** rimodellati da zero sul corpo nuovo, sopra i quattro capi; **approvati da Valerio (D-129)**. [Figura intera](../../production/qa/evidence/wren-vestiti/13-tavola-intero.jpg), [pezzi da vicino](../../production/qa/evidence/wren-vestiti/13-tavola-pezzi.jpg), [pose](../../production/qa/evidence/wren-vestiti/13-tavola-pose.jpg), [scheda](../tecniche/wren.md#stivali-cintura-e-bracciale). **Farsetto corto approvato da Valerio (D-131):** orlo a 94 cm come nella tavola invece di 86 ([riferimento, prima e dopo](../../production/qa/evidence/wren-vestiti/14-farsetto-corto.jpg), [due lunghezze](../../production/qa/evidence/wren-vestiti/14-farsetto-due-lunghezze.jpg), [pose](../../production/qa/evidence/wren-vestiti/14-farsetto-pose.jpg)). **Mancano:** unione al personaggio di gioco, 10 mm di rialzo per la suola, versioni per la distanza, millisecondi sul PC. File in `wren/vestiti-nuovi/accessori/` e, per il farsetto corto, `wren/vestiti-nuovi/farsetto-corto/`.
> - **Da fare nel gioco:** montare il modello con tutte le mosse; capriola con le gambe raccolte; spinta propria per il salto lungo (3,2 m/s invece di 5).

Stato al 29/12/2026. Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- Wren nuovo in 3D (D-066), volto e capelli rifiniti, salto, capriola e frenata da movimento catturato, piedi a terra.

- **Rifacimento realistico dalle tavole definitive (27/12).**
  - Testa: sei viste ravvicinate approvate da Valerio, poi quattro basi 3D a confronto (Hunyuan, Meshy, Rodin, Tripo). [Numeri](../TECNICHE.md#testa-da-viste-ravvicinate). Le basi stanno nei file del progetto, `wren/testa/`. Scelta di Valerio (27/12): forma di Meshy, pelle di Tripo, unite in Blender.
  - Spada e fodero: costruiti in Blender ([spada.py](../../tools/blender/wren/spada.py)), 1,39 kg, 95 cm, 8.914 e 4.422 triangoli. [Confronto con la tavola](../../production/qa/evidence/wren-definitivo/spada-tavola-e-modello.jpg). Non ancora in gioco: i GLB stanno nei file del progetto, `wren/spada/`.
  - Testa unita: forma di Meshy, pelle di Tripo (confermato da Valerio il 28/12), occhi separati, ciglia, mappe 4K e mappa dello spessore. [Confronto](../../production/qa/evidence/wren-definitivo/testa-e-capelli-tavola-e-modello.jpg), [script](../../tools/blender/wren/testa/README.md).
  - Capelli: strisce che seguono verso e volume della tavola, 86.930 triangoli, castano freddo, riga morbida, onde che si incrociano e fili sulla fronte.
  - Corpo: generato con Meshy e Tripo, scelto Tripo. [Confronto](../../production/qa/evidence/wren-definitivo/corpo-meshy-e-tripo.jpg). Basi nei file del progetto, `wren/corpo/`.
  - Mano destra: quattro viste approvate e modello Tripo. [Confronto](../../production/qa/evidence/wren-definitivo/mano-viste-e-modello.jpg). Base in `wren/mano/`.
  - Secondo giro (28/12): pelle, occhi, narici, orecchie, sopracciglia e barba verso la tavola; colletto, camicia e lacci modellati; fianco della giacca corretto; [impugnatura della spada](../TECNICHE.md#impugnatura-per-contatto).
  - Terzo giro, solo testa (28/12): pieghe delle orecchie, lentiggini, rossore, pori e barba, capelli rifatti e bordi sfumati in Godot ([costo misurato](../TECNICHE.md#riga-e-rosa-dei-capelli-guidate): Wren intero 1,2 ms a distanza di gioco, 8,5 in primo piano, 421 MiB).
  - Personaggio montato: testa, mani, abiti separati, superfici 4K, 52 espressioni e scheletro da 98 ossa. [Script](../../tools/blender/wren/corpo/README.md), file in `wren/corpo/lavoro/`. Non è nel gioco.
  - Materiali del volto: quattro versioni provate in Godot sul PC, [numeri e scelta](../TECNICHE.md#human-shaders-sul-volto-di-wren). [Tavola riassuntiva](../../production/qa/evidence/wren-definitivo/riepilogo-notte.jpg) con i difetti rimasti.
  - Quarto giro (28/12): occhi, sopracciglia e lentiggini rifatti sulle misure della tavola; ascelle, borsa, mani a riposo e fianco delle braghe corretti; [tavola dello scheletro](../../production/qa/evidence/wren-definitivo/scheletro-180.jpg); versioni per la distanza da 118 mila e 25 mila triangoli ([come](../TECNICHE.md#versioni-per-la-distanza-con-le-espressioni)).
  - **Altezza 1,80 m** (suola compresa, senza capelli; 1,83 con). Scala uniforme: le proporzioni sono identiche al millesimo. La spada segue la mano: da 95 a 100,6 cm.
  - Versioni leggere [misurate sul PC](../TECNICHE.md#versioni-per-la-distanza-con-le-espressioni): 7,5 ms in primo piano, 0,9 a distanza di gioco.
  - **Camminata** da movimento catturato, con giacca, borsa e capelli che seguono ([come](../TECNICHE.md#camminata-dal-movimento-catturato)); [provata su scale e rampe](../../prototypes/wren-passo/README.md). In attesa del parere di Valerio.
  - **Le sei animazioni** (camminata, corsa a 6 m/s, salto, capriola, colpo leggero, colpo pesante) vengono da movimento catturato ([come](../tecniche/animazioni.md#salti-capriole-e-colpi-da-movimento-catturato)). Dopo il parere di Valerio (28/12) corsa e atterraggio sono corretti e i due colpi sono scelti: montante a una mano e spazzata larga. Sono la base, quelli personalizzati verranno dopo. Non nel gioco.
  - Modello e texture definitivi nei file del progetto, `wren/corpo/definitivo/`.

## Mosse in pausa sul Wren realistico (1/1/2027)

Il Wren realistico non ha ancora queste mosse. Le loro prove girano sul corpo di prima (`tests/helpers/old_wren.gd`): il verde **non** vuol dire che ci siano nel gioco. Quando una torna, la sua prova va riportata sul Wren realistico.

- Parata, contrattacco, colpo di pagina e passo laterale (`test_defense.gd`).
- Colpo caricato, attacco in corsa, in aria, dalla schivata e terzo colpo rotante (`test_pole_moveset.gd`).
- Seconda arma e asta (`test_equipment_on_wren.gd`, `test_movement_feel.gd`), arco (`test_shortbow.gd`), abilità attive (`test_active_skills.gd`).
- Frenata e scivolata (`test_movement_feel.gd`, `test_traversal.gd`).
- Fluidità delle pose (`test_animation_smoothness.gd`): sul Wren realistico non c'è ancora una prova.

La capriola vera fa 2,8 m in 1 s; allungarla oltre 3,3 m resta fra i lavori sulle animazioni.

## Decisioni e perché
- 28/12: Wren passa da 1,70 a 1,80 m, prima delle animazioni e insieme alle stanze.
- Difetti rimandati da Valerio (24/12): balestra davanti al viso, asta che attraversa il corpo, scatto delle armi nuove, sei vestiti col corpo vecchio.
- Nessun sotto-agente sulle animazioni di Wren (regola del progetto).

## PR
- Unite: 546, 618, 620, 681.
- Aperte: 563, 580 (salto, transizioni): controllare se superate.

## Problemi aperti
- Scivolate brevi nell'inversione, nella capriola e dopo i salti in corsa.
- Manca la clip combat/Road_Run.
- Lancia e balestra guardate solo a occhio con il vestito 1.

## Prossimo passo
Wren realistico: film in Godot a 2560x1440 sul suo PC con l'aspetto definitivo. Da rifinire: capelli ancora granulosi e scuri a distanza di gioco.

Decidere se le PR 563 e 580 vanno unite o chiuse.

Quando riprendono le animazioni: provare Bone Animation Copy Tool su una clip, a confronto con il nostro script ([tre addon annotati](../ricerche/skill-video-e-addon/README.md#da-provare-quando-riprendono-le-animazioni)).

## Dove leggere
- [animazioni](../../design/art/wren-animazioni.md)
- [proporzioni](../../design/art/wren-proporzioni-nuovo-3d.md)
- [personalizzazione](../../design/art/wren-personalizzazione.md)
