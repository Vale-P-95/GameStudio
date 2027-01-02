# E-270102-la-prova-con-molte-wren: La prova con molte Wren trova la telecamera nel muro

**Data:** 02/01/2027

**Sessione:** Costruire molo, saline e mulino

**Cosa è successo:** `test_every_route_back` di `test_narrows_wider_walk.gd` a volte era rosso: telecamera dentro l'architrave della casa della salamoia, con Wren in (93; 1; -5). In gioco non succede.

**Causa:** la prova mette nel porto più di trenta Wren insieme, ma una sola telecamera è quella dello schermo. Phantom Camera muove quella attiva dopo `PlayerCamera` (priorità 300), le altre prima: usano il posto nuovo di Wren con la lunghezza vecchia, cioè sono in ritardo di un fotogramma. Nell'architrave ci stavano per un passo solo, anche a 60 fps, e la prova guarda un passo su sei: il rosso dipendeva dal caso. In più, a macchina carica, Wren fa fino a otto passi prima che la telecamera la segua, e nella curva stretta sotto il portone risultava a 0,93 m.

**Impatto:** PR 1082 e 1086 ferme.

**Soluzione:** nella prova ogni telecamera ha priorità 300, come quella dello schermo, e si fa un passo di fisica per fotogramma (`Engine.max_physics_steps_per_frame = 1`). Con una Wren sola e la telecamera vera, fotogrammi fissi da 60 a 8 al secondo: mai nel muro alla casa della salamoia; nella curva del portone mai più vicina di 1,42 m, fino a 12 fps.

**Regola nata:** con più Wren nella stessa prova, prima di leggere `pcam.global_position` dare a ogni telecamera `process_priority = 300`.

**Stato:** Risolto
