# Wren: modello, animazioni, armi

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- Wren nuovo in 3D (D-066), volto e capelli rifiniti, salto, capriola e frenata da movimento catturato, piedi a terra.
- **Terriccio e orme bagnate (27/12):** correndo su terra o sabbia si alzano zolle e polvere; usciti dall'acqua restano orme bagnate per 6-12 passi ([scheda](../TECNICHE.md#terriccio-e-orme-bagnate)). Millisecondi da misurare sul PC.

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
