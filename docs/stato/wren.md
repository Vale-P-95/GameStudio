# Wren: modello, animazioni, armi

> **Dal 27/12/2026 Wren si rifà da capo** (D-071, D-072, D-076): uomo di 20 anni, un solo vestito e una sola spada. Il modello descritto qui sotto è quello ancora nel gioco.
> - **Fatto (PR 890, non nel gioco):** modello completo in Blender con scheletro da 98 ossa, approvato da Valerio il 28/12; altezza 1,80 m (D-080); materiali dei vestiti (PR 901) montati.
> - **Fatto, non ancora nel gioco:** volto e corpo definitivi per Godot, approvati da Valerio il 28/12, in [`assets/art/3d/characters/wren/definitivo/`](../../assets/art/3d/characters/wren/definitivo/LEGGIMI.md): materiali, tre versioni per la distanza, ombra leggera per le lanterne. Gli occhi non si toccano più.
> - **Misurato sul PC il 29/12:** alla distanza di gioco il Wren definitivo pesa come quello di oggi; in primo piano costa 4,5 ms in QHD. **Da fare:** montarlo nel gioco.
> - **Animazioni (D-081, D-091), giudicate in Godot il 29/12:** approvate camminata, corsa corretta, salto, capriola, colpo pesante rifatto (come base), salto lungo, discesa dall'alto e Wren fermo. Colpo leggero tenuto per ora; mani approvate per il momento. Collo e ombra dei capelli sul viso risolti. Lavoro nella PR 890.
> - **Prossimo passo:** scavalco. Pose approvate il 29/12 alla terza versione, fatta su riprese vere (PR 890): correggere solo il ginocchio destro della posa 4, che si chiude troppo e si deforma, poi animare. Dopo, in una sessione nuova: appiglio e arrampicata insieme, infine scala a pioli. Ogni animazione parte da video veri dello stesso movimento (D-094).

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- Wren nuovo in 3D (D-066), volto e capelli rifiniti, salto, capriola e frenata da movimento catturato, piedi a terra.

## Decisioni e perché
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
Decidere se le PR 563 e 580 vanno unite o chiuse.

Quando riprendono le animazioni: provare Bone Animation Copy Tool su una clip, a confronto con il nostro script ([tre addon annotati](../ricerche/skill-video-e-addon/README.md#da-provare-quando-riprendono-le-animazioni)).

## Dove leggere
- [animazioni](../../design/art/wren-animazioni.md)
- [proporzioni](../../design/art/wren-proporzioni-nuovo-3d.md)
- [personalizzazione](../../design/art/wren-personalizzazione.md)
