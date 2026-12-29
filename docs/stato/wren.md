# Wren: modello, animazioni, armi

> **Dal 27/12/2026 Wren si rifà da capo** (D-071, D-072, D-076): uomo di 20 anni, un solo vestito e una sola spada. Il modello descritto qui sotto è quello ancora nel gioco.
> - **Fatto (PR 890, non nel gioco):** modello completo in Blender con scheletro da 98 ossa, approvato da Valerio il 28/12; altezza 1,80 m (D-080); materiali dei vestiti (PR 901) montati.
> - **Fatto, non ancora nel gioco:** volto e corpo definitivi per Godot, approvati da Valerio il 28/12, in [`assets/art/3d/characters/wren/definitivo/`](../../assets/art/3d/characters/wren/definitivo/LEGGIMI.md): materiali, tre versioni per la distanza, ombra leggera per le lanterne. Gli occhi non si toccano più.
> - **Misurato sul PC il 29/12:** alla distanza di gioco il Wren definitivo pesa come quello di oggi; in primo piano costa 4,5 ms in QHD. **Da fare:** montarlo nel gioco.
> - **Animazioni (D-081):** sei con lo stesso metodo. Camminata, corsa, salto e capriola corretti dopo il parere di Valerio; colpi scelti da Valerio: leggero a una mano, pesante a spazzata. Un solo giro sul PC, con la versione definitiva di viso e corpo: fatto nella notte del 29/12, sei filmati riusciti e controllati fotogramma per fotogramma, nessuno scatto; video unico nei file del progetto, `wren/animazioni/film-pc/wren-sei-mosse-godot.mp4`. Parere di Valerio (29/12): camminata, salto e leggero restano; corretti l'ombra dei capelli e i gomiti della corsa.
> - **Approvati da Valerio (29/12):** corsa con i gomiti corretti; colpo pesante da [pose chiave](../tecniche/animazioni.md#pose-chiave-costruite-da-zero), come base; [discesa dall'alto](../tecniche/animazioni.md#salti-da-pose-chiave-agganciati-a-unaltra-mossa); [Wren fermo](../tecniche/animazioni.md#posa-viva-da-fermo-e-gesti) tranne le mani; ombra dei capelli con la forma liscia.
> - **Corretti e approvati da Valerio (29/12):** [mani](../tecniche/animazioni.md#mani-naturali-nel-passo) in tutte le mosse a mani vuote; salto lungo più basso e pesante, per varchi di circa 3 m; [pelle del collo](../tecniche/wren.md#collo-cucito-alla-testa). [Scavalco dei muretti](../tecniche/animazioni.md#pose-dello-scavalco): terze pose, ricavate da riprese vere, [in attesa del sì](../../production/qa/evidence/wren-definitivo/scavalco-terze-pose.jpg); poi si anima per altezze da 0,35 a 1,2 m. Script della bozza di movimento nei file del progetto, `wren/animazioni/sorgenti-2912/finale.py`. Chiusi i [buchi neri in vita](../tecniche/wren.md#vita-chiusa-sotto-farsetto-e-giacca). Poi, in quest'ordine (approvato da Valerio): appiglio e arrampicata insieme, scala a pioli (vedetta, corderia, cengia; la torre avrà una scala di pietra). Restano anche accensione dei gesti da fermo nel gioco, e nel gioco una spinta propria per il salto lungo (3,2 m/s invece di 5).
> - **Prossimo passo:** il sì di Valerio alle terze pose dello scavalco, poi l'animazione. Dopo: appiglio e arrampicata insieme, scala a pioli.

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
