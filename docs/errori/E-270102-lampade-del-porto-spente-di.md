# E-270102-lampade-del-porto-spente-di: Lampade del porto spente di notte: la luna presa per il sole

**Data:** 02/01/2027

**Sessione:** Controllare le lampade a notte piena

**Cosa è successo:** Nel porto, dalle 19 alle 6, le 7 lanterne restavano spente e il fuoco della torre al 12%, come a mezzogiorno

**Causa:** Di notte il nodo del sole porta la luce della luna, alta 15 gradi. `FinishedCorner.dusk()` guardava solo l'altezza della luce e sopra 14 gradi la prendeva per giorno

**Impatto:** Porto buio per tutta la notte. Nessuna prova provava la notte: si controllavano solo mezzogiorno e tramonto

**Soluzione:** `DayNightCycle.sun_height()` dà il sole sotto il mare quando il nodo fa da luna (meta `MOONLIT`); lanterne e fuoco chiedono quello. Prova: `tests/unit/levels/test_harbour_lamps.gd`

**Regola nata:** Giorno e notte non si deducono dall'altezza della luce principale: si chiede al ciclo del giorno

**Stato:** Risolto
